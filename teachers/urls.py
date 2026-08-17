from django.urls import path
from . import views

urlpatterns = [
    path('', views.teacher_dashboard, name='teacher_dashboard'),
    path('profile/', views.teacher_profile, name='teacher_profile'),
    path('classes/', views.teacher_classes, name='teacher_classes'),
    path('submit-event/', views.add_event_submission, name='add_event_submission'),
    path('submissions/', views.submission_history, name='submission_history'),
    path('change_password_by_old/', views.change_password_by_old, name='change_password_by_old'),
]