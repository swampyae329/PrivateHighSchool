from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from core.models import AboutPage, StudentApplication, Teacher, Classroom, Subject, ClassAssignment,SchoolEvent, PrivateHighSchool


# Create your views here.


# =========================================================================
# 2. Custom Admin Dashboard & Management Views
# =========================================================================

# Main Dashboard View (Lists everything for management)
def admin_dashboard(request):

    # Fetch Data QuerySets for Management Tables & Dropdowns
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.all()
    subjects = Subject.objects.all()
    classrooms = Classroom.objects.all()
    assignments = ClassAssignment.objects.select_related('teacher', 'classroom', 'subject').all()
    recent_applications = StudentApplication.objects.order_by('-applied_at')[:10]
    all_events = SchoolEvent.objects.order_by('-event_date')
    about_data = AboutPage.objects.first()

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


# Action View: Add Teacher directly from Dashboard
def add_teacher_dashboard(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        bio = request.POST.get('bio')
        image = request.FILES.get('image')  # Handle file upload

        Teacher.objects.create(name=name, bio=bio, image=image)
        messages.success(request, f'Teacher "{name}" added successfully!')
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

# Add this new function at the very bottom of core/views.py
def event_list(request):
    school_info = SchoolEvent.objects.first()
    active_events = SchoolEvent.objects.filter(is_active=True).order_by('-event_date')
    return render(request, 'core/event.html', {'school_info': school_info,'events': active_events })

def update_about_dashboard(request):
    if request.method == 'POST':
        # Get the existing record or create a new one if empty
        about_page = AboutPage.objects.first()
        if not about_page:
            about_page = AboutPage()

        # Fetch text values from the form
        about_page.title = request.POST.get('title')
        about_page.story = request.POST.get('story')
        about_page.vision = request.POST.get('vision')
        about_page.mission = request.POST.get('mission')
        about_page.principal_name = request.POST.get('principal_name')
        about_page.principal_message = request.POST.get('principal_message')

        # Handle Principal Image upload if provided
        if request.FILES.get('principal_image'):
            about_page.principal_image = request.FILES.get('principal_image')

        about_page.save()
        messages.success(request, 'About Page content updated successfully!')

    return redirect('admin_dashboard')