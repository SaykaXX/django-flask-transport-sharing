import math
import requests
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User


class Transport(models.Model):
    TRANSPORT_TYPES = [
        ('scooter', 'Электросамокат'),
        ('bike', 'Велосипед'),
        ('car', 'Автомобиль'),
    ]

    serial_number = models.CharField("Серийный номер", max_length=50, unique=True)
    transport_type = models.CharField("Тип транспорта", max_length=20, choices=TRANSPORT_TYPES)
    is_available = models.BooleanField("Доступен для аренды", default=True)

    class Meta:
        verbose_name = "Транспорт"
        verbose_name_plural = "Транспорт"

    def __str__(self):
        return f"{self.get_transport_type_display()} ({self.serial_number})"


class RentSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, verbose_name="Транспорт")
    start_time = models.DateTimeField("Начало аренды", default=timezone.now)
    end_time = models.DateTimeField("Окончание аренды", null=True, blank=True)
    total_cost = models.DecimalField("Итоговая стоимость", max_digits=10, decimal_places=2, null=True, blank=True)
    is_completed = models.BooleanField("Завершена", default=False)

    class Meta:
        verbose_name = "Сессия аренды"
        verbose_name_plural = "Сессии аренды"

    def finish_trip(self):
        if self.is_completed:
            raise ValueError("Эта поездка уже завершена.")

        self.end_time = timezone.now()
        duration_seconds = (self.end_time - self.start_time).total_seconds()
        minutes = max(1, math.ceil(duration_seconds / 60))

        billing_url = getattr(
            settings, "BILLING_SERVICE_URL", "http://" + "127.0.0.1:5001/api/calculate"
        )

        payload = {
            "transport_type": self.transport.transport_type,
            "minutes": minutes
        }

        response = requests.post(billing_url, json=payload, timeout=5)
        response.raise_for_status()
        data = response.json()

        self.total_cost = data["total_cost"]
        self.is_completed = True
        self.save()

        self.transport.is_available = True
        self.transport.save()

        return self.total_cost

    def __str__(self):
        return f"Аренда #{self.id} — {self.transport.serial_number}"
