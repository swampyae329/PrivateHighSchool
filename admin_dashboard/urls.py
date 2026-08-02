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
]