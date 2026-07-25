from django import forms
from .models import StudentApplication

class StudentApplicationForm(forms.ModelForm):
    class Meta:
        model = StudentApplication
        fields = ['student_name', 'parent_name', 'email', 'phone', 'grade_applying_for', 'address']
        widgets = {
            'student_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Student Name'}),
            'parent_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Parent Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Phone Number'}),
            'grade_applying_for': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Grade (e.g. Grade 10)'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Current Address'}),
        }