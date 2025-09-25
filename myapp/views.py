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
        
        try:
            # Check if a user with this email already exists
            user = User.objects.get(email=email)
            
            # If the user exists BUT is not verified
            if not user.is_verified:
                otp = OTP.generate_otp(user)
                
                # Resend the email
                send_mail(
                    'Your New OTP Code',
                    f'Your new OTP code is: {otp.code}',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                
                # Inform the front end that a new OTP was sent to the existing account
                return JsonResponse({'message': 'Account already exists but is not verified. A new OTP has been sent.', 'to': user.email})
            else:
                return JsonResponse({'error': 'A verified account with this email already exists.'}, status=400)

        except User.DoesNotExist:
            # If the user does not exist at all, create a new one
            user = User.objects.create_user(
                username=email,
                email=email,
                phone=phone,
                first_name=name
            )
        
        
        otp = OTP.generate_otp(user)
        
        # Send OTP via email or what ever you want to do 
        send_mail(
            'Your OTP Code',
            f'Your OTP code is: {otp.code}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        return JsonResponse({'message': 'OTP sent to your email', 'user_id': user.email})
    
    # return render(request, 'register.html')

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
    
    # return render(request, 'verify_otp.html')
