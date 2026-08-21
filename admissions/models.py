from django.db import models
from django.utils import timezone
from datetime import timedelta
import random
import string
import os
from django.db.models.signals import pre_save, post_delete, post_save
from django.dispatch import receiver

# 1. HERO SECTION
class HeroSection(models.Model):
    title = models.CharField(max_length=255, default="Welcome to Admissions")
    subtitle = models.TextField(default="Apply for the upcoming academic year")

    academic_year = models.CharField(
        max_length=100,
        default="2026 - 2027 Academic Year",
        help_text="e.g. 2026 - 2027 Academic Year"
    )
    admission_period = models.CharField(
        max_length=200,
        default="June 1 - July 31, 2026",
        help_text="e.g. June 1 to July 31"
    )

    background_image = models.ImageField(upload_to='hero/', blank=True, null=True)

    is_open = models.BooleanField(
        default=True,
        verbose_name="Is Admissions Open?",
        help_text="Check to open admissions, uncheck to close."
    )

    class Meta:
        verbose_name = "Hero Section"
        verbose_name_plural = "Hero Section"

    def __str__(self):
        return self.title

@receiver(pre_save, sender=HeroSection)
def delete_old_hero_image_on_change(sender, instance, **kwargs):
    """
    Deletes the old background image from storage when a new one is uploaded.
    """
    if not instance.pk:
        return False  # New instance, no old file to delete

    try:
        old_instance = HeroSection.objects.get(pk=instance.pk)
    except HeroSection.DoesNotExist:
        return False

    if old_instance.background_image and old_instance.background_image != instance.background_image:
        if os.path.isfile(old_instance.background_image.path):
            os.remove(old_instance.background_image.path)


@receiver(post_delete, sender=HeroSection)
def delete_hero_image_on_delete(sender, instance, **kwargs):
    """
    Deletes the background image file when the HeroSection instance is deleted.
    """
    if instance.background_image and os.path.isfile(instance.background_image.path):
        os.remove(instance.background_image.path)


# 2. HOW TO APPLY - REQUIREMENTS
class AdmissionRequirement(models.Model):
    requirement_text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0, help_text="Order of display")

    class Meta:
        ordering = ['order']
        verbose_name = "Admission Requirement"
        verbose_name_plural = "How to Apply - Requirements"

    def __str__(self):
        return self.requirement_text


# 3. HOW TO APPLY - IMPORTANT NOTICES
class ImportantNotice(models.Model):
    notice_text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Important Notice Item"
        verbose_name_plural = "How to Apply - Important Notices"

    def __str__(self):
        return self.notice_text


# 4. BROADCAST NOTICES
class Notice(models.Model):
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Broadcast Notice"
        verbose_name_plural = "Notices (Broadcast)"

    def __str__(self):
        return self.message[:50]


# 5. FAQ SECTION
class FAQ(models.Model):
    ICON_CHOICES = [
        ('fa-circle-question', 'Default (Question Circle)'),
        ('fa-school', 'School / Environment'),
        ('fa-utensils', 'Cafeteria / Food'),
        ('fa-bus', 'Transport / Bus'),
        ('fa-chalkboard-user', 'Teacher / Education'),
        ('fa-trophy', 'Activities / Sports'),
        ('fa-star', 'Star / Highlight'),
    ]

    question = models.CharField(max_length=500)
    answer = models.TextField()
    icon_class = models.CharField(max_length=50, choices=ICON_CHOICES, default='fa-circle-question')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


# 6. ONLINE ADMISSION APPLICATION
class AdmissionApplication(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    # Student Information
    student_name = models.CharField(max_length=100, verbose_name="ကျောင်းသား/သူ အမည်")
    student_nrc = models.CharField(max_length=50, blank=True, null=True, verbose_name="ကျောင်းသား/သူ မှတ်ပုံတင်နံပါတ်")
    date_of_birth = models.DateField( blank=True, null=True, verbose_name="ကျောင်းသား/သူ မွေးသက္ကရာဇ်")
    grade_applying_for = models.CharField(max_length=50, verbose_name="လျှောက်ထားသည့် အတန်း")
    GENDER_CHOICES = [
        ('Male', 'ကျား (Male)'),
        ('Female', 'မ (Female)'),
    ]
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        default='Male',
        verbose_name="ကျား / မ"
    )

    # Parents / Guardian Information
    father_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="ဖခင်အမည်")
    father_nrc = models.CharField(max_length=50, blank=True, null=True, verbose_name="ဖခင် မှတ်ပုံတင်နံပါတ်")
    mother_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="မိခင်အမည်")
    mother_nrc = models.CharField(max_length=50, blank=True, null=True, verbose_name="မိခင် မှတ်ပုံတင်နံပါတ်")

    guardian_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="အုပ်ထိန်းသူအမည် (ဖခင်/မိခင် မဟုတ်ပါက)"
    )
    guardian_nrc = models.CharField(max_length=50, blank=True, null=True, verbose_name="အုပ်ထိန်းသူ မှတ်ပုံတင်နံပါတ်")

    # Contact & Address
    phone = models.CharField(max_length=20, verbose_name="ဆက်သွယ်ရန် ဖုန်းနံပါတ်")
    email = models.EmailField(blank=True, null=True, verbose_name="အီးမေးလ်")
    address = models.TextField(verbose_name="နေရပ်လိပ်စာ")

    # Status Tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Admission Application"
        verbose_name_plural = "Admission Applications"

    def __str__(self):
        return f"{self.student_name} - {self.grade_applying_for}"

@receiver(post_save, sender=AdmissionApplication)
def delete_rejected_application(sender, instance, created, **kwargs):
    """
    Auto-deletes the AdmissionApplication instance if its status is 'rejected'.
    """
    if not created and instance.status == 'rejected':
        instance.delete()


class EmailOTP(models.Model):
    PURPOSE_CHOICES = (
        ('VERIFY', 'Email Verification'),
        ('RESET', 'Password Reset'),
    )
    # Allow user to be null for pending registrations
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
