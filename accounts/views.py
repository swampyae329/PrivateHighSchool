from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from core.models import PrivateHighSchool
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


User = get_user_model()
school_info = PrivateHighSchool.objects.first()


# --- STEP 1: Email + Password Login ---
def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'TEACHER':
            return redirect('teacher_dashboard')
        if request.user.role == 'SUPER_ADMIN' or request.user.role == 'DEFAULT_SUPER_ADMIN':
            return redirect('admin_dashboard')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '').strip()

        # Check if user exists first
        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            return redirect('login')
        # Authenticate username/email & password
        user = authenticate(request, username=email, password=password)

        if user is not None:
            if not user.is_active:
                messages.error(request, 'Your account is disabled. Please contact admin.')
                return redirect('login')

            # Generate OTP & Send Email
            otp_code = user.generate_otp()

            try:
                subject = "🔑 Your School Portal Login OTP"
                user_name = user.get_full_name() or user.first_name or 'User'

                # 1. HTML Template ထဲ ပိုပေးမည့် Data များ
                context = {
                    'user_name': user_name,
                    'otp_code': otp_code,
                }

                # 2. HTML template ကို render လုပ်ခြင်း
                html_content = render_to_string('accounts/otp_email.html', context)
                # HTML မပွင့်သော mail client များအတွက် plain text ပြောင်းခြင်း
                text_content = f"Hello {user_name},\n\nYour One-Time Password (OTP) for portal login is: {otp_code}\n\nThis code will expire in 5 minutes."

                # 3. Email တည်ဆောက်ပြီး ပိုခြင်း
                msg = EmailMultiAlternatives(
                    subject=subject,
                    body=text_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[user.email]
                )
                msg.attach_alternative(html_content, "text/html")
                msg.send(fail_silently=False)
            except Exception as e:
                messages.error(request, f"Failed to send OTP email: {str(e)}")
                return redirect('login')

            # Store pre-authenticated user ID in session for Step 2
            request.session['pre_otp_user_id'] = user.id
            messages.success(request, f"OTP sent to {user.email}. Please verify below.")
            return redirect('verify_otp')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html',{'school_info':school_info})


# --- STEP 2: Verify Gmail OTP ---
def verify_otp_view(request):
    user_id = request.session.get('pre_otp_user_id')

    if not user_id:
        messages.error(request, 'Session expired. Please log in again.')
        return redirect('login')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect('login')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp_code', '').strip()

        if user.is_otp_valid(entered_otp):
            # Clear temporary session & OTP fields
            del request.session['pre_otp_user_id']
            user.clear_otp()

            # Complete Django Authentication
            login(request, user)
            messages.success(request, f"Welcome back, {user.get_full_name() or user.email}!")

            # Redirect based on role
            if user.role == 'TEACHER':
                return redirect('teacher_dashboard')
            if user.role == 'SUPER_ADMIN':
                return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid or expired OTP code. Please try again.')


    return render(request, 'accounts/verify_otp.html', {'user_email': user.email,'school_info':school_info})

# --- STEP 3: Resend OTP ---
def resend_otp(request):
    user_id = request.session.get('pre_otp_user_id')

    if not user_id:
        messages.error(request, 'Session expired. Please log in again.')
        return redirect('login')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User not found. Please log in again.')
        return redirect('login')

    # Generate new OTP & Send Email
    otp_code = user.generate_otp()

    try:
        subject = "🔑 Your New School Portal Login OTP"
        user_name = user.get_full_name() or user.first_name or 'User'

        context = {
            'user_name': user_name,
            'otp_code': otp_code,
        }

        html_content = render_to_string('accounts/otp_email.html', context)
        text_content = f"Hello {user_name},\n\nYour new One-Time Password (OTP) for portal login is: {otp_code}\n\nThis code will expire in 5 minutes."

        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)

        messages.success(request, f"A new OTP has been sent to {user.email}.")
    except Exception as e:
        messages.error(request, f"Failed to resend OTP email: {str(e)}")

    return redirect('verify_otp')

# --- LOGOUT ---
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')