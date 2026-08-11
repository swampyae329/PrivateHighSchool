import string
import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings

from accounts.views import school_info
from .models import (
    HeroSection,
    AdmissionRequirement,
    ImportantNotice,
    Notice,
    FAQ,
    AdmissionApplication,
    EmailOTP,
)
from core.models import PrivateHighSchool
from .forms import StudentApplicationForm, OTPVerifyForm


def send_otp_email(recipient_email, otp_code, purpose):
    is_verify = (purpose == 'VERIFY')

    # Dynamic text based on purpose
    subject = f"{otp_code} is your email verification code" if is_verify else f"{otp_code} is your password reset code"
    title = "Email Verification Request" if is_verify else "Password Reset Request"
    body_text = "verify your email" if is_verify else "reset your password"

    # Plain text fallback for older email clients
    plain_message = (
        f"{title}\n\n"
        f"You requested to {body_text}. Use the verification code below to complete the Admission process:\n\n"
        f"{otp_code}\n\n"
        f"If you didn't request this code, you can safely ignore this email."
    )

    # HTML content matching the image layout
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>
    <body style="margin: 0; padding: 0; background-color: #121212; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #ffffff;">
        <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #121212; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="100%" style="max-width: 480px; background-color: #1e1e24; border-radius: 12px; padding: 32px; text-align: left;">
                        <!-- Heading -->
                        <tr>
                            <td style="font-size: 22px; font-weight: 700; color: #ffffff; padding-bottom: 16px;">
                                {title}
                            </td>
                        </tr>
                        <!-- Subtitle text -->
                        <tr>
                            <td style="font-size: 15px; line-height: 1.5; color: #d1d1d6; padding-bottom: 24px;">
                                You requested to {body_text}. Use the verification code below to complete the admission process:\n:
                            </td>
                        </tr>
                        <!-- OTP Code Card -->
                        <tr>
                            <td align="center" style="padding-bottom: 24px;">
                                <div style="background-color: #2a2b32; border-radius: 8px; padding: 20px; text-align: center;">
                                    <span style="font-size: 32px; font-weight: 700; letter-spacing: 10px; color: #ffffff; font-family: 'Courier New', Courier, monospace;">
                                        {otp_code}
                                    </span>
                                </div>
                            </td>
                        </tr>
                        <!-- Security Warning -->
                        <tr>
                            <td style="font-size: 14px; line-height: 1.5; color: #d1d1d6; padding-bottom: 32px;">
                                If you didn't request this code, you can safely ignore this email.
                            </td>
                        </tr>
                        <!-- Automated Footer Note -->
                        <tr>
                            <td align="center" style="font-size: 12px; color: #7c7c80; border-top: 1px solid #2c2c30; padding-top: 20px;">
                                This is an automated email. Please do not reply directly.
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    # Send email with HTML support
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        html_message=html_message
    )

def index(request):
    school_info = PrivateHighSchool.objects.first()
    hero = HeroSection.objects.first()
    requirements = AdmissionRequirement.objects.all()
    important_notices = ImportantNotice.objects.all()
    notices = Notice.objects.filter(is_active=True)
    faqs = FAQ.objects.all()

    # 🟢 hero မရှိသေးပါက Default Open ထားမည်၊ hero ရှိပါက hero.is_open Status အတိုင်း ယူမည်
    is_open = hero.is_open if hero else True

    # Form Submission Processing
    if request.method == 'POST':
        # 🔴 ကျောင်းအပ်ပိတ်ထားပါက Submit လုပ်ခွင့် မပြုဘဲ Error ပြပြီး Home Page သို့ ပြန်ညွှန်းမည်
        if not is_open:
            messages.error(
                request,
                'ယခုအချိန်တွင် ကျောင်းအပ်နှံခြင်း ကာလ ပြီးဆုံးသွားပြီ ဖြစ်ပါသဖြင့် လျှောက်လွှာကို လက်မခံနိုင်ပါသေးပါ။'
            )
            return redirect('index')

        application_form = StudentApplicationForm(request.POST, request.FILES)
        if application_form.is_valid():
            email = application_form.cleaned_data['email']
            request.session['email'] = email
            otp_code = ''.join(secrets.choice(string.digits) for _ in range(6))
            request.session['pending_otp_code'] = otp_code
            send_otp_email(email, otp_code, 'VERIFY')
            messages.success(request, "OTP sent! Check your email to complete verification.")
            data = application_form.cleaned_data.copy()

            # Convert dates to strings
            for key, value in data.items():
                if hasattr(value, 'isoformat'):  # Handles date/datetime
                    data[key] = value.isoformat()
                elif hasattr(value, 'id'):  # Handles Model Instances
                    data[key] = value.id

            request.session['application_data'] = data
            return redirect('verify_email_otp')

    else:
        form = StudentApplicationForm()

    context = {
        "hero": hero,
        "requirements": requirements,
        "important_notices": important_notices,
        "notices": notices,
        "faqs": faqs,
        "form": form,
        "school_info": school_info,
    }

    return render(request, "admissions/index.html", context)


def verify_email_otp_view(request):
    saved_otp = request.session.get('pending_otp_code')
    email = request.session.get('email')
    data = request.session.get('application_data')
    school_info = PrivateHighSchool.objects.first()


    # If session expired or missing data, redirect back
    if not saved_otp or not data:
        messages.error(request, "Session expired or invalid request. Please submit the form again.")
        return redirect('index')

    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp_code']

            if entered_otp == saved_otp:
                # 🟢 1. NOW save the Application into database ONLY after valid OTP
                application = AdmissionApplication.objects.create(**data)

                # 🟢 2. Clean up session
                del request.session['email']
                del request.session['pending_otp_code']
                del request.session['application_data']

                messages.success(request, "Email verified successfully! Your application is pending admin approval.")
                return redirect('application_detail', pk=application.pk)

            else:
                messages.error(request, "Invalid OTP code. Please try again.")
    else:
        form = OTPVerifyForm()

    return render(request, 'admissions/verify_otp.html', {'form': form, 'email': email, 'school_info': school_info})

# Submitted Form Summary & PDF Download View
def application_detail(request, pk):
    school_info = PrivateHighSchool.objects.first()
    application = get_object_or_404(AdmissionApplication, pk=pk)
    return render(request, "admissions/application_detail.html", {
        "application": application, 'school_info' : school_info
    })


