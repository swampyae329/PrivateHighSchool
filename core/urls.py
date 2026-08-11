from django.urls import path
from . import views

urlpatterns = [
    # Public Client Routes
    path('', views.home, name='home'),
    path('about/', views.about_view, name='about'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('events/', views.event_list, name='event_list'),

]