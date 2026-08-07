from django.urls import path
from . import views

urlpatterns = [
    # Custom Dashboard Management Routes
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('add-teacher/', views.add_teacher_dashboard, name='add_teacher_dashboard'),
    path('assign-class/', views.create_assignment_dashboard, name='create_assignment_dashboard'),
    path('add-event/', views.add_event_dashboard, name='add_event_dashboard'),
    path('events/', views.event_list, name='event_list'),
    path('update-about/', views.update_about_dashboard, name='update_about_dashboard'),
    path('events/edit/<int:event_id>/', views.edit_event_dashboard, name='edit_event_dashboard'),
    path('events/delete/<int:event_id>/', views.delete_event_dashboard, name='delete_event_dashboard'),
    path('classroom/add/', views.add_classroom_dashboard, name='add_classroom_dashboard'),
    path('subject/add/', views.add_subject_dashboard, name='add_subject_dashboard'),
    path('teachers/edit/<int:teacher_id>/', views.edit_teacher_dashboard, name='edit_teacher_dashboard'),
    path('teachers/toggle-status/<int:teacher_id>/', views.toggle_teacher_status, name='toggle_teacher_status'),
    path('teachers/reset-password/<int:teacher_id>/', views.reset_teacher_password, name='reset_teacher_password'),
    path('events/', views.event_approvals, name='event_approvals'),
    path('events/approve/<int:event_id>/', views.approve_event, name='approve_event'),
    path('events/reject/<int:event_id>/', views.reject_event, name='reject_event'),
]
