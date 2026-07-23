from django.urls import path
from . import views

urlpatterns = [
    # Public Client Routes
    path('', views.home, name='home'),
    path('about/', views.about_view, name='about'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('apply_admission/', views.apply_admission, name='apply_admission'),

    # Custom Dashboard Management Routes
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin_dashboard/update/<int:app_id>/<str:action>/', views.update_application_status,
         name='update_application_status'),
    path('admin_dashboard/add-teacher/', views.add_teacher_dashboard, name='add_teacher_dashboard'),
    path('admin_dashboard/assign-class/', views.create_assignment_dashboard, name='create_assignment_dashboard'),
    path('admin_dashboard/add-event/', views.add_event_dashboard, name='add_event_dashboard'),
    path('events/', views.event_list, name='event_list'),
    path('admin_dashboard/update-about/', views.update_about_dashboard, name='update_about_dashboard'),
]