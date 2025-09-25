from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import login
from django.views.decorators.csrf import csrf_exempt
import json
from .models import User, OTP

@csrf_exempt
def register(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        phone = data.get('phone')
        name = data.get('name')
        
        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)
        
        user = User.objects.create_user(
            username=email,
            email=email,
            phone=phone,
            first_name=name
        )
        
        otp = OTP.generate_otp(user)
        
        # Send OTP via email
        send_mail(
            'Your OTP Code',
            f'Your OTP code is: {otp.code}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        return JsonResponse({'message': 'OTP sent to your email', 'user_id': user.id})
    
    return render(request, 'register.html')

@csrf_exempt
def verify_otp(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        otp_code = data.get('otp')
        
        try:
            user = User.objects.get(id=user_id)
            otp = OTP.objects.filter(user=user, code=otp_code).last()
            
            if otp and otp.is_valid():
                otp.is_used = True
                otp.save()
                user.is_verified = True
                user.save()
                login(request, user)
                return JsonResponse({'message': 'OTP verified successfully'})
            else:
                return JsonResponse({'error': 'Invalid or expired OTP'}, status=400)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=400)
    
    return render(request, 'verify_otp.html')
