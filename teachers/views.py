from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import ClassAssignment, SchoolEvent


# 1️⃣ TEACHER DASHBOARD HOME
@login_required
def teacher_dashboard(request):
    # Login ဝင်ထားသော User ၏ Teacher Profile ကို လှမ်းယူခြင်း
    teacher = getattr(request.user, 'teacher_profile', None)

    context = {
        'teacher': teacher,
        'assignments_count': ClassAssignment.objects.filter(teacher=teacher).count() if teacher else 0,
        'pending_events_count': SchoolEvent.objects.filter(author=teacher, status='pending').count() if teacher else 0,
        'approved_events_count': SchoolEvent.objects.filter(author=teacher,
                                                            status='approved').count() if teacher else 0,
    }
    return render(request, 'teacher_dashboard/dashboard.html', context)


# 2️⃣ MY PROFILE PAGE
@login_required
def teacher_profile(request):
    teacher = getattr(request.user, 'teacher_profile', None)

    if request.method == 'POST' and teacher:
        teacher.name = request.POST.get('name')
        teacher.bio = request.POST.get('bio')
        if request.FILES.get('image'):
            teacher.image = request.FILES.get('image')
        teacher.save()
        messages.success(request, 'Your profile details have been updated successfully!')
        return redirect('teacher_profile')

    return render(request, 'teacher_dashboard/profile.html', {'teacher': teacher})


# 3️⃣ CLASS ALLOCATIONS PAGE
@login_required
def teacher_classes(request):
    teacher = getattr(request.user, 'teacher_profile', None)
    assignments = ClassAssignment.objects.filter(teacher=teacher).select_related('classroom',
                                                                                 'subject') if teacher else []
    return render(request, 'teacher_dashboard/classes.html', {'assignments': assignments})


# 4️⃣ SUBMIT NEWS / EVENT FORM
@login_required
def add_event_submission(request):
    teacher = getattr(request.user, 'teacher_profile', None)

    if request.method == 'POST' and teacher:
        title = request.POST.get('title')
        description = request.POST.get('description')
        event_date = request.POST.get('event_date')
        image = request.FILES.get('image')

        SchoolEvent.objects.create(
            author=teacher,
            title=title,
            description=description,
            event_date=event_date,
            image=image,
            status='pending'  # Admin approval ရယူရန် Pending အခြေအနေဖြင့် စတင်မည်
        )
        messages.success(request, 'Event submitted successfully! Waiting for Admin approval.')
        return redirect('submission_history')

    return render(request, 'teacher_dashboard/add_event.html')


# 5️⃣ SUBMISSION HISTORY TRACKER
@login_required
def submission_history(request):
    teacher = getattr(request.user, 'teacher_profile', None)
    events = SchoolEvent.objects.filter(author=teacher).order_by('-created_at') if teacher else []
    return render(request, 'teacher_dashboard/submission_history.html', {'events': events})