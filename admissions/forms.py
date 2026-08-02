from django import forms
from .models import AdmissionApplication


class StudentApplicationForm(forms.ModelForm):
    # 🟢 Label ကို မြန်မာလိုထားပြီး Placeholder ကို အင်္ဂလိပ်လို ထားရှိပါသည်
    father_name = forms.CharField(
        required=False,
        label="ဖခင်အမည်",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Father's Name (Optional)"}
        )
    )
    father_nrc = forms.CharField(
        required=False,
        label="ဖခင် မှတ်ပုံတင်နံပါတ်",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Father's NRC (Optional)"}
        )
    )

    mother_name = forms.CharField(
        required=False,
        label="မိခင်အမည်",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Mother's Name (Optional)"}
        )
    )
    mother_nrc = forms.CharField(
        required=False,
        label="မိခင် မှတ်ပုံတင်နံပါတ်",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Mother's NRC (Optional)"}
        )
    )

    guardian_name = forms.CharField(
        required=False,
        label="အုပ်ထိန်းသူအမည် (ဖခင်/မိခင် မဟုတ်ပါက)",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Guardian's Name (Optional)"}
        )
    )
    guardian_nrc = forms.CharField(
        required=False,
        label="အုပ်ထိန်းသူ မှတ်ပုံတင်နံပါတ်",
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': "Enter Guardian's NRC (Optional)"}
        )
    )

    class Meta:
        model = AdmissionApplication
        fields = [
            'student_name', 'student_nrc', 'date_of_birth', 'gender', 'grade_applying_for',
            'father_name', 'father_nrc',
            'mother_name', 'mother_nrc',
            'guardian_name', 'guardian_nrc',
            'phone', 'email', 'address'
        ]

        # 🟢 Labels များကို မြန်မာလို သတ်မှတ်ခြင်း
        labels = {
            'student_name': 'ကျောင်းသား/သူ အမည်',
            'student_nrc': 'ကျောင်းသား/သူ မှတ်ပုံတင်နံပါတ်',
            'date_of_birth': 'ကျောင်းသား/သူ မွေးသက္ကရာဇ်',
            'gender': 'ကျား / မ',
            'grade_applying_for': 'လျှောက်ထားသည့် အတန်း',
            'phone': 'ဆက်သွယ်ရန် ဖုန်းနံပါတ်',
            'email': 'အီးမေးလ်',
            'address': 'နေရပ်လိပ်စာ',
        }

        widgets = {
            'student_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Student Name'}),
            'student_nrc': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Enter Student NRC (optional)'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'grade_applying_for': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'e.g., Grade 10 / Grade 11'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Contact Phone Number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email Address'}),
            'address': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Current Full Address'}),
        }

    def clean(self):
        cleaned_data = super().clean()

        father_name = cleaned_data.get('father_name')
        father_nrc = cleaned_data.get('father_nrc')
        mother_name = cleaned_data.get('mother_name')
        mother_nrc = cleaned_data.get('mother_nrc')
        guardian_name = cleaned_data.get('guardian_name')
        guardian_nrc = cleaned_data.get('guardian_nrc')

        has_at_least_one_guardian = bool(father_name or mother_name or guardian_name)
        if not has_at_least_one_guardian:
            raise forms.ValidationError(
                "ဖခင်၊ မိခင် သို့မဟုတ် အုပ်ထိန်းသူ ၃ ဦးထဲမှ အနည်းဆုံး ၁ ဦး၏ အချက်အလက်ကို ဖြည့်သွင်းပေးရပါမည်။"
            )

        if father_name and not father_nrc:
            self.add_error('father_nrc', "ဖခင်အမည် ဖြည့်သွင်းထားပါက ဖခင်မှတ်ပုံတင်နံပါတ်ပါ ဖြည့်ပေးရန် လိုအပ်ပါသည်။")
        if mother_name and not mother_nrc:
            self.add_error('mother_nrc', "မိခင်အမည် ဖြည့်သွင်းထားပါက မိခင်မှတ်ပုံတင်နံပါတ်ပါ ဖြည့်ပေးရန် လိုအပ်ပါသည်။")
        if guardian_name and not guardian_nrc:
            self.add_error('guardian_nrc',
                           "အုပ်ထိန်းသူအမည် ဖြည့်သွင်းထားပါက အုပ်ထိန်းသူမှတ်ပုံတင်နံပါတ်ပါ ဖြည့်ပေးရန် လိုအပ်ပါသည်။")

        return cleaned_data


class OTPVerifyForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={'placeholder': '6-digit OTP'})
    )