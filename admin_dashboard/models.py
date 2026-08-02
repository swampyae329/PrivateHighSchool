import random
import string
from django.utils import timezone
from datetime import timedelta
from django.db import models

from accounts.models import CustomUser


class EmailOTP(models.Model):
    PURPOSE_CHOICES = (
        ('VERIFY', 'Email Verification'),
        ('RESET', 'Password Reset'),
    )
    # Allow user to be null for pending registrations
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='otps', null=True, blank=True)
    email = models.EmailField(null=True, blank=True)  # Store email directly for uncreated users
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        now = timezone.now()
        return not self.is_used and (now - self.created_at) < timedelta(minutes=10)

    @classmethod
    def generate_otp(cls, purpose, user=None, email=None):
        code = ''.join(random.choices(string.digits, k=6))
        recipient_email = user.email if user else email
        return cls.objects.create(user=user, email=recipient_email, code=code, purpose=purpose)


