from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Transport, RentSession

def index_view(request):
    transports = Transport.objects.all()
    sessions = RentSession.objects.select_related('transport', 'user').order_by('-id')
    return render(request, 'rental/index.html', {
        'transports': transports,
        'sessions': sessions
    })

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}! Вы успешно зарегистрировались.")
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'rental/register.html', {'form': form})

@login_required(login_url='/login/')
@require_POST
def start_rent_view(request, transport_id):
    transport = get_object_or_404(Transport, id=transport_id)
    if not transport.is_available:
        messages.error(request, "Этот транспорт уже занят.")
        return redirect('index')

    RentSession.objects.create(user=request.user, transport=transport)
    transport.is_available = False
    transport.save()
    messages.success(request, f"Аренда {transport} начата!")
    return redirect('index')

@login_required(login_url='/login/')
@require_POST
def finish_from_web_view(request, session_id):
    session = get_object_or_404(RentSession, id=session_id)
    try:
        cost = session.finish_trip()
        messages.success(request, f"Поездка #{session.id} завершена! Расчёт Flask: {cost} ₽")
    except Exception as e:
        messages.error(request, f"Ошибка: {e}")
    return redirect('index')

@csrf_exempt
@require_POST
def complete_rent_view(request, session_id):
    session = get_object_or_404(RentSession, id=session_id)
    try:
        cost = session.finish_trip()
        return JsonResponse({
            "status": "completed",
            "session_id": session.id,
            "transport": session.transport.serial_number,
            "start_time": session.start_time.isoformat(),
            "end_time": session.end_time.isoformat(),
            "total_cost": str(cost)
        })
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"Ошибка связи с биллингом: {str(e)}"}, status=502)
