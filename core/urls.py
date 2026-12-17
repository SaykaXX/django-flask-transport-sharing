from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from rental.views import index_view, register_view, start_rent_view, finish_from_web_view

urlpatterns = [
    path('', index_view, name='index'),
    path('register/', register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='rental/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='index'), name='logout'),
    path('rent/start/<int:transport_id>/', start_rent_view, name='start_rent'),
    path('rent/finish/<int:session_id>/', finish_from_web_view, name='finish_from_web'),
    path('admin/', admin.site.urls),
    path('api/', include('rental.urls')),
]
