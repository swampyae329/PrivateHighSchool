from django.contrib import admin
from django.core.mail import send_mail
from django.conf import settings
from .models import (
    HeroSection,
    MissionVision,
    AdmissionRequirement,
    ImportantNotice,
    Notice,
    FAQ,
    StudentApplication
)


# admissions/admin.py
@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'academic_year', 'admission_period')


@admin.register(MissionVision)
class MissionVisionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'mission_text', 'vision_text')


@admin.register(AdmissionRequirement)
class AdmissionRequirementAdmin(admin.ModelAdmin):
    list_display = ('requirement_text', 'order')
    list_editable = ('order',)


@admin.register(ImportantNotice)
class ImportantNoticeAdmin(admin.ModelAdmin):
    list_display = ('notice_text', 'order')
    list_editable = ('order',)


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('message', 'is_active', 'created_at')
    list_filter = ('is_active',)
    list_editable = ('is_active',)


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'icon_class', 'order')
    list_editable = ('order',)


# CUSTOM ADMIN ACTIONS (Approve & Reject Email Sending)
@admin.action(description='Approve selected applications and send confirmation email')
def approve_and_send_email(modeladmin, request, queryset):
    for app in queryset:
        app.status = 'approved'
        app.save()

        # Confirmation Email
        subject = 'Admission Application Approved - International High School'
        message = f"Dear {app.parent_name},\n\nWe are pleased to inform you that the application for {app.student_name} ({app.grade_applying_for}) has been APPROVED!\n\nPlease visit our school office to complete the admission process.\n\nBest regards,\nInternational High School"

        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@school.com',
                [app.email],
                fail_silently=True,
            )
        except Exception:
            pass

    modeladmin.message_user(request, f"{queryset.count()} application(s) approved & email sent successfully!")


@admin.action(description='Reject selected applications')
def reject_applications(modeladmin, request, queryset):
    queryset.update(status='rejected')
    modeladmin.message_user(request, f"{queryset.count()} application(s) marked as rejected.")


@admin.register(StudentApplication)
class StudentApplicationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'parent_name', 'phone', 'email', 'grade_applying_for', 'status', 'submitted_at')
    list_filter = ('status', 'grade_applying_for')
    search_fields = ('student_name', 'parent_name', 'phone', 'email')
    list_editable = ('status',)
    actions = [approve_and_send_email, reject_applications]