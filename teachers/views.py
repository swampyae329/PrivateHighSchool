from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from core.models import ClassAssignment

@login_required
def teacher_dashboard(request):
    # Ensure only teachers access this dashboard
    if not hasattr(request.user, 'teacher_profile') and request.user.role != 'TEACHER':
        raise PermissionDenied("Access restricted to teaching staff.")

    assignments = ClassAssignment.objects.filter(
        teacher__user=request.user
    ).select_related('classroom', 'subject')

    context = {
        'teacher': request.user,
        'assignments': assignments,
    }
    return render(request, 'teachers/dashboard.html', context)