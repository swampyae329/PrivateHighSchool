from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    Admin interface customization for CustomUser extending Django's BaseUserAdmin.
    """

    # --- Display Configuration ---
    list_display = (
        'email',
        'get_full_name',
        'role',
        'phone',
        'is_email_verified',
        'is_staff',
        'is_active',
        'date_joined',
    )
    list_filter = (
        'role',
        'is_email_verified',
        'is_staff',
        'is_superuser',
        'is_active',
        'date_joined',
    )
    search_fields = (
        'email',
        'first_name',
        'last_name',
        'nrc_number',
        'passport_number',
        'phone',
    )
    ordering = ('-date_joined',)

    # --- Detail View Fieldsets ---
    # Organized fieldsets for viewing/editing existing users
    fieldsets = (
        (_('Credentials & Role'), {
            'fields': ('email', 'password', 'username', 'role')
        }),
        (_('Personal Information'), {
            'fields': (
                'first_name',
                'last_name',
                'nrc_number',
                'passport_number',
                'date_of_birth',
                'phone',
                'bio',
                'profile_picture',
                'permanent_address',
            )
        }),
        (_('Emergency Contact'), {
            'classes': ('collapse',),
            'fields': (
                'emergency_contact_name',
                'emergency_contact_phone',
            )
        }),
        (_('Employment & Legal Documents'), {
            'classes': ('collapse',),
            'fields': (
                'date_joined_organization',
                'contract_document',
            )
        }),
        (_('Security & OTP Details'), {
            'classes': ('collapse',),
            'fields': (
                'is_email_verified',
                'otp_code',
                'otp_created_at',
                'last_login_ip',
            )
        }),
        (_('Permissions & Status'), {
            'classes': ('collapse',),
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            )
        }),
        (_('Important Dates'), {
            'classes': ('collapse',),
            'fields': ('last_login', 'date_joined')
        }),
    )

    # --- Add User Fieldsets ---
    # Used when creating a new user through admin interface
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'password1',
                'password2',
                'role',
                'first_name',
                'last_name',
                'is_staff',
                'is_active',
            ),
        }),
    )

    # --- Readonly Fields ---
    readonly_fields = ('last_login', 'date_joined', 'last_login_ip', 'otp_created_at')

    # Custom field helper to show small avatar preview in list view (optional helper)
    def avatar_preview(self, obj):
        if obj.profile_picture:
            return format_html(
                '<img src="{}" style="width: 35px; height: 35px; border-radius: 50%; object-fit: cover;" />',
                obj.profile_picture.url)
        return "-"

    avatar_preview.short_description = _("Avatar")