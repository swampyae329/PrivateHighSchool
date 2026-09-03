import os
import random
from datetime import timedelta

from django.utils import timezone

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver

# --- Helper function for clean media upload paths ---
def user_profile_pic_path(instance, filename):
    ext = filename.split('.')[-1]
    identifier = instance.pk or instance.username or 'profile'
    return f"profiles/user_{identifier}/avatar.{ext}"

def user_contract_doc_path(instance, filename):
    return f'users/user_{instance.id}/documents/{filename}'

class CustomUserManager(BaseUserManager):
    """
    Custom manager for CustomUser model supporting SUPER_ADMIN and TEACHER roles,
    using email as the unique identifier.
    """

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email address must be set.'))

        email = self.normalize_email(email).lower()

        extra_fields.setdefault('username', email.split('@')[0])
        extra_fields.setdefault('role', 'TEACHER')

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_teacher(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', 'TEACHER')
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)

        if extra_fields.get('role') != 'TEACHER':
            raise ValueError(_('Teacher must have role="TEACHER".'))

        return self.create_user(email, password, **extra_fields)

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
        if extra_fields.get('role') != 'SUPER_ADMIN':
            raise ValueError(_('Superuser must have role="SUPER_ADMIN".'))

        return self.create_user(email, password, **extra_fields)

    def create_default_super_admin(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_email_verified', True)
        extra_fields.setdefault('role', 'DEFAULT_SUPER_ADMIN')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    class TeachingLevel(models.TextChoices):
        PRIMARY = 'primary', _('မူလတန်းပြ (Primary Teacher)')
        MIDDLE = 'middle', _('အလယ်တန်းပြ (Middle Teacher)')
        HIGH = 'high', _('အထက်တန်းပြ (High Teacher)')


    # --- Role Definitions ---
    class Role(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', _('Super Admin / System Administrator')
        TEACHER = 'TEACHER', _('Teacher / Educator')
        DEFAULT_SUPER_ADMIN = 'DEFAULT_SUPER_ADMIN', _('Default Super Admin')
    # --- Authentication & Core Fields ---
    teaching_level = models.CharField(
        _('Teaching Level / Role'),
        max_length=20,
        choices=TeachingLevel.choices,
        default=TeachingLevel.PRIMARY,
        blank=True,
        null=True,
        help_text=_("Designates whether the teacher teaches Primary, Middle, or High level.")
    )


    email = models.EmailField(
        _('Email Address'),
        unique=True,
        error_messages={'unique': _("A user with that email already exists.")}
    )

    role = models.CharField(
        _('User Role'),
        max_length=20,
        choices=Role.choices,
        default=Role.TEACHER,
        help_text=_("Determines access levels across the platform.")
    )

    # NRC Format Validator: e.g., 12/DAGAMA(N)123456
    nrc_regex = RegexValidator(
        regex=r'^(1[0-4]|0?[1-9])\/[A-Za-z]{6,10}\((N|P|E|A)\)\d{6}$',
        message=_("Enter a valid NRC, e.g., '12/DAGAMA(N)123456'")
    )
    nrc_number = models.CharField(
        _('NRC Number (မှတ်ပုံတင်အမှတ်)'),
        validators=[nrc_regex],
        max_length=50,
        unique=True,
        blank=True,
        null=True,
        help_text=_("Format: 12/DAGAMA(N)123456")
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

    # --- Legal & Verification Fields ---
    passport_number = models.CharField(
        _('National ID / Passport Number'),
        max_length=50,
        unique=True,
        blank=True,
        null=True,
        help_text=_("Government-issued identity identification number.")
    )

    date_of_birth = models.DateField(
        _('Date of Birth'),
        blank=True,
        null=True
    )

    permanent_address = models.TextField(
        _('Permanent Legal Address'),
        blank=True,
        null=True
    )

    emergency_contact_name = models.CharField(
        _('Emergency Contact Name'),
        max_length=150,
        blank=True,
        null=True
    )

    emergency_contact_phone = models.CharField(
        _('Emergency Contact Phone'),
        validators=[phone_regex],
        max_length=20,
        blank=True,
        null=True
    )

    # --- Employment & Contractual Details ---
    date_joined_organization = models.DateField(
        _('Official Joining Date'),
        blank=True,
        null=True,
        help_text=_("Date of employment or administrative onboarding.")
    )

    contract_document = models.FileField(
        _('Signed Employment Contract / NDA'),
        upload_to=user_contract_doc_path,
        blank=True,
        null=True,
        help_text=_("Upload legal agreements or employment contracts.")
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

    # --- Helper Properties ---
    @property
    def is_admin_level(self):
        return self.role in [self.Role.DEFAULT_SUPER_ADMIN, self.Role.SUPER_ADMIN] or self.is_superuser

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

# --- OTP Authentication Fields ---
    otp_code = models.CharField(
        _('OTP Code'),
        max_length=6,
        blank=True,
        null=True,
        help_text=_("Current 6-digit One-Time Password for 2FA.")
    )
    otp_created_at = models.DateTimeField(
        _('OTP Created At'),
        blank=True,
        null=True
    )

    # ... keep your existing managers, meta, signals, etc. ...

    # --- OTP Helper Methods ---
    def generate_otp(self):
        """Generates a secure 6-digit OTP and saves creation time."""
        code = str(random.randint(100000, 999999))
        self.otp_code = code
        self.otp_created_at = timezone.now()
        self.save(update_fields=['otp_code', 'otp_created_at'])
        return code

    def is_otp_valid(self, code):
        """Validates OTP match and checks 5-minute expiration window."""
        if not self.otp_code or self.otp_code != str(code).strip():
            return False

        # OTP valid for 5 minutes
        expiration_time = self.otp_created_at + timedelta(minutes=5)
        return timezone.now() <= expiration_time

    def clear_otp(self):
        """Clears OTP fields after successful verification."""
        self.otp_code = None
        self.otp_created_at = None
        self.save(update_fields=['otp_code', 'otp_created_at'])


# ==============================================================================
# Signals for Auto-Deleting Old Files
# ==============================================================================

@receiver(pre_save, sender=CustomUser)
def delete_old_files_on_change(sender, instance, **kwargs):
    """
    Deletes old files (profile picture or contract document) from storage
    when a new file is uploaded to replace them.
    """
    if not instance.pk:
        return False  # Instance is new, no existing old file to delete

    try:
        old_user = CustomUser.objects.get(pk=instance.pk)
    except CustomUser.DoesNotExist:
        return False

    # 1. Delete old profile picture if replaced
    if old_user.profile_picture and old_user.profile_picture != instance.profile_picture:
        if os.path.isfile(old_user.profile_picture.path):
            os.remove(old_user.profile_picture.path)

    # 2. Delete old contract document if replaced
    if old_user.contract_document and old_user.contract_document != instance.contract_document:
        if os.path.isfile(old_user.contract_document.path):
            os.remove(old_user.contract_document.path)


@receiver(post_delete, sender=CustomUser)
def delete_files_on_user_delete(sender, instance, **kwargs):
    """
    Deletes associated files from storage when a CustomUser instance is deleted.
    """
    if instance.profile_picture and os.path.isfile(instance.profile_picture.path):
        os.remove(instance.profile_picture.path)

    if instance.contract_document and os.path.isfile(instance.contract_document.path):
        os.remove(instance.contract_document.path)