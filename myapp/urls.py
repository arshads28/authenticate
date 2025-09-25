from django.urls import path
from . import views

urlpatterns = [
    path('r/', views.register, name='register'),
    path('v/', views.verify_otp, name='verify_otp'),
]