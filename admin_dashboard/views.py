import string
import secrets

from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from core.models import AboutPage, StudentApplication, Teacher, Classroom, Subject, ClassAssignment,SchoolEvent, PrivateHighSchool
from django.contrib.auth import get_user_model
from django.db.models import Prefetch

# Create your views here.


# =========================================================================
# 2. Custom Admin Dashboard & Management Views
# =========================================================================

# Main Dashboard View (Lists everything for management)
def admin_dashboard(request):
    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()

    # 🌟 Prefetch ကို direct သုံးထားပါတယ် (အရှေ့က models. ဆိုတာကို ဖြုတ်ပေးထားပါတယ်)
    teachers = Teacher.objects.filter(is_active=True).prefetch_related(
        Prefetch(
            'classassignment_set',  # Reverse relation name
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )

    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_data = AboutPage.objects.first()

    # 2️⃣ Final Context Mapping (အလယ်က ညှပ်နေတဲ့ context အပိုကြီးကို ရှင်းထုတ်ထားပါတယ်)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_data': about_data,
        'school_info': school_info,
    }

    return render(request, 'admin_dashboard/dashboard.html', context)

# Action View: Handle Admission Approval/Rejection
def update_application_status(request, app_id, action):
    application = get_object_or_404(StudentApplication, id=app_id)
    if action == 'approve':
        application.status = 'approved'
        application.save()

        # Auto Email System
        subject = 'Admission Approved - Kan Zun Ahin Private High School'
        message = f'Dear {application.parent_name},\n\nThe admission for {application.student_name} has been APPROVED.\n\nBest regards,\nAdmissions Team'
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [application.email], fail_silently=False)
            messages.success(request, f'Application approved and email sent to {application.email}!')
        except Exception as e:
            messages.warning(request, f'Approved, but email failed: {str(e)}')
    elif action == 'reject':
        application.status = 'rejected'
        application.save()
        messages.error(request, f'Application for {application.student_name} has been rejected.')
    return redirect('admin_dashboard')

def generate_random_password():
    # စာလုံးအသေး ၄ လုံးကို Random ရွေးချယ်ခြင်း
    random_letters = ''.join(secrets.choice(string.ascii_lowercase) for _ in range(4))
    # ဂဏန်း ၄ လုံးကို Random ရွေးချယ်ခြင်း
    random_digits = ''.join(secrets.choice(string.digits) for _ in range(4))
    # ထိပ်ဆုံးစာလုံးကို စာလုံးကြီးပြောင်းပြီး Format ပြန်ထုတ်ပေးခြင်း (e.g., Kqxw@8492)
    return f"{random_letters.capitalize()}@{random_digits}"

# Action View: Add Teacher directly from Dashboard
def add_teacher_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        bio = request.POST.get('bio')
        image = request.FILES.get('image')

        # Username ဖန်တီးခြင်း
        base_username = name.lower().replace(" ", "")
        username = base_username
        User = get_user_model()
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        # 🎲 🌟 အသစ်ဆောက်ထားသော Random Password ကို လှမ်းခေါ်ခြင်း
        generated_password = generate_random_password()

        # အကောင့်ဆောက်ခြင်း
        user_obj = User.objects.create_user(username=username, email=email, password=generated_password)
        Teacher.objects.create(user=user_obj, name=name, bio=bio, image=image)

        # 📢 မျက်နှာပြင်ပေါ်တွင် ၎င်း Random Password အား Copy ကူးရန် တန်းပြပေးခြင်း
        messages.success(
            request,
            f'Teacher "{name}" added successfully! 🔑 Portal Account -> Username: {username} | Password: {generated_password}'
        )

    return redirect('admin_dashboard')


