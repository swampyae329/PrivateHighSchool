from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils.translation import gettext_lazy as _
from .models import CustomUser


class TeacherCreationForm(UserCreationForm):
    """
    Form for Super Admins / HR to onboard new Teachers into the system.
    Automatically forces role="TEACHER" on save and validates identity details.
    """

    class Meta:
        model = CustomUser
        fields = (
            'email',
            'first_name',
            'last_name',
            'phone',
            'date_of_birth',
            'nrc_number',
            'passport_number',
            'permanent_address',
            'date_joined_organization',
            'contract_document',
            'emergency_contact_name',
            'emergency_contact_phone',
            'bio',
            'profile_picture',
        )
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'date_joined_organization': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'permanent_address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure mandatory identity fields are required
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        # Enforce TEACHER role assignment
        user.role = CustomUser.Role.TEACHER

        # Fallback username set from email prefix if left blank
        if not user.username:
            user.username = user.email.split('@')[0]

        if commit:
            user.save()
        return user


class TeacherProfileChangeForm(UserChangeForm):
    """
    Administrative form for full user profile management in dashboard/admin panel.
    Disables direct password field input (handled via Django standard reset flow).
    """
    password = None  # Suppress default password widget

    class Meta:
        model = CustomUser
        fields = (
            'email',
            'first_name',
            'last_name',
            'role',
            'phone',
            'profile_picture',
            'bio',
            'nrc_number',
            'passport_number',
            'date_of_birth',
            'permanent_address',
            'date_joined_organization',
            'contract_document',
            'emergency_contact_name',
            'emergency_contact_phone',
            'is_active',
            'is_email_verified',
        )
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'date_joined_organization': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'permanent_address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class TeacherSelfUpdateForm(forms.ModelForm):
    """
    Restricted profile form for teachers editing their own profile details.
    Locks sensitive administration attributes like NRC, contract, and email.
    """

    class Meta:
        model = CustomUser
        fields = (
            'phone',
            'profile_picture',
            'bio',
            'permanent_address',
            'emergency_contact_name',
            'emergency_contact_phone',
        )
        widgets = {
            'permanent_address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }