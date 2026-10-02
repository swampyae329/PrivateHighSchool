import string
import secrets
from django.db import transaction

from core.models import AboutPage, StudentApplication, Classroom, Subject, ClassAssignment,SchoolEvent, PrivateHighSchool, ContactMessage
from accounts.models import CustomUser
from django.contrib.auth import get_user_model
from django.db.models import Prefetch
from django.shortcuts import render, redirect, get_object_or_404
from admissions.models import (
    HeroSection,
    AdmissionRequirement,
    ImportantNotice,
    Notice,
    FAQ,
    AdmissionApplication
)
from gallery.models import Album,GalleryImage
from core.models import SchoolEvent, NewsImage
from .forms import SchoolEventForm, NewsImageForm



import re
from playwright.sync_api import sync_playwright
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string

# Create your views here.
Teacher = get_user_model()
Admin = get_user_model()
User = get_user_model()

# =========================================================================
# 2. Custom Admin Dashboard & Management Views
# =========================================================================

# Main Dashboard View (Lists everything for management)
@login_required(login_url='login')
def admin_dashboard(request,section='school'):
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')
    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,  # Teacher တွေကိုပဲ သီးသန့်စစ်ထုတ်ခြင်း
        is_active=True
    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            # Reverse relation (ClassAssignment ထဲမှာ author/teacher field ကို တိုက်ရိုက်ချိတ်ထားလျှင်)
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )



    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()
    # Fetch Hero Section singleton
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)
    # List valid sections to prevent arbitrary values
    valid_sections = ['school', 'admissions', 'teachers', 'assignments', 'events', 'about']

    if section not in valid_sections:
        section = 'school'  # Default fallback
    # 2️⃣ Final Context Mapping (အလယ်က ညှပ်နေတဲ့ context အပိုကြီးကို ရှင်းထုတ်ထားပါတယ်)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,  # 👈 ဆရာမများ၏ Pending Request များ ဤနေရာမှတစ်ဆင့် ရောက်သွားပါမည်
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
        'active_section': section,
        # ... မိမိ၏ တခြား context များ (teachers, classrooms, etc.) ...
    }

    return render(request, 'admin_dashboard/school_settings.html', context)

@login_required(login_url='login')
def admin_dashboard_admissions(request,section='school'):
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')
    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,  # Teacher တွေကိုပဲ သီးသန့်စစ်ထုတ်ခြင်း
        is_active=True
    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            # Reverse relation (ClassAssignment ထဲမှာ author/teacher field ကို တိုက်ရိုက်ချိတ်ထားလျှင်)
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )



    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()
    # Fetch Hero Section singleton
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)
    # List valid sections to prevent arbitrary values
    valid_sections = ['school', 'admissions', 'teachers', 'assignments', 'events', 'about']

    if section not in valid_sections:
        section = 'school'  # Default fallback
    # 2️⃣ Final Context Mapping (အလယ်က ညှပ်နေတဲ့ context အပိုကြီးကို ရှင်းထုတ်ထားပါတယ်)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,  # 👈 ဆရာမများ၏ Pending Request များ ဤနေရာမှတစ်ဆင့် ရောက်သွားပါမည်
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
        'active_section': section,
        # ... မိမိ၏ တခြား context များ (teachers, classrooms, etc.) ...
    }

    return render(request, 'admin_dashboard/admissions.html', context)

@login_required(login_url='login')
def admin_dashboard_manage_faculty(request,section='school'):
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')
    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,  # Teacher တွေကိုပဲ သီးသန့်စစ်ထုတ်ခြင်း

    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            # Reverse relation (ClassAssignment ထဲမှာ author/teacher field ကို တိုက်ရိုက်ချိတ်ထားလျှင်)
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )
    admins = Admin.objects.filter(
        role=Admin.Role.SUPER_ADMIN,
    )
    default_admin = Admin.objects.filter(
        role=Admin.Role.DEFAULT_SUPER_ADMIN,
    )
    all_admin = Admin.objects.filter(
        role__in=[Admin.Role.SUPER_ADMIN, Admin.Role.DEFAULT_SUPER_ADMIN]
    )


    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()
    # Fetch Hero Section singleton
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)

    # 2️⃣ Final Context Mapping (အလယ်က ညှပ်နေတဲ့ context အပိုကြီးကို ရှင်းထုတ်ထားပါတယ်)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,  # 👈 ဆရာမများ၏ Pending Request များ ဤနေရာမှတစ်ဆင့် ရောက်သွားပါမည်
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
        'admins': admins,
        'default_admin': default_admin,
        'all_admin': all_admin,
        # ... မိမိ၏ တခြား context များ (teachers, classrooms, etc.) ...
    }

    return render(request, 'admin_dashboard/school_users.html', context)


@login_required(login_url='login')
def admin_dashboard_course_allocation(request):
    # =========================================================
    # 🌟 NEW: Form မှ ပို့လိုက်သော Course Allocation ကို လက်ခံပြီး သိမ်းမည့်အပိုင်း 🌟
    # =========================================================
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher_id')
        classroom_id = request.POST.get('classroom_id')  # HTML form မှ name='classroom_id' ဟု ပေးထားရန်လိုသည်
        subject_id = request.POST.get('subject_id')  # HTML form မှ name='subject_id' ဟု ပေးထားရန်လိုသည်
        academic_year = request.POST.get('academic_year')  # HTML form မှ name='academic_year' ဟု ပေးထားရန်လိုသည်

        # Data အားလုံး ပါ/မပါ စစ်ဆေးပြီးမှ သိမ်းပါမည်
        if teacher_id and classroom_id and subject_id:
            ClassAssignment.objects.create(
                teacher_id=teacher_id,
                classroom_id=classroom_id,
                subject_id=subject_id,
                academic_year=academic_year
            )
            messages.success(request, "Course Allocation ကို အောင်မြင်စွာ သတ်မှတ်ပေးလိုက်ပါပြီ။")
        else:
            messages.error(request, "လိုအပ်သော အချက်အလက်များကို အပြည့်အစုံ ရွေးချယ်ပေးပါ။")

        return redirect('admin_dashboard_course_allocation')
    # =========================================================

    # ----------------------------------------------------------------------
    # အောက်ပါအပိုင်းများသည် အစ်ကို့မူလရှိပြီးသား Data များကို ဆွဲထုတ်သော အပိုင်းဖြစ်ပါသည်
    # ----------------------------------------------------------------------
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')

    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,
        is_active=True
    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )

    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)

    # 2️⃣ Final Context Mapping
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
    }

    return render(request, 'admin_dashboard/assignments.html', context)


@login_required(login_url='login')
def admin_dashboard_school_events(request):
    # =========================================================
    # 🌟 NEW: Form ကနေ Event အသစ်တင်တာကို လက်ခံသိမ်းဆည်းမည့်အပိုင်း 🌟
    # =========================================================
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        event_date = request.POST.get('event_date')
        image = request.FILES.get('image')

        # Model အတိုင်း Data သိမ်းမည် (Category ကို လုံးဝ ဖြုတ်ထားပါသည်)
        SchoolEvent.objects.create(
            title=title,
            description=description,
            event_date=event_date,
            image=image,
            author=request.user,  # ဘယ် Admin တင်တာလဲ မှတ်သားရန်
            status='approved'  # Public Events စာမျက်နှာတွင် ချက်ချင်းပေါ်ရန်
        )

        messages.success(request, f'New Event "{title}" published successfully!')
        return redirect('admin_dashboard_school_events')
    # =========================================================

    # ----------------------------------------------------------------------
    # အောက်ပါအပိုင်းများသည် အစ်ကို့မူလရှိပြီးသား Data များကို ဆွဲထုတ်သော အပိုင်းဖြစ်ပါသည်
    # ----------------------------------------------------------------------
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')
    reject_events = SchoolEvent.objects.filter(status__iexact='Rejected').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')

    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,
        is_active=True
    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )

    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()

    # Fetch Hero Section singleton
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)

    # 2️⃣ Final Context Mapping
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
        'reject_events': reject_events,
    }

    return render(request, 'admin_dashboard/events.html', context)

@login_required(login_url='login')
def admin_dashboard_edit_about(request,section='school'):
    pending_events = SchoolEvent.objects.filter(status__iexact='pending').order_by('-created_at')

    # Approve / Live ဖြစ်ပြီးသား Event များ
    published_events = SchoolEvent.objects.filter(status__in=['approved', 'published', 'Approved']).order_by(
        '-event_date')
    # 1️⃣ Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(
        role=Teacher.Role.TEACHER,  # Teacher တွေကိုပဲ သီးသန့်စစ်ထုတ်ခြင်း
        is_active=True
    ).prefetch_related(
        Prefetch(
            'classassignment_set',
            # Reverse relation (ClassAssignment ထဲမှာ author/teacher field ကို တိုက်ရိုက်ချိတ်ထားလျှင်)
            queryset=ClassAssignment.objects.select_related('classroom', 'subject')
        )
    )



    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_page = AboutPage.objects.first()
    # Fetch Hero Section singleton
    hero_section, _ = HeroSection.objects.get_or_create(pk=1)
    # List valid sections to prevent arbitrary values
    valid_sections = ['school', 'admissions', 'teachers', 'assignments', 'events', 'about']

    if section not in valid_sections:
        section = 'school'  # Default fallback
    # 2️⃣ Final Context Mapping (အလယ်က ညှပ်နေတဲ့ context အပိုကြီးကို ရှင်းထုတ်ထားပါတယ်)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'classrooms': classrooms,
        'assignments': assignments,
        'recent_applications': recent_applications,
        'events': all_events,
        'about_page': about_page,
        'school_info': school_info,
        'pending_events': pending_events,  # 👈 ဆရာမများ၏ Pending Request များ ဤနေရာမှတစ်ဆင့် ရောက်သွားပါမည်
        'published_events': published_events,
        'hero_section': hero_section,
        'admission_requirements': AdmissionRequirement.objects.all(),
        'important_notices': ImportantNotice.objects.all(),
        'broadcast_notices': Notice.objects.all(),
        'faqs': FAQ.objects.all(),
        'applications': AdmissionApplication.objects.all().order_by('-created_at'),
        'active_section': section,
        # ... မိမိ၏ တခြား context များ (teachers, classrooms, etc.) ...
    }

    return render(request, 'admin_dashboard/edit_about.html', context)




