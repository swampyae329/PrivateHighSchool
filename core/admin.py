from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from .models import (
    PrivateHighSchool, AboutPage, StudentApplication,
    Subject, Teacher, Classroom, ClassAssignment
)

# =========================================================================
# 1. Private High School Admin Configuration
# =========================================================================
@admin.register(PrivateHighSchool)
class PrivateHighSchoolAdmin(admin.ModelAdmin):
    fieldsets = (
        (_("Basic Information"), {
            'fields': ('name_en', 'name_mm', 'slug')
        }),
        (_("Visual Assets"), {
            'fields': ('logo', 'favicon'),
            'description': _("Uploaded assets will be standardized automatically.")
        }),
        (_("MOE Regulatory Compliance"), {
            'fields': (
                'moe_registration_number',
                'license_issued_date',
                'license_expiry_date',
                'is_active_registration'
            ),
            'classes': ('collapse',),
        }),
        (_("Educational Structure (KG+12)"), {
            'fields': (
                'curriculum_type',
                'offers_grade_10',
                'offers_grade_11',
                'offers_grade_12',
                'has_boarding_hostel'
            ),
        }),
        (_("Location & Contact"), {
            'fields': ('region_state', 'township', 'address_details','location_url', 'primary_phone', 'email', 'website', 'school_hours'),
        }),
        (_("Social Media Presence"), {
            'fields': (
                'facebook_url',
                'youtube_url',
                'instagram_url',
                'telegram_url',
            ),
            'classes': ('collapse',),  # Kept collapsible to preserve a clean single-page admin layout
        }),
        (_("System Metadata"), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    prepopulated_fields = {'slug': ('name_en',)}
    readonly_fields = ('created_at', 'updated_at')

    def changelist_view(self, request, extra_context=None):
        if PrivateHighSchool.objects.exists():
            obj = PrivateHighSchool.objects.first()
            return HttpResponseRedirect(
                reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change", args=(obj.pk,))
            )
        return HttpResponseRedirect(
            reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_add")
        )

    def has_add_permission(self, request):
        if PrivateHighSchool.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False
# =========================================================================
# 2. About Page Admin Configuration
# =========================================================================
@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    fieldsets = [
        (_('Main Overview'), {
            'fields': ['title', 'story']
        }),
        (_('School Philosophy'), {
            'fields': ['vision', 'mission']
        }),
        (_('Principal Desk'), {
            'fields': ['principal_name', 'principal_message', 'principal_image']
        }),
    ]

    def changelist_view(self, request, extra_context=None):
        if AboutPage.objects.exists():
            obj = AboutPage.objects.first()
            return HttpResponseRedirect(
                reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change", args=(obj.pk,))
            )
        return HttpResponseRedirect(
            reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_add")
        )

    def has_add_permission(self, request):
        if AboutPage.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


# =========================================================================
# 3. Admission & Academic Admin Configurations
@admin.register(StudentApplication)
class StudentApplicationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'applied_grade', 'status', 'applied_at')
    list_filter = ('status', 'applied_grade')
    search_fields = ('student_name', 'parent_name', 'email')
    ordering = ('-applied_at',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_number')
    search_fields = ('name', 'room_number')


@admin.register(ClassAssignment)
class ClassAssignmentAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'classroom', 'subject', 'academic_year')
    list_filter = ('classroom', 'academic_year', 'subject')
    search_fields = ('teachername', 'subjectname')