from django.urls import path
from . import views
from django.urls import path,include


urlpatterns = [
    # Public Client Routes
    path('', views.home, name='home'),
    path('about/', views.about_view, name='about'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('news/', views.event_list, name='event_list'),
    path('news/<int:pk>/', views.news_details, name='news_detail'),
    path('contact_us/', views.contact_view, name='contact_us'),
    path('contact_us/verify-otp/', views.verify_otp_view, name='contact_verify_otp'),
    path('contact_us/resend-otp/', views.resend_otp_view, name='resend_otp'),
]