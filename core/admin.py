from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from .models import PrivateHighSchool, AboutPage  # 🌟 AboutPage model ကိုပါ တွဲပြီး import လုပ်လိုက်ပါတယ်

# =========================================================================
# ၁။ Private High School Admin Configuration (နဂိုရှိပြီးသားကုဒ်)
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
            'fields': ('moe_registration_number', 'license_issued_date', 'license_expiry_date',
                       'is_active_registration'),
            'classes': ('collapse',),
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
# ၂။ About Page Admin Configuration (အသစ်ထပ်တိုးလိုက်သော ကုဒ်)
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

    # 🌟 အသစ်ထပ်တိုးရန် ကြိုးစားပါက ရှိပြီးသား Data ဆီသို တိုက်ရိုက် ရောက်ရှိသွားစေမည့်စနစ်
    def changelist_view(self, request, extra_context=None):
        if AboutPage.objects.exists():
            obj = AboutPage.objects.first()
            return HttpResponseRedirect(
                reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change", args=(obj.pk,))
            )
        return HttpResponseRedirect(
            reverse(f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_add")
        )

    # ဒေတာတစ်ခု ရှိနှင့်ပြီးသားဖြစ်ပါက Add Button ကို ဖျောက်ထားမည်
    def has_add_permission(self, request):
        if AboutPage.objects.exists():
            return False
        return super().has_add_permission(request)

    # မတော်တဆ ဖျက်မိခြင်းမှ ကာကွယ်ရန် ပိတ်ထားမည်
    def has_delete_permission(self, request, obj=None):
        return False