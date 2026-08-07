from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from core.models import PrivateHighSchool


User = get_user_model()
school_info = PrivateHighSchool.objects.first()


# --- STEP 1: Email + Password Login ---
def login_view(request):
    if request.user.is_authenticated:
        return redirect('teacher_dashboard') if request.user.role == 'TEACHER' else redirect('admin_dashboard')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '').strip()

        # Check if user exists first
        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            return render(request, 'accounts/login.html')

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
                message = f"Hello {user.get_full_name() or user.first_name or 'User'},\n\nYour One-Time Password (OTP) for portal login is: {otp_code}\n\nThis code will expire in 5 minutes."
                send_mail(
                    subject,
                    message,
                    None,  # Uses DEFAULT_FROM_EMAIL
                    [user.email],
                    fail_silently=False,
                )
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


# --- LOGOUT ---
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')