@login_required(login_url='login')
def update_application_status_dashboard(request, app_id):
    if request.method == 'POST':
        app = get_object_or_404(AdmissionApplication, pk=app_id)
        new_status = request.POST.get('status')

        if new_status in ['pending', 'approved', 'rejected']:
            app.status = new_status
            app.save()

            if new_status == 'approved':
                subject = "Your application is confirmed"
                guardian = app.guardian_name
                student = app.student_name

                # 1. Render HTML template to string
                context = {'application': app}
                html_string = render_to_string('admin_dashboard/application_detail_pdf.html', context, request=request)

                # 2. Generate PDF bytes using Playwright Headless Chromium
                pdf_file = None
                try:
                    with sync_playwright() as p:
                        browser = p.chromium.launch(headless=True)
                        page = browser.new_page()

                        page.set_content(html_string, wait_until='networkidle')

                        pdf_file = page.pdf(
                            format='A4',
                            print_background=True,
                            margin={'top': '10mm', 'bottom': '10mm', 'left': '10mm', 'right': '10mm'}
                        )
                        browser.close()
                except Exception as e:
                    messages.error(request, f"Error generating application PDF: {str(e)}")
                    return redirect('admin_dashboard_admissions')

                if not pdf_file:
                    messages.error(request, "Error generating application PDF.")
                    return redirect('admin_dashboard_admissions')

                # 3. Email message setup
                text_content = f"Hello {guardian},\n\nWe accept {student}.\n\nPlease, download the attached application form and come to our school."

                try:
                    msg = EmailMultiAlternatives(
                        subject=subject,
                        body=text_content,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        to=[app.email]
                    )
                    msg.attach_alternative(text_content, "text/html")

                    clean_student_name = re.sub(r'[^\w\-_.]', '_', student)
                    pdf_filename = f"Application_{clean_student_name}_{app.id}.pdf"
                    msg.attach(pdf_filename, pdf_file, "application/pdf")

                    msg.send(fail_silently=False)

                    messages.success(request, "Application approved and email with PDF has been sent.")

                except Exception as e:
                    messages.error(request, f"Failed to send confirmation email: {str(e)}")
                    return redirect('admin_dashboard_admissions')
            else:
                messages.success(request, f"Status for '{app.student_name}' updated to {new_status.title()}.")

    return redirect('admin_dashboard_admissions')

login_required(login_url='login')(update_application_status_dashboard)
def delete_all_application_dashboard(request):
    if request.method == 'POST':
        AdmissionApplication.objects.all().delete()
    return redirect('admin_dashboard_admissions')

def generate_random_password():
    # စာလုံးအသေး ၄ လုံးကို Random ရွေးချယ်ခြင်း
    random_letters = ''.join(secrets.choice(string.ascii_lowercase) for _ in range(4))
    # ဂဏန်း ၄ လုံးကို Random ရွေးချယ်ခြင်း
    random_digits = ''.join(secrets.choice(string.digits) for _ in range(4))
    # ထိပ်ဆုံးစာလုံးကို စာလုံးကြီးပြောင်းပြီး Format ပြန်ထုတ်ပေးခြင်း (e.g., Kqxw@8492)
    return f"{random_letters.capitalize()}@{random_digits}"

# Action View: Add Teacher directly from Dashboard
@login_required(login_url='login')
def add_teacher_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        bio = request.POST.get('bio', '').strip()
        teaching_level = request.POST.get('teaching_level', 'primary')  # 🌟 Teaching Level ဖတ်ယူခြင်း
        image = request.FILES.get('image') or request.FILES.get('profile_picture')

        # Username ဖန်တီးခြင်း
        base_username = name.lower().replace(" ", "") if name else email.split('@')[0]
        username = base_username
        User = get_user_model()
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        # 🎲 Random Password ထုတ်ယူခြင်း
        generated_password = generate_random_password()

        # အကောင့်ဆောက်ခြင်းနှင့် teaching_level ထည့်သွင်းခြင်း
        user_obj = User.objects.create_teacher(
            username=username,
            email=email,
            password=generated_password
        )
        user_obj.first_name = name
        user_obj.teaching_level = teaching_level  # 🌟 User Model ထဲ သိမ်းဆည်းခြင်း
        if image:
            user_obj.profile_picture = image
        user_obj.save()

        # Teacher Profile Record ဖန်တီးခြင်း
        Teacher.objects.create(
            user=user_obj,
            name=name,
            bio=bio,
            image=image
        )

        # 📢 Password Alert ပြသခြင်း
        messages.success(
            request,
            f'Teacher "{name}" added successfully! 🔑 Portal Account -> Username: {username} | Password: {generated_password}'
        )

    return redirect('admin_dashboard_manage_faculty')

