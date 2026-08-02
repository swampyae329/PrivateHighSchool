from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import AboutPage, Teacher, ClassAssignment, SchoolEvent, PrivateHighSchool


# =========================================================================
# 1. Public Front-end Views
# =========================================================================

def home(request):
    school_info = PrivateHighSchool.objects.first()

    upcoming_events = SchoolEvent.objects.filter(is_active=True).order_by('event_date')[:3]
    return render(request, 'core/home.html', {'events': upcoming_events, 'school_info': school_info})


def about_view(request):
    school_info = PrivateHighSchool.objects.first()
    about_data = AboutPage.objects.first()
    context = {'about': about_data, 'school_info': school_info}
    return render(request, 'core/about.html', context)


def teacher_list(request):
    school_info = PrivateHighSchool.objects.first()
    teachers = Teacher.objects.filter(is_active=True)
    assignments = ClassAssignment.objects.all()
    context = {'teachers': teachers, 'assignments': assignments, 'school_info': school_info}
    return render(request, 'core/teachers.html', context)



