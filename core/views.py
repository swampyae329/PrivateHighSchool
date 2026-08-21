from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import AboutPage, ClassAssignment, SchoolEvent, PrivateHighSchool
import random
import os
import time
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from .forms import ContactForm, OTPForm
from .models import ContactMessage



# =========================================================================
# 1. Public Front-end Views
# =========================================================================

def home(request):
    school_info = PrivateHighSchool.objects.first()

    upcoming_events = SchoolEvent.objects.filter(status='approved').order_by('event_date')[:3]
    return render(request, 'core/home.html', {'events': upcoming_events, 'school_info': school_info})


def about_view(request):
    school_info = PrivateHighSchool.objects.first()
    about_data = AboutPage.objects.first()
    context = {'about': about_data, 'school_info': school_info}
    return render(request, 'core/about.html', context)


def teacher_list(request):
    school_info = PrivateHighSchool.objects.first()
    User = get_user_model()
    # Get all active users whose role is TEACHER
    teachers = User.objects.filter(
        role=User.Role.TEACHER,
        is_active=True
    )
    assignments = ClassAssignment.objects.all()
    context = {'teachers': teachers, 'assignments': assignments, 'school_info': school_info}
    return render(request, 'core/school_users.html', context)

# Add this new function at the very bottom of core/views.py
def event_list(request):
    school_info = PrivateHighSchool.objects.first()
    active_events = SchoolEvent.objects.filter(status='approved').order_by('-event_date')
    return render(request, 'core/event.html', {'school_info': school_info,'events': active_events })


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST, request.FILES)
        if form.is_valid():
            # 1. Handle file temporary storage if uploaded
            file_path = None
            if 'attachment' in request.FILES:
                uploaded_file = request.FILES['attachment']
                fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'temp_files/'))
                filename = fs.save(uploaded_file.name, uploaded_file)
                file_path = os.path.join('temp_files/', filename)

            # 2. Store form data temporarily in session (No DB save yet)
            request.session['pending_contact_data'] = {
                'name': form.cleaned_data['name'],
                'email': form.cleaned_data['email'],
                'subject': form.cleaned_data['subject'],
                'message': form.cleaned_data['message'],
                'attachment': file_path,
            }

            # 3. Generate OTP and store time for cooldown tracking
            otp = random.randint(100000, 999999)
            request.session['contact_otp'] = otp
            request.session['otp_sent_time'] = time.time()  # current timestamp

            # 4. Send OTP email
            send_mail(
                subject='Verify Your Contact Message',
                message=f"Hello {form.cleaned_data['name']},\n\nYour OTP code to verify your contact submission is: {otp}\n\nIf you did not request this, please ignore this email.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[form.cleaned_data['email']],
            )

            messages.info(request, 'An OTP has been sent to your email address.')
            return redirect('contact_verify_otp')
    else:
        form = ContactForm()

    return render(request, 'contact/contact_us.html', {'form': form})


def verify_otp_view(request):
    pending_data = request.session.get('pending_contact_data')
    if not pending_data:
        messages.warning(request, 'No active verification session found. Please fill out the form again.')
        return redirect('contact_us')

    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            user_otp = form.cleaned_data['otp']
            saved_otp = str(request.session.get('contact_otp'))

            if user_otp == saved_otp:
                # OTP is correct -> Save to database finally
                contact_msg = ContactMessage(
                    name=pending_data['name'],
                    email=pending_data['email'],
                    subject=pending_data['subject'],
                    message=pending_data['message'],
                )

                if pending_data['attachment']:
                    temp_full_path = os.path.join(settings.MEDIA_ROOT, pending_data['attachment'])
                    if os.path.exists(temp_full_path):
                        from django.core.files import File
                        with open(temp_full_path, 'rb') as f:
                            contact_msg.attachment.save(os.path.basename(pending_data['attachment']), File(f),
                                                        save=False)
                        os.remove(temp_full_path)

                contact_msg.save()

                # Clear session data
                for key in ['pending_contact_data', 'contact_otp', 'otp_sent_time']:
                    request.session.pop(key, None)

                messages.success(request, 'Email verified successfully! Your message has been sent.')
                return redirect('contact_us')
            else:
                messages.error(request, 'Invalid OTP code. Please try again.')
    else:
        form = OTPForm()

    return render(request, 'contact/verify_otp.html', {'form': form})


def resend_otp_view(request):
    pending_data = request.session.get('pending_contact_data')
    if not pending_data:
        messages.warning(request, 'Session expired. Please fill out the contact form again.')
        return redirect('contact_us')

    # Optional cooldown check (e.g., 60 seconds)
    last_sent_time = request.session.get('otp_sent_time', 0)
    if time.time() - last_sent_time < 60:
        remaining = int(60 - (time.time() - last_sent_time))
        messages.warning(request, f'Please wait {remaining} seconds before requesting a new OTP.')
        return redirect('verify_otp')

    # Generate new OTP
    otp = random.randint(100000, 999999)
    request.session['contact_otp'] = otp
    request.session['otp_sent_time'] = time.time()

    # Resend email
    send_mail(
        subject='New Verification Code',
        message=f"Hello {pending_data['name']},\n\nYour new OTP code is: {otp}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[pending_data['email']],
    )

    messages.success(request, 'A new OTP has been sent to your email address.')
    return redirect('verify_otp')









