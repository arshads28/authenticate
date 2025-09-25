from django.db import models
from django.contrib.auth.models import AbstractUser
import random
from datetime import datetime, timedelta

class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    is_verified = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone']

class OTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    
    def is_valid(self):
        return not self.is_used and (datetime.now() - self.created_at.replace(tzinfo=None)) < timedelta(minutes=10)
    
    @classmethod
    def generate_otp(cls, user):
        code = str(random.randint(100000, 999999))
        return cls.objects.create(user=user, code=code)