# Action View: Add Admin directly from Dashboard
@login_required(login_url='login')
def add_admin_dashboard(request):
    if request.method == 'POST':
        # 1. HTML Form ထဲမှ Data များကို ရယူခြင်း
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        raw_password = request.POST.get('password', '').strip()

        phone = request.POST.get('phone', '').strip()
        date_of_birth = request.POST.get('date_of_birth') or None
        nrc_number = request.POST.get('nrc_number', '').strip()
        passport_number = request.POST.get('passport_number', '').strip()
        image = request.FILES.get('image') or request.FILES.get('profile_picture')


        # 2. Validation Checks
        if not first_name or not email:
            messages.error(request, "First Name နှင့် Email Address သည် မဖြစ်မနေ ဖြည့်သွင်းရပါမည်။")
            return redirect('admin_dashboard_manage_faculty')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, f"Email '{email}' ဖြင့် အကောင့်ဖွင့်ထားပြီး ဖြစ်ပါသည်။")
            return redirect('admin_dashboard_manage_faculty')

        # NRC ထပ်နေခြင်း ရှိ/မရှိ စစ်ဆေးခြင်း (NRC ဖြည့်ထားခဲ့လျှင်)
        if nrc_number and CustomUser.objects.filter(nrc_number=nrc_number).exists():
            messages.error(request, f"NRC နံပါတ် '{nrc_number}' ဖြင့် အကောင့်ရှိပြီး ဖြစ်ပါသည်။")
            return redirect('admin_dashboard_manage_faculty')

        # Passport ထပ်နေခြင်း ရှိ/မရှိ စစ်ဆေးခြင်း (Passport ဖြည့်ထားခဲ့လျှင်)
        if passport_number and CustomUser.objects.filter(passport_number=passport_number).exists():
            messages.error(request, f"Passport/ID နံပါတ် '{passport_number}' ဖြင့် အကောင့်ရှိပြီး ဖြစ်ပါသည်။")
            return redirect('admin_dashboard_manage_faculty')



        # 3. Username ဖန်တီးခြင်း
        base_username = first_name.lower().replace(" ", "")
        username = base_username
        counter = 1
        while CustomUser.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        # 4. Password သတ်မှတ်ခြင်း (မဖြည့်ပါက HTML Placeholder အတိုင်း Default ပေးခြင်း)
        final_password = raw_password if raw_password else "Admin@2026"

        try:
            with transaction.atomic():
                # 5. CustomUser Model ကို အသုံးပြု၍ Super Admin Create လုပ်ခြင်း
                admin_user = CustomUser.objects.create_superuser(
                    email=email,
                    password=final_password,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    role=CustomUser.Role.SUPER_ADMIN,
                    phone=phone if phone else None,
                    date_of_birth=date_of_birth,
                    nrc_number=nrc_number if nrc_number else None,
                    passport_number=passport_number if passport_number else None,
                    profile_picture = image if image else None


                )
            # 6. အောင်မြင်ကြောင်း Message ထုတ်ပြခြင်း
            full_name = admin_user.get_full_name() or first_name
            messages.success(
                request,
                f'Admin "{full_name}" ကို အောင်မြင်စွာ စာရင်းသွင်းလိုက်ပါပြီ! 🔑 Portal Credentials -> Email: {email} | Password: {final_password}'
            )

        except Exception as e:
            messages.error(request, f"Admin ထည့်သွင်းရာတွင် အမှားအယွင်း ရှိနေပါသည်: {str(e)}")

    return redirect('admin_dashboard_manage_faculty')

