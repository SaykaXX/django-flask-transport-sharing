from django.urls import path
from .views import complete_rent_view, finish_from_web_view

urlpatterns = [
    path('rent/complete/<int:session_id>/', complete_rent_view, name='complete_rent'),
    path('rent/finish-web/<int:session_id>/', finish_from_web_view, name='finish_from_web'),
]