def generate_random_password(length=10):
    """Generates a secure random temp password if not provided."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def edit_teacher_dashboard(request, teacher_id):
    """📝 Edit Teacher Profile Details (Smart system that auto-creates an account if missing)"""
    if request.method == "POST":
        # Select related user to optimize DB queries
        teacher = get_object_or_404(
            Teacher.objects.select_related("user"), id=teacher_id
        )

        # --- 1. Extract Form Data ---
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()

        # Fallback to single 'name' field if form uses full name
        raw_name = request.POST.get("name", "").strip()
        if not first_name and raw_name:
            name_parts = raw_name.split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

        display_name = f"{first_name} {last_name}".strip() or raw_name or "Teacher"
        email = request.POST.get("email", "").strip()
        bio = request.POST.get("bio", "").strip() or None
        phone = request.POST.get("phone", "").strip() or None
        nrc_number = request.POST.get("nrc_number", "").strip() or None
        passport_number = request.POST.get("passport_number", "").strip() or None
        date_of_birth = request.POST.get("date_of_birth") or None
        permanent_address = (
            request.POST.get("permanent_address", "").strip() or None
        )
        emergency_contact_name = (
            request.POST.get("emergency_contact_name", "").strip() or None
        )
        emergency_contact_phone = (
            request.POST.get("emergency_contact_phone", "").strip() or None
        )
        date_joined_organization = (
            request.POST.get("date_joined_organization") or None
        )
        is_email_verified = request.POST.get("is_email_verified") == "on"

        profile_picture = request.FILES.get("profile_picture") or request.FILES.get(
            "image"
        )
        contract_document = request.FILES.get("contract_document")
        custom_password = request.POST.get("password", "").strip()

        try:
            with transaction.atomic():
                # --- 2. Auto-Create Account if Teacher Has No Associated User ---
                if not teacher.user:
                    if not email:
                        # Auto-generate email based on teacher's name if empty
                        slug_name = (
                            display_name.lower()
                            .replace(" ", "")
                            .translate(str.maketrans("", "", string.punctuation))
                        )
                        email = f"{slug_name}@school.com"

                    # Check for duplicate email before creation
                    if User.objects.filter(email=email).exists():
                        messages.error(
                            request,
                            f'Cannot auto-create account. Email "{email}" is already used by another user.',
                        )
                        return redirect("admin_dashboard")

                    temp_password = (
                        custom_password
                        if custom_password
                        else generate_random_password()
                    )

                    # Create user using CustomUserManager
                    user_obj = User.objects.create_teacher(
                        email=email,
                        password=temp_password,
                        first_name=first_name,
                        last_name=last_name,
                        bio=bio,
                        phone=phone,
                        nrc_number=nrc_number,
                        passport_number=passport_number,
                        date_of_birth=date_of_birth,
                        permanent_address=permanent_address,
                        emergency_contact_name=emergency_contact_name,
                        emergency_contact_phone=emergency_contact_phone,
                        date_joined_organization=date_joined_organization,
                        is_email_verified=is_email_verified,
                        profile_picture=profile_picture,
                        contract_document=contract_document,
                    )

                    teacher.user = user_obj
                    messages.info(
                        request,
                        f'🔑 Portal Account Auto-Created for {display_name} -> Email: {email} | Password: {temp_password}',
                    )

                # --- 3. Update Existing User Account ---
                else:
                    user = teacher.user

                    # Unique email check excluding current user
                    if (
                        email
                        and User.objects.filter(email=email)
                        .exclude(id=user.id)
                        .exists()
                    ):
                        messages.error(
                            request,
                            f'Email address "{email}" is already in use by another user.',
                        )
                        return redirect("admin_dashboard")

                    if email:
                        user.email = email
                    user.first_name = first_name
                    user.last_name = last_name

                    if custom_password:
                        user.set_password(custom_password)

                    # Sync all user fields
                    user.bio = bio
                    user.phone = phone
                    user.nrc_number = nrc_number
                    user.passport_number = passport_number
                    user.date_of_birth = date_of_birth
                    user.permanent_address = permanent_address
                    user.emergency_contact_name = emergency_contact_name
                    user.emergency_contact_phone = emergency_contact_phone
                    user.date_joined_organization = date_joined_organization
                    user.is_email_verified = is_email_verified

                    if profile_picture:
                        user.profile_picture = profile_picture
                    if contract_document:
                        user.contract_document = contract_document

                    user.save()

                # --- 4. Sync Legacy Teacher Model Fields ---
                teacher.name = display_name
                teacher.bio = bio
                if profile_picture:
                    teacher.image = profile_picture

                teacher.save()

            messages.success(
                request,
                f'Faculty profile for "{display_name}" updated successfully!',
            )

        except Exception as e:
            messages.error(
                request, f"Failed to update teacher profile: {str(e)}"
            )

    return redirect("admin_dashboard")
# 🔄 Toggle Teacher Duty Status (Active <-> Inactive)
def toggle_teacher_status(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    teacher.is_active = not teacher.is_active  # True ဖြစ်ရင် False ပြောင်း၊ False ဖြစ်ရင် True ပြောင်း
    teacher.save()

    status_str = "Returned to Active Duty" if teacher.is_active else "Set to Inactive (Suspended)"
    messages.warning(request, f'Status of "{teacher.name}" changed to {status_str}.')
    return redirect('admin_dashboard')


# 🔑 Reset Teacher Password to Default (Teacher@2026)
def reset_teacher_password(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)

    if teacher.user:
        user_obj = teacher.user
        # 🎲 🌟 Reset ချသည့်အခါတိုင်းလည်း Random Password အသစ်ပြောင်းပေးခြင်း
        new_random_password = generate_random_password()

        user_obj.set_password(new_random_password)
        user_obj.save()

        # 📢 ပြောင်းလဲသွားသော Password အသစ်စက်စက်အား Admin သိရှိရန် ပြသခြင်း
        messages.success(
            request,
            f'🔑 Password for "{teacher.name}" has been successfully reset to a new secure password: "{new_random_password}"'
        )
    else:
        messages.error(request, f'This teacher does not have a system account linked yet.')

    return redirect('admin_dashboard')


def add_classroom_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        room_number = request.POST.get('room_number')
        Classroom.objects.create(name=name, room_number=room_number)
        messages.success(request, f'Classroom "{name}" has been created successfully!')
    return redirect('admin_dashboard')


# 📚 Add New Subject
def add_subject_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')

        # Code တူညီမှုရှိမရှိ စစ်ဆေးခြင်း
        if Subject.objects.filter(code=code).exists():
            messages.error(request, f'Subject Code "{code}" already exists!')
        else:
            Subject.objects.create(name=name, code=code)
            messages.success(request, f'Subject "{name}" has been added successfully!')
    return redirect('admin_dashboard')


# Action View: Create Class Assignment directly from Dashboard
def create_assignment_dashboard(request):
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher')
        classroom_id = request.POST.get('classroom')
        subject_id = request.POST.get('subject')
        academic_year = request.POST.get('academic_year')

        teacher = get_object_or_404(Teacher, id=teacher_id)
        classroom = get_object_or_404(Classroom, id=classroom_id)
        subject = get_object_or_404(Subject, id=subject_id)

        try:
            ClassAssignment.objects.create(
                teacher=teacher, classroom=classroom, subject=subject, academic_year=academic_year
            )
            messages.success(request, f'Assigned {teacher.name} to {classroom.name} successfully!')
        except Exception:
            messages.error(request, 'This specific assignment already exists for this academic year.')

    return redirect('admin_dashboard')

def add_event_dashboard(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        event_date = request.POST.get('event_date')
        image = request.FILES.get('image')

        SchoolEvent.objects.create(title=title, description=description, event_date=event_date, image=image)
        messages.success(request, f'New Event "{title}" published successfully!')
    return redirect('admin_dashboard')


def edit_event_dashboard(request, event_id):
    if request.method == 'POST':
        event = get_object_or_404(SchoolEvent, id=event_id)
        event.title = request.POST.get('title')
        event.description = request.POST.get('description')
        event.event_date = request.POST.get('event_date')

        # 📷 Banner ပုံအသစ်တင်ရင် အစားထိုးပေးခြင်း
        if request.FILES.get('image'):
            event.image = request.FILES.get('image')

        event.save()
        messages.success(request, f'Event "{event.title}" updated successfully!')
    return redirect('admin_dashboard')


# 🗑️ Delete Event Permanently
def delete_event_dashboard(request, event_id):
    event = get_object_or_404(SchoolEvent, id=event_id)
    title = event.title

    # Storage ထဲက Banner ပုံပါ တစ်ပါတည်း ဖျက်ချခြင်း
    if event.image:
        event.image.delete(save=False)

    event.delete()
    messages.error(request, f'Event "{title}" has been permanently deleted.')
    return redirect('admin_dashboard')

# Add this new function at the very bottom of core/views.py
def event_list(request):
    school_info = SchoolEvent.objects.first()
    active_events = SchoolEvent.objects.filter(is_active=True).order_by('-event_date')
    return render(request, 'core/event.html', {'school_info': school_info,'events': active_events })


def update_about_dashboard(request):
    if request.method == 'POST':
        action_type = request.POST.get('action_type')

        # ဒေတာဘေ့စ်ထဲက နგိုရှိပြီးသား About ဒေတာကို ဆွဲထုတ်ခြင်း၊ မရှိသေးရင် အသစ်ဆောက်ခြင်း
        about_page = AboutPage.objects.first()
        if not about_page:
            about_page = AboutPage.objects.create()

        # 📜 ၁။ Our Story အပိုင်းကို ပြင်ခြင်း သိုမဟုတ် ဖျက်ခြင်း
        if action_type == 'update_story':
            about_page.title = request.POST.get('title')
            about_page.story = request.POST.get('story')
            messages.success(request, 'School Story has been updated successfully!')
        elif action_type == 'delete_story':
            about_page.title = ""
            about_data = about_page.story = ""
            messages.success(request, 'School Story has been cleared.')

        # 🎯 ၂။ Vision & Mission အပိုင်းကို ပြင်ခြင်း သိုမဟုတ် ဖျက်ခြင်း
        elif action_type == 'update_vision_mission':
            about_page.vision = request.POST.get('vision')
            about_page.mission = request.POST.get('mission')
            messages.success(request, 'Vision & Mission statements updated successfully!')
        elif action_type == 'delete_vision_mission':
            about_page.vision = ""
            about_page.mission = ""
            messages.success(request, 'Vision & Mission statements have been cleared.')

        # 👨‍🏫 ၃။ Principal Desk အပိုင်းကို ပြင်ခြင်း သိုမဟုတ် ဖျက်ခြင်း
        elif action_type == 'update_principal':
            about_page.principal_name = request.POST.get('principal_name')
            about_page.principal_message = request.POST.get('principal_message')
            if request.FILES.get('principal_image'):
                about_page.principal_image = request.FILES.get('principal_image')
            messages.success(request, "Principal's Desk information updated successfully!")
        elif action_type == 'delete_principal':
            about_page.principal_name = ""
            about_page.principal_message = ""
            if about_page.principal_image:
                about_page.principal_image.delete(save=False) # ပုံဟောင်းကို storage ထဲကပါ အပြီးဖျက်ခြင်း
                about_page.principal_image = None
            messages.success(request, "Principal's Desk information has been removed.")

        # ပြင်ဆင်/ဖျက်သိမ်းပြီးသမျှကို ဒေတာဘေ့စ်ထဲ သိမ်းဆည်းခြင်း
        about_page.save()

    return redirect('admin_dashboard')

def add_teacher_dashboard(request):
    User = get_user_model()
    if request.method == 'POST':
        # --- 1. Essential Credentials ---
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password = request.POST.get('password') or "Teacher@2026"

        # Basic Validation
        if not email or not first_name:
            messages.error(request, 'Email and First Name are required fields.')
            return redirect('admin_dashboard')

        if User.objects.filter(email=email).exists():
            messages.error(request, f'A user with email "{email}" already exists.')
            return redirect('admin_dashboard')

        # --- 2. Profile & Identification Fields ---
        bio = request.POST.get('bio', '').strip() or None
        phone = request.POST.get('phone', '').strip() or None
        nrc_number = request.POST.get('nrc_number', '').strip() or None
        passport_number = request.POST.get('passport_number', '').strip() or None
        date_of_birth = request.POST.get('date_of_birth') or None

        # --- 3. Legal & Contact Fields ---
        permanent_address = request.POST.get('permanent_address', '').strip() or None
        emergency_contact_name = request.POST.get('emergency_contact_name', '').strip() or None
        emergency_contact_phone = request.POST.get('emergency_contact_phone', '').strip() or None

        # --- 4. Employment & Account Status Fields ---
        date_joined_organization = request.POST.get('date_joined_organization') or None
        is_email_verified = request.POST.get('is_email_verified') == 'on'  # Checkbox boolean

        # --- 5. File Uploads ---
        profile_picture = request.FILES.get('profile_picture')
        contract_document = request.FILES.get('contract_document')

        # --- 6. Creation inside Atomic Transaction ---
        try:
            with transaction.atomic():
                # Uses CustomUserManager.create_teacher()
                teacher_user = User.objects.create_teacher(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    # Optional/Nullable Fields
                    bio=bio,
                    phone=phone,
                    nrc_number=nrc_number,
                    passport_number=passport_number,
                    date_of_birth=date_of_birth,
                    permanent_address=permanent_address,
                    emergency_contact_name=emergency_contact_name,
                    emergency_contact_phone=emergency_contact_phone,
                    date_joined_organization=date_joined_organization,
                    is_email_verified=is_email_verified,
                    # Media Files
                    profile_picture=profile_picture,
                    contract_document=contract_document,
                )

                # If you maintain a secondary legacy `Teacher` model tied via OneToOne
                if 'Teacher' in globals():
                    Teacher.objects.create(
                        user=teacher_user,
                        name=f"{first_name} {last_name}".strip(),
                        bio=bio,
                        image=profile_picture
                    )

            messages.success(
                request,
                f'Teacher "{first_name} {last_name}" added successfully! 🔑 Credentials -> Email: {email} | Password: {password}'
            )

        except Exception as e:
            messages.error(request, f'Failed to create teacher account: {str(e)}')

    return redirect('admin_dashboard')