import random
import string
from django.utils import timezone
from datetime import timedelta
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


# --- Helper function for clean media upload paths ---
def user_profile_pic_path(instance, filename):
    ext = filename.split('.')[-1]
    # Uses user primary key/username or default fallback
    identifier = instance.pk or instance.username or 'profile'
    return f"profiles/user_{identifier}/avatar.{ext}"


# --- Custom User Manager ---
class CustomUserManager(BaseUserManager):
    """
    Custom user manager where email is the unique identifier
    for authentication instead of usernames.
    """

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email address must be set'))
        email = self.normalize_email(email)

        # Default username to email prefix if not provided
        if not extra_fields.get('username'):
            extra_fields['username'] = email.split('@')[0]

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_email_verified', True)
        extra_fields.setdefault('role', 'SUPER_ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(email, password, **extra_fields)


# --- Admin-Level Custom User Model ---
class CustomUser(AbstractUser):
    # --- Role Definitions ---
    class Role(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', _('Super Admin / System Administrator')
        PRINCIPAL = 'PRINCIPAL', _('Principal / School Board')
        OFFICE_STAFF = 'OFFICE_STAFF', _('School Office / Registrar')
        TEACHER = 'TEACHER', _('Faculty / Educator')
        STUDENT = 'STUDENT', _('Student')
        PARENT = 'PARENT', _('Parent / Guardian')

    # --- Authentication & Core Fields ---
    email = models.EmailField(
        _('Email Address'),
        unique=True,
        error_messages={'unique': _("A user with that email already exists.")}
    )

    role = models.CharField(
        _('Administrative Role'),
        max_length=20,
        choices=Role.choices,
        default=Role.TEACHER,
        help_text=_("Determines administrative access levels across the platform.")
    )

    # --- Profile Information ---
    bio = models.TextField(_('Biography'), blank=True, null=True)

    phone_regex = RegexValidator(
        regex=r'^\+?95\d{7,10}$|^0\d{7,10}$',
        message=_("Phone number must be entered in valid formats: e.g., '09...' or '+959...'")
    )
    phone = models.CharField(
        _('Phone Number'),
        validators=[phone_regex],
        max_length=20,
        blank=True,
        null=True
    )

    profile_picture = models.ImageField(
        _('Profile Picture'),
        upload_to=user_profile_pic_path,
        blank=True,
        null=True
    )

    # --- Account Status Flags ---
    is_email_verified = models.BooleanField(
        _('Email Verified'),
        default=False,
        help_text=_("Designates whether this user's email has been verified.")
    )
    last_login_ip = models.GenericIPAddressField(
        _('Last Login IP'),
        blank=True,
        null=True
    )

    # --- Manager & Auth Mapping ---
    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')
        ordering = ['-date_joined']

    def __str__(self):
        full_name = self.get_full_name()
        return f"{full_name} ({self.email})" if full_name else self.email

    # --- Helper Helper Methods ---
    @property
    def is_admin_level(self):
        """Returns True if the user holds an administrative role."""
        return self.role in [
            self.Role.SUPER_ADMIN,
            self.Role.PRINCIPAL,
            self.Role.OFFICE_STAFF
        ] or self.is_superuser

    @property
    def is_faculty(self):
        """Returns True if user is part of teaching staff or management."""
        return self.role in [self.Role.TEACHER, self.Role.PRINCIPAL]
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


