from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import AboutPage, ClassAssignment, SchoolEvent, PrivateHighSchool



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