def generate_random_password(length=10):
    """Generates a secure random temp password if not provided."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))

def edit_teacher_dashboard(request, teacher_id):
    """📝 Edit Teacher Profile Details (Modifies CustomUser directly)"""
    if request.method == "POST":
        teacher = get_object_or_404(
            User, id=teacher_id, role=User.Role.TEACHER
        )

        # --- 1. Extract Form Data ---
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()

        raw_name = request.POST.get("name", "").strip()
        if not first_name and raw_name:
            name_parts = raw_name.split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

        email = request.POST.get("email", "").strip()
        teaching_level = request.POST.get("teaching_level", "primary") # 🌟 Teaching Level ဖတ်ယူခြင်း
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

        profile_picture = request.FILES.get("profile_picture")
        contract_document = request.FILES.get("contract_document")
        custom_password = request.POST.get("password", "").strip()

        try:
            with transaction.atomic():
                # --- 2. Email Uniqueness Check ---
                if (
                    email
                    and User.objects.filter(email=email)
                    .exclude(id=teacher.id)
                    .exists()
                ):
                    messages.error(
                        request,
                        f'Email address "{email}" is already in use by another user.',
                    )
                    return redirect("admin_dashboard")

                # --- 3. Update CustomUser Fields ---
                if email:
                    teacher.email = email
                teacher.first_name = first_name
                teacher.last_name = last_name
                teacher.teaching_level = teaching_level # 🌟 Teaching Level အသစ် Update လုပ်ခြင်း

                if custom_password:
                    teacher.set_password(custom_password)

                teacher.bio = bio
                teacher.phone = phone
                teacher.nrc_number = nrc_number
                teacher.passport_number = passport_number
                teacher.date_of_birth = date_of_birth
                teacher.permanent_address = permanent_address
                teacher.emergency_contact_name = emergency_contact_name
                teacher.emergency_contact_phone = emergency_contact_phone
                teacher.date_joined_organization = date_joined_organization
                teacher.is_email_verified = is_email_verified

                if profile_picture:
                    teacher.profile_picture = profile_picture
                if contract_document:
                    teacher.contract_document = contract_document

                teacher.save()

            display_name = teacher.get_full_name() or teacher.email
            messages.success(
                request,
                f'Faculty profile for "{display_name}" updated successfully!',
            )

        except Exception as e:
            messages.error(
                request, f"Failed to update teacher profile: {str(e)}"
            )

    return redirect("admin_dashboard_manage_faculty")

def edit_admin_dashboard(request, admin_id):
    """📝 Edit Teacher Profile Details (Modifies CustomUser directly)"""
    if request.method == "POST":
        # Fetch the teacher directly from the User model filtered by teacher role
        admin = get_object_or_404(
            User, id=admin_id, role=User.Role.SUPER_ADMIN
        )

        # --- 1. Extract Form Data ---
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()

        # Fallback if form sends a full name
        raw_name = request.POST.get("name", "").strip()
        if not first_name and raw_name:
            name_parts = raw_name.split(" ", 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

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

        profile_picture = request.FILES.get("profile_picture")
        contract_document = request.FILES.get("contract_document")
        custom_password = request.POST.get("password", "").strip()

        try:
            with transaction.atomic():
                # --- 2. Email Uniqueness Check ---
                if (
                    email
                    and User.objects.filter(email=email)
                    .exclude(id=admin.id)
                    .exists()
                ):
                    messages.error(
                        request,
                        f'Email address "{email}" is already in use by another user.',
                    )
                    return redirect("admin_dashboard")

                # --- 3. Update CustomUser Fields ---
                if email:
                    admin.email = email
                admin.first_name = first_name
                admin.last_name = last_name

                if custom_password:
                    admin.set_password(custom_password)

                admin.bio = bio
                admin.phone = phone
                admin.nrc_number = nrc_number
                admin.passport_number = passport_number
                admin.date_of_birth = date_of_birth
                admin.permanent_address = permanent_address
                admin.emergency_contact_name = emergency_contact_name
                admin.emergency_contact_phone = emergency_contact_phone
                admin.date_joined_organization = date_joined_organization
                admin.is_email_verified = is_email_verified

                if profile_picture:
                    admin.profile_picture = profile_picture
                if contract_document:
                    admin.contract_document = contract_document

                admin.save()

            display_name = admin.get_full_name() or admin.email
            messages.success(
                request,
                f'Faculty profile for "{display_name}" updated successfully!',
            )

        except Exception as e:
            messages.error(
                request, f"Failed to update teacher profile: {str(e)}"
            )

    return redirect("admin_dashboard_manage_faculty")


# 🔄 Toggle Teacher Duty Status (Active <-> Inactive)
def toggle_teacher_status(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id, role=User.Role.TEACHER)
    teacher.is_active = not teacher.is_active
    teacher.save()

    display_name = teacher.get_full_name() or teacher.email
    status_str = (
        "Returned to Active Duty"
        if teacher.is_active
        else "Set to Inactive (Suspended)"
    )
    messages.warning(
        request, f'Status of "{display_name}" changed to {status_str}.'
    )
    return redirect("admin_dashboard_manage_faculty")


# 🔑 Reset Teacher Password to Default / Random
def reset_teacher_password(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id, role=User.Role.TEACHER)

    new_random_password = generate_random_password()
    teacher.set_password(new_random_password)
    teacher.save()

    display_name = teacher.get_full_name() or teacher.email
    messages.success(
        request,
        f'🔑 Password for "{display_name}" has been successfully reset to: "{new_random_password}"',
    )

    return redirect("admin_dashboard_manage_faculty")

# 🔄 Toggle Teacher Duty Status (Active <-> Inactive)
def toggle_admin_status(request, admin_id):
    teacher = get_object_or_404(User, id=admin_id, role=User.Role.SUPER_ADMIN)
    teacher.is_active = not teacher.is_active
    teacher.save()

    display_name = teacher.get_full_name() or teacher.email
    status_str = (
        "Returned to Active Duty"
        if teacher.is_active
        else "Set to Inactive (Suspended)"
    )
    messages.warning(
        request, f'Status of "{display_name}" changed to {status_str}.'
    )
    return redirect("admin_dashboard_manage_faculty")


# 🔑 Reset Teacher Password to Default / Random
def reset_admin_password(request, admin_id):
    teacher = get_object_or_404(User, id=admin_id, role=User.Role.SUPER_ADMIN)

    new_random_password = generate_random_password()
    teacher.set_password(new_random_password)
    teacher.save()

    display_name = teacher.get_full_name() or teacher.email
    messages.success(
        request,
        f'🔑 Password for "{display_name}" has been successfully reset to: "{new_random_password}"',
    )

    return redirect("admin_dashboard_manage_faculty")


def add_classroom_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        room_number = request.POST.get('room_number')
        Classroom.objects.create(name=name, room_number=room_number)
        messages.success(request, f'Classroom "{name}" has been created successfully!')
    return redirect('admin_dashboard_course_allocation')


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
    return redirect('admin_dashboard_course_allocation')


# Action View: Create Class Assignment directly from Dashboard
def create_assignment_dashboard(request):
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher')
        classroom_id = request.POST.get('classroom')
        subject_id = request.POST.get('subject')
        academic_year = request.POST.get('academic_year')

        # ဒီနေရာမှာ Teacher ဆိုတာ CustomUser (သို့) CustomUser နဲ့ချိတ်ထားတဲ့ Model လို့ ယူဆပါတယ်
        teacher = get_object_or_404(Teacher, id=teacher_id)
        classroom = get_object_or_404(Classroom, id=classroom_id)
        subject = get_object_or_404(Subject, id=subject_id)

        # =========================================================
        # 🌟 စည်းမျဉ်းသစ် - CustomUser ၏ Teaching Level ကို စစ်ဆေးခြင်း 🌟
        # =========================================================

        # ၁။ Model ပါ စာသားအတိုင်း အလေးချိန် (Weight) သတ်မှတ်ခြင်း
        level_weights = {
            'primary': 1,
            'middle': 2,
            'high': 3
        }

        # ၂။ ဆရာ/မ ၏ teaching_level ကို ဖမ်းယူခြင်း
        # (အကယ်၍ Teacher သည် CustomUser နှင့် OneToOne ချိတ်ထားပါက teacher.user.teaching_level ဟု ပြင်ပါ)
        t_level = teacher.teaching_level

        # 🌟 သတိပြုရန်: အောက်ပါ c_level ကို သင့် Classroom model ပါ field အတိုင်း ပြင်ပါ 🌟
        c_level = classroom.level

        t_weight = level_weights.get(t_level, 0)
        c_weight = level_weights.get(c_level, 0)

        # ၃။ သင်ကြားခွင့် ရှိ/မရှိ စစ်ဆေးခြင်း
        if t_weight < c_weight:
            messages.error(
                request,
                f"Assignment Failed: {teacher.get_full_name()} ({teacher.get_teaching_level_display()}) သည် ဤအတန်းကို သင်ကြားခွင့် မရှိပါ။"
            )
            return redirect('admin_dashboard_manage_faculty')

        # =========================================================

        try:
            ClassAssignment.objects.create(
                teacher=teacher, classroom=classroom, subject=subject, academic_year=academic_year
            )
            messages.success(request, f'Assigned successfully!')
        except Exception:
            messages.error(request, 'This specific assignment already exists for this academic year.')

    return redirect('admin_dashboard_manage_faculty')

def add_event_dashboard(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        SchoolEvent.objects.create(title=title, description=description,  image=image)
        messages.success(request, f'New Event "{title}" published successfully!')
    return redirect('admin_dashboard_school_events')

def edit_event_dashboard(request, event_id):
    event = get_object_or_404(SchoolEvent, pk=event_id)
    if request.method == 'POST':
        form = SchoolEventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event details updated successfully!')
        else:
            messages.error(request, 'Failed to update event. Please check the inputs.')
    return redirect('admin_dashboard_school_events')

# --- NEWS IMAGE GALLERY ACTIONS ---
def add_news_images(request, pk):
    event = get_object_or_404(SchoolEvent, pk=pk)
    if request.method == 'POST':
        form = NewsImageForm(request.POST, request.FILES)
        if form.is_valid():
            news_image = form.save(commit=False)
            news_image.news = event
            news_image.save()
            messages.success(request, 'Photo added to event gallery!')
        else:
            messages.error(request, 'Failed to upload photo.')
    return redirect('admin_dashboard_school_events')

def edit_news_image_dashboard(request, pk):
    photo = get_object_or_404(NewsImage, pk=pk)
    if request.method == 'POST':
        # Fallback to keep existing image if no new file uploaded
        if 'news_image' in request.FILES:
            photo.news_image = request.FILES['news_image']
        photo.caption = request.POST.get('caption', photo.caption)
        photo.save()
        messages.success(request, 'Gallery photo updated successfully!')
    return redirect('admin_dashboard_school_events')

def delete_news_image_dashboard(request, pk):
    photo = get_object_or_404(NewsImage, pk=pk)
    photo.delete()
    messages.success(request, 'Gallery photo deleted!')
    return redirect('admin_dashboard_school_events')


def delete_application_dashboard(request, app_id):
    application =get_object_or_404(AdmissionApplication, id=app_id)
    student_name = application.student_name
    student_nrc = application.student_nrc
    father_name = application.father_name
    application.delete()
    messages.success(request, f'Application for"{student_name}"NRC: "{student_nrc}" Father: "{father_name}" deleted successfully!')

    return redirect('admin_dashboard_admissions')

# 🗑️ Delete Event Permanently
def delete_event_dashboard(request, event_id):
    event = get_object_or_404(SchoolEvent, id=event_id)
    title = event.title

    # Storage ထဲက Banner ပုံပါ တစ်ပါတည်း ဖျက်ချခြင်း
    if event.image:
        event.image.delete(save=False)

    event.delete()
    messages.error(request, f'Event "{title}" has been permanently deleted.')
    return redirect('admin_dashboard_school_events')



def reject_event_dashboard(request, event_id):
    event = get_object_or_404(SchoolEvent, id=event_id)
    title = event.title
    event.status = 'Rejected'
    event.save()
    messages.error(request, f'Event "{title}" has been rejected.')
    return redirect('admin_dashboard_school_events')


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

    return redirect('admin_dashboard_edit_about')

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
                 User.objects.create_teacher(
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

            messages.success(
                request,
                f'Teacher "{first_name} {last_name}" added successfully! 🔑 Credentials -> Email: {email} | Password: {password}'
            )

        except Exception as e:
            messages.error(request, f'Failed to create teacher account: {str(e)}')

    return redirect('admin_dashboard_manage_faculty')


# 2. Event ကို အတည်ပြုပေးရန် (Approve)
def approve_event(request, event_id):
    event = get_object_or_404(SchoolEvent, id=event_id)
    event.status = 'approved'
    event.save()
    messages.success(request, f'"{event.title}" ကို အတည်ပြုပေးလိုက်ပါပြီ။')
    return redirect('admin_dashboard_school_events')


# --- Action View: Update School Settings ---
@login_required(login_url='login')
def update_school_settings_dashboard(request):
    if request.method == 'POST':
        # Safely fetch or initialize the singleton school instance
        school = PrivateHighSchool.load()

        # Basic Info
        school.name_en = request.POST.get('name_en', '').strip()
        school.name_mm = request.POST.get('name_mm', '').strip()
        school.slug = request.POST.get('slug', '').strip() or 'school'

        # MOE Regulatory Compliance
        school.moe_registration_number = request.POST.get('moe_registration_number', '').strip()

        license_issued = request.POST.get('license_issued_date')
        if license_issued:
            school.license_issued_date = license_issued

        license_expiry = request.POST.get('license_expiry_date')
        if license_expiry:
            school.license_expiry_date = license_expiry

        school.is_active_registration = request.POST.get('is_active_registration') == 'on'

        # Educational Specifics
        school.curriculum_type = request.POST.get('curriculum_type', 'NATIONAL')
        school.offers_grade_10 = request.POST.get('offers_grade_10') == 'on'
        school.offers_grade_11 = request.POST.get('offers_grade_11') == 'on'
        school.offers_grade_12 = request.POST.get('offers_grade_12') == 'on'
        school.has_boarding_hostel = request.POST.get('has_boarding_hostel') == 'on'

        # Location Data
        school.region_state = request.POST.get('region_state', '')
        school.township = request.POST.get('township', '').strip()
        school.address_details = request.POST.get('address_details', '').strip()
        school.location_url = request.POST.get('location_url', '').strip() or None

        # Contact Details
        school.primary_phone = request.POST.get('primary_phone', '').strip()
        school.email = request.POST.get('email', '').strip()
        school.website = request.POST.get('website', '').strip()
        school.school_hours = request.POST.get('school_hours', '').strip()

        # Social Media Links
        school.facebook_url = request.POST.get('facebook_url', '').strip() or None
        school.youtube_url = request.POST.get('youtube_url', '').strip() or None
        school.instagram_url = request.POST.get('instagram_url', '').strip() or None
        school.telegram_url = request.POST.get('telegram_url', '').strip() or None

        # File Uploads (Logo & Favicon)
        if request.FILES.get('logo'):
            school.logo = request.FILES.get('logo')
        if request.FILES.get('favicon'):
            school.favicon = request.FILES.get('favicon')

        try:
            school.save()
            messages.success(request, f'School profile settings for "{school.name_en}" updated successfully!')
        except Exception as e:
            messages.error(request, f'Failed to update school settings: {str(e)}')

    return redirect('admin_dashboard')



# --- Hero Section Management ---
@login_required(login_url='login')
def update_hero_section_dashboard(request):
    if request.method == 'POST':
        hero, _ = HeroSection.objects.get_or_create(pk=1)
        hero.title = request.POST.get('title', hero.title).strip()
        hero.subtitle = request.POST.get('subtitle', hero.subtitle).strip()
        hero.academic_year = request.POST.get('academic_year', hero.academic_year).strip()
        hero.admission_period = request.POST.get('admission_period', hero.admission_period).strip()
        hero.is_open = request.POST.get('is_open') == 'on'

        if request.FILES.get('background_image'):
            hero.background_image = request.FILES.get('background_image')

        hero.save()
        messages.success(request, "Hero section updated successfully!")
    return redirect('admin_dashboard_edit_about')


# --- Requirements Management ---
@login_required(login_url='login')
def add_requirement_dashboard(request):
    if request.method == 'POST':
        text = request.POST.get('requirement_text', '').strip()
        order = request.POST.get('order', 0)
        if text:
            AdmissionRequirement.objects.create(requirement_text=text, order=order)
            messages.success(request, "Requirement added successfully!")
    return redirect('admin_dashboard_edit_about')

@login_required(login_url='login')
def delete_requirement_dashboard(request, req_id):
    req = get_object_or_404(AdmissionRequirement, pk=req_id)
    req.delete()
    messages.success(request, "Requirement deleted!")
    return redirect('admin_dashboard_edit_about')


# --- Important Notices Management ---
@login_required(login_url='login')
def add_important_notice_dashboard(request):
    if request.method == 'POST':
        text = request.POST.get('notice_text', '').strip()
        order = request.POST.get('order', 0)
        if text:
            ImportantNotice.objects.create(notice_text=text, order=order)
            messages.success(request, "Notice requirement added!")
    return redirect('admin_dashboard_edit_about')

@login_required(login_url='login')
def delete_important_notice_dashboard(request, notice_id):
    notice = get_object_or_404(ImportantNotice, pk=notice_id)
    notice.delete()
    messages.success(request, "Notice requirement deleted!")
    return redirect('admin_dashboard_edit_about')


# --- Broadcast Notices Management ---
@login_required(login_url='login')
def add_broadcast_notice_dashboard(request):
    if request.method == 'POST':
        msg = request.POST.get('message', '').strip()
        if msg:
            Notice.objects.create(message=msg, is_active=True)
            messages.success(request, "Broadcast notice created!")
    return redirect('admin_dashboard_edit_about')

@login_required(login_url='login')
def toggle_broadcast_notice_dashboard(request, notice_id):
    notice = get_object_or_404(Notice, pk=notice_id)
    notice.is_active = not notice.is_active
    notice.save()
    messages.success(request, f"Broadcast notice updated to {'active' if notice.is_active else 'inactive'}.")
    return redirect('admin_dashboard_edit_about')

@login_required(login_url='login')
def delete_broadcast_notice_dashboard(request, notice_id):
    notice = get_object_or_404(Notice, pk=notice_id)
    notice.delete()
    messages.success(request, "Broadcast notice deleted!")
    return redirect('admin_dashboard_edit_about')


# --- FAQ Management ---
@login_required(login_url='login')
def add_faq_dashboard(request):
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()
        answer = request.POST.get('answer', '').strip()
        icon = request.POST.get('icon_class', 'fa-circle-question')
        order = request.POST.get('order', 0)
        if question and answer:
            FAQ.objects.create(question=question, answer=answer, icon_class=icon, order=order)
            messages.success(request, "FAQ added successfully!")
    return redirect('admin_dashboard_edit_about')

@login_required(login_url='login')
def delete_faq_dashboard(request, faq_id):
    faq = get_object_or_404(FAQ, pk=faq_id)
    faq.delete()
    messages.success(request, "FAQ item deleted!")
    return redirect('admin_dashboard_edit_about')




@login_required(login_url='login')
def admin_dashboard_gallery(request, section='gallery'):
    albums = Album.objects.prefetch_related('images').order_by('-created_at')
    school_info = PrivateHighSchool.objects.first()

    context = {
        'albums': albums,
        'category_choices': Album.CATEGORY_CHOICES,
        'active_section': section,
        'school_info': school_info,
    }
    return render(request, 'admin_dashboard/gallery.html', context)


# --- ALBUM MANAGEMENT ---

@login_required(login_url='login')
def add_album_dashboard(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        category = request.POST.get('category')
        description = request.POST.get('description', '')
        pass_rate = request.POST.get('pass_rate', '')
        distinction_count = request.POST.get('distinction_count', '')
        cover_image = request.FILES.get('cover_image')

        if title and cover_image:
            Album.objects.create(
                title=title,
                category=category,
                description=description,
                pass_rate=pass_rate,
                distinction_count=distinction_count,
                cover_image=cover_image
            )
            messages.success(request, "Album created successfully!")
        else:
            messages.error(request, "Title and Cover Image are required.")

    return redirect('admin_dashboard_gallery')


@login_required(login_url='login')
def edit_album_dashboard(request, album_id):
    album = get_object_or_404(Album, id=album_id)
    if request.method == 'POST':
        album.title = request.POST.get('title', album.title)
        album.category = request.POST.get('category', album.category)
        album.description = request.POST.get('description', '')
        album.pass_rate = request.POST.get('pass_rate', '')
        album.distinction_count = request.POST.get('distinction_count', '')

        new_cover = request.FILES.get('cover_image')
        if new_cover:
            album.cover_image = new_cover

        album.save()
        messages.success(request, f"Album '{album.title}' updated successfully!")

    return redirect('admin_dashboard_gallery')


@login_required(login_url='login')
def delete_album_dashboard(request, album_id):
    if request.method == 'POST':
        album = get_object_or_404(Album, id=album_id)
        album.delete()
        messages.success(request, "Album deleted successfully!")
    return redirect('admin_dashboard_gallery')


# --- GALLERY PHOTO MANAGEMENT ---

@login_required(login_url='login')
def add_gallery_images_dashboard(request, album_id):
    album = get_object_or_404(Album, id=album_id)
    if request.method == 'POST':
        images = request.FILES.getlist('images')
        caption = request.POST.get('caption', '')

        for img in images:
            GalleryImage.objects.create(
                album=album,
                image=img,
                caption=caption
            )
        messages.success(request, f"{len(images)} photo(s) uploaded to '{album.title}'.")

    return redirect('admin_dashboard_gallery')


@login_required(login_url='login')
def edit_gallery_image_dashboard(request, image_id):
    photo = get_object_or_404(GalleryImage, id=image_id)
    if request.method == 'POST':
        photo.caption = request.POST.get('caption', '')

        new_image = request.FILES.get('image')
        if new_image:
            photo.image = new_image

        photo.save()
        messages.success(request, "Photo updated successfully!")

    return redirect('admin_dashboard_gallery')


@login_required(login_url='login')
def delete_gallery_image_dashboard(request, image_id):
    if request.method == 'POST':
        image = get_object_or_404(GalleryImage, id=image_id)
        image.delete()
        messages.success(request, "Photo deleted successfully!")
    return redirect('admin_dashboard_gallery')


@login_required
def admin_contact_list(request):
    """Lists all contact messages for the dashboard."""
    messages_list = ContactMessage.objects.all().order_by('-submitted_at')
    school_info = PrivateHighSchool.objects.first()


    context = {
        'messages_list': messages_list,
        'school_info': school_info,
    }
    return render(request, 'admin_dashboard/contact_list.html', context)


@login_required
def admin_contact_detail(request, pk):
    """Displays the full details of a single contact message."""
    message = get_object_or_404(ContactMessage, pk=pk)
    school_info = PrivateHighSchool.objects.first()

    context = {
        'message': message,
        'school_info': school_info,
    }
    return render(request, 'admin_dashboard/contact_detail.html', context)


@login_required
def admin_contact_delete(request, pk):
    """Deletes a contact message. The post_delete signal handles file cleanup."""
    message = get_object_or_404(ContactMessage, pk=pk)
    school_info = PrivateHighSchool.objects.first()

    if request.method == 'POST':
        message.delete()
        return redirect('admin_contact_list')

    return render(request, 'admin_dashboard/contact_confirm_delete.html', {'message': message, 'school_info': school_info})

@login_required
def delete_all_contact_dashboard(request,):
    if request.method == 'POST':
        ContactMessage.objects.all().delete()

    return redirect('admin_contact_list')

@login_required
def delete_course_assignment(request, pk):
    course_assignment = get_object_or_404(ClassAssignment, id=pk)
    course_assignment.delete()

    return redirect('admin_dashboard_course_allocation')


@login_required
def delete_teacher(request, email):
    # Fetch user matching email AND role=TEACHER to avoid deleting admins by mistake
    teacher = get_object_or_404(CustomUser, email=email, role=CustomUser.Role.TEACHER)

    teacher_name = teacher.get_full_name() or teacher.email
    teacher.delete()

    messages.success(request, f"Teacher '{teacher_name}' was successfully deleted.")
    return redirect('admin_dashboard_manage_faculty')

@login_required
def delete_admin(request, email):
    # Fetch user matching email AND role=TEACHER to avoid deleting admins by mistake
    teacher = get_object_or_404(CustomUser, email=email, role=CustomUser.Role.SUPER_ADMIN)

    teacher_name = teacher.get_full_name() or teacher.email
    teacher.delete()

    messages.success(request, f"Teacher '{teacher_name}' was successfully deleted.")
    return redirect('admin_dashboard_manage_faculty')