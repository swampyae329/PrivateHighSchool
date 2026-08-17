from django.urls import path
from . import views

urlpatterns = [
    path('', views.teacher_dashboard, name='teacher_dashboard'),
    path('profile/', views.teacher_profile, name='teacher_profile'),
    path('classes/', views.teacher_classes, name='teacher_classes'),
    path('submit-event/', views.add_event_submission, name='add_event_submission'),
    path('submissions/', views.submission_history, name='submission_history'),
    path('change_password_by_old/', views.change_password_by_old, name='change_password_by_old'),
    path('verify-forgot-pwd-otp/', views.verify_password_otp, name='verify_password_otp'),
    path('set-new-password-otp/', views.set_new_password_via_otp, name='set_new_password_via_otp'),
    path('change-password/', views.change_password_request, name='change_password_request'),
    path('request-forgot-pwd-otp/', views.request_forgot_password_otp, name='request_forgot_password_otp'),
]