from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from .models import PrivateHighSchool


@admin.register(PrivateHighSchool)
class PrivateHighSchoolAdmin(admin.ModelAdmin):
    # --- Layout Configurations ---
    fieldsets = (
        (_("Basic Information"), {
            'fields': ('name_en', 'name_mm', 'slug')
        }),
        (_("Visual Assets"), {
            'fields': ('logo', 'favicon'),
            'description': _("Uploaded assets will be standardized automatically.")
        }),
        (_("MOE Regulatory Compliance"), {
            'fields': ('moe_registration_number', 'license_issued_date', 'license_expiry_date',
                       'is_active_registration'),
            'classes': ('collapse',),  # Collapsible section for cleaner view
        }),
        (_("Educational Structure (KG+12)"), {
            'fields': ('curriculum_type', 'offers_grade_10', 'offers_grade_11', 'offers_grade_12',
                       'has_boarding_hostel'),
        }),
        (_("Location & Contact"), {
            'fields': ('region_state', 'township', 'address_details', 'primary_phone', 'email', 'website'),
        }),
        (_("System Metadata"), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    prepopulated_fields = {'slug': ('name_en',)}
    readonly_fields = ('created_at', 'updated_at')

    # --- Singleton Magic Links & Overrides ---

    def changelist_view(self, request, extra_context=None):
        """
        Redirects directly to the edit page of the single instance (ID=1)
        if it already exists, skipping the unnecessary list view.
        """
        if PrivateHighSchool.objects.exists():
            # Get the first (and only) instance ID
            obj = PrivateHighSchool.objects.first()
            return HttpResponseRedirect(
                reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change", args=(obj.pk,))
            )
        # If no instance exists yet, forward them to the add form
        return HttpResponseRedirect(
            reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_add")
        )

    def has_add_permission(self, request):
        """Disables the 'Add' button if an instance already exists."""
        if PrivateHighSchool.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        """Optional: Prevents accidental deletion of the school configuration."""
        return False