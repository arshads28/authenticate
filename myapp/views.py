from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import login
from django.views.decorators.csrf import csrf_exempt
import json
from .models import User, OTP
from django.core.cache import cache
import random

@csrf_exempt
def register(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        phone = data.get('phone')
        name = data.get('name')
        
        user = None
        
        try:
            # Check if a user with this email already exists
            user = User.objects.get(email=email)
            
            # If the user exists AND is verified, it's an error
            if user.is_verified:
                return JsonResponse({'error': 'A verified account with this email already exists.'}, status=400)

        except User.DoesNotExist:
            # If the user does not exist at all, create a new one
            user = User.objects.create_user(
                username=email,
                email=email,
                phone=phone,
                first_name=name
            )
        
        
        code = str(random.randint(100000, 999999))
        # Store the code in the cache 
        cache.set(f'otp_for_user_{user.id}', code, timeout=600)
        
        send_mail(
            'Your OTP Code',
            f'Your OTP code is: {code}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        return JsonResponse({'message': 'OTP sent to your email', 'user_id': user.id})

@csrf_exempt
def verify_otp(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        otp_code = data.get('otp')
        
        try:
            user = User.objects.get(id=user_id)
            
            cache_key = f'otp_for_user_{user.id}'
            stored_code = cache.get(cache_key)
            
            # Check if a code exists in the cache and if it matches the submitted code
            if stored_code and stored_code == otp_code:
                # Mark the user as verified
                user.is_verified = True
                user.save()
                
                # Log the user in to create a session
                login(request, user)
                
                # OTP is used, so delete it from the cache
                cache.delete(cache_key)
                
                return JsonResponse({'message': 'OTP verified successfully'})
            else:
                
                return JsonResponse({'error': 'Invalid or expired OTP'}, status=400)

        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=400)
