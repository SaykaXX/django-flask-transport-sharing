from django.contrib import admin, messages
from .models import Transport, RentSession

@admin.register(Transport)
class TransportAdmin(admin.ModelAdmin):
    list_display = ('serial_number', 'transport_type', 'is_available')
    list_filter = ('transport_type', 'is_available')

@admin.register(RentSession)
class RentSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'transport', 'start_time', 'end_time', 'total_cost', 'is_completed')
    list_filter = ('is_completed', 'transport__transport_type')
    actions = ['complete_selected_trips']

    @admin.action(description="Завершить поездку и рассчитать стоимость (через Flask)")
    def complete_selected_trips(self, request, queryset):
        for session in queryset:
            try:
                cost = session.finish_trip()
                self.message_user(
                    request,
                    f"Поездка #{session.id} ({session.transport}) завершена. Списано: {cost} ₽",
                    messages.SUCCESS
                )
            except Exception as e:
                self.message_user(
                    request,
                    f"Ошибка для поездки #{session.id}: {e}",
                    messages.ERROR
                )
