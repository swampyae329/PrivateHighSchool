from django.contrib import admin
from django.core.mail import send_mail
from django.conf import settings
from .models import (
    HeroSection,
    AdmissionRequirement,
    ImportantNotice,
    Notice,
    FAQ,
    AdmissionApplication
)


@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'academic_year', 'admission_period', 'is_open')
    list_editable = ('is_open',)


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


# CUSTOM ADMIN ACTIONS
@admin.action(description='Approve selected applications and send confirmation email')
def approve_and_send_email(modeladmin, request, queryset):
    for app in queryset:
        app.status = 'approved'
        app.save()

        parent = app.father_name or app.mother_name or app.guardian_name or "Parent/Guardian"
        subject = 'Admission Application Approved - Kan Zun Ahin School'
        message = f"Dear {parent},\n\nWe are pleased to inform you that the application for {app.student_name} ({app.grade_applying_for}) has been APPROVED!\n\nPlease visit our school office with the printed application form to complete the admission process.\n\nBest regards,\nKan Zun Ahin Private High School"

        try:
            if app.email:
                send_mail(
                    subject,
                    message,
                    getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@school.com'),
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


@admin.register(AdmissionApplication)
class AdmissionApplicationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'grade_applying_for', 'phone', 'email', 'status', 'created_at')
    list_filter = ('status', 'grade_applying_for', 'created_at')
    search_fields = (
        'student_name', 'student_nrc',
        'father_name', 'father_nrc',
        'mother_name', 'mother_nrc',
        'guardian_name', 'guardian_nrc',
        'phone', 'email', 'address'
    )
    list_editable = ('status',)
    actions = [approve_and_send_email, reject_applications]

    fieldsets = (
        ('Student Information (ကျောင်းသား အချက်အလက်)', {
            'fields': ('student_name', 'student_nrc', 'grade_applying_for', 'status')
        }),
        ('Parents & Guardian Information (မိဘ/အုပ်ထိန်းသူ အချက်အလက်)', {
            'fields': (
                ('father_name', 'father_nrc'),
                ('mother_name', 'mother_nrc'),
                ('guardian_name', 'guardian_nrc'),
            )
        }),
        ('Contact & Address Details (ဆက်သွယ်ရန်နှင့် လိပ်စာ)', {
            'fields': ('phone', 'email', 'address')
        }),
    )