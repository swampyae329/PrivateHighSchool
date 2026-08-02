from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import CustomUser, EmailOTP


# --- Inline for Email OTP History ---
class EmailOTPInline(admin.TabularInline):
    """
    Shows a user's recent OTP history directly on their edit page.
    Read-only to prevent tampering from the admin dashboard.
    """
    model = EmailOTP
    extra = 0
    readonly_fields = ('code', 'purpose', 'created_at', 'is_used', 'is_valid_status')
    can_delete = False
    ordering = ('-created_at',)

    @admin.display(description=_('Is Valid?'), boolean=True)
    def is_valid_status(self, obj):
        return obj.is_valid()


# --- Custom User Admin ---
@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    inlines = [EmailOTPInline]

    # --- Table Display View ---
    list_display = (
        'email',
        'get_full_name_display',
        'role',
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
    )
    search_fields = ('email', 'first_name', 'last_name', 'username', 'phone')
    ordering = ('-date_joined',)

    # --- Detail / Edit Form Layout ---
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {
            'fields': (
                'first_name',
                'last_name',
                'username',
                'phone',
                'bio',
                'profile_picture',
            )
        }),
        (_('Role & Access'), {
            'fields': ('role', 'is_email_verified', 'last_login_ip'),
        }),
        (_('Permissions'), {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            ),
            'classes': ('collapse',),  # Collapsible section
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    # --- Form Layout for Creating Users via Admin ---
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'first_name',
                'last_name',
                'role',
                'password1',
                'password2',
            ),
        }),
    )

    # Fields to display as read-only
    readonly_fields = ('last_login', 'date_joined', 'last_login_ip')

    # --- Custom Admin Actions ---
    actions = ['mark_email_verified', 'resend_verification_otp']

    @admin.display(description=_('Full Name'))
    def get_full_name_display(self, obj):
        return obj.get_full_name() or "—"

    @admin.action(description=_("Mark selected users' emails as Verified"))
    def mark_email_verified(self, request, queryset):
        updated_count = queryset.update(is_email_verified=True)
        self.message_user(
            request,
            _("%(count)d user(s) were successfully marked as verified.") % {'count': updated_count}
        )

    @admin.action(description=_("Generate new Verification OTP for selected users"))
    def resend_verification_otp(self, request, queryset):
        count = 0
        for user in queryset:
            EmailOTP.generate_otp(purpose='VERIFY', user=user)
            count += 1
        self.message_user(
            request,
            _("Generated new verification OTPs for %(count)d user(s).") % {'count': count}
        )


# --- Email OTP Admin ---
@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display = (
        'recipient_email',
        'code',
        'purpose',
        'created_at',
        'is_used',
        'is_valid_status',
    )
    list_filter = ('purpose', 'is_used', 'created_at')
    search_fields = ('email', 'user__email', 'code')
    readonly_fields = ('code', 'user', 'email', 'purpose', 'created_at')

    @admin.display(description=_('Recipient Email'))
    def recipient_email(self, obj):
        if obj.user:
            return format_html('<a href="{}">{}</a>', f"../customuser/{obj.user.id}/change/", obj.user.email)
        return obj.email or "—"

    @admin.display(description=_('Is Valid?'), boolean=True)
    def is_valid_status(self, obj):
        return obj.is_valid()