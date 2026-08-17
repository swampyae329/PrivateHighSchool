from django.urls import path
from . import views

urlpatterns = [
    # Custom Dashboard Management Routes
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('admissions/', views.admin_dashboard_admissions, name='admin_dashboard_admissions'),
    path('manage_faculty/', views.admin_dashboard_manage_faculty, name='admin_dashboard_manage_faculty'),
    path('course_allocation/', views.admin_dashboard_course_allocation, name='admin_dashboard_course_allocation'),
    path('school_events/', views.admin_dashboard_school_events, name='admin_dashboard_school_events'),
    path('edit_about/', views.admin_dashboard_edit_about, name='admin_dashboard_edit_about'),
    path('add-teacher/', views.add_teacher_dashboard, name='add_teacher_dashboard'),
    path('add_admin/', views.add_admin_dashboard, name='add_admin_dashboard'),
    path('assign-class/', views.create_assignment_dashboard, name='create_assignment_dashboard'),
    path('add-event/', views.add_event_dashboard, name='add_event_dashboard'),
    path('update-about/', views.update_about_dashboard, name='update_about_dashboard'),
    path('events/edit/<int:event_id>/', views.edit_event_dashboard, name='edit_event_dashboard'),
    path('events/delete/<int:event_id>/', views.delete_event_dashboard, name='delete_event_dashboard'),
    path('classroom/add/', views.add_classroom_dashboard, name='add_classroom_dashboard'),
    path('subject/add/', views.add_subject_dashboard, name='add_subject_dashboard'),
    path('teachers/edit/<int:teacher_id>/', views.edit_teacher_dashboard, name='edit_teacher_dashboard'),
    path('admin/edit/<int:admin_id>/', views.edit_admin_dashboard, name='edit_admin_dashboard'),
    path('teachers/toggle-status/<int:teacher_id>/', views.toggle_teacher_status, name='toggle_teacher_status'),
    path('teachers/reset-password/<int:teacher_id>/', views.reset_teacher_password, name='reset_teacher_password'),
    path('events/approve/<int:event_id>/', views.approve_event, name='approve_event'),
    path('events/reject/<int:event_id>/', views.reject_event_dashboard, name='reject_event_dashboard'),
    path('school-settings/update/', views.update_school_settings_dashboard, name='update_school_settings_dashboard'),
# Hero Section
    path('admissions/hero/update/', views.update_hero_section_dashboard, name='update_hero_section_dashboard'),

    # Requirements
    path('admissions/requirement/add/', views.add_requirement_dashboard, name='add_requirement_dashboard'),
    path('admissions/requirement/delete/<int:req_id>/', views.delete_requirement_dashboard, name='delete_requirement_dashboard'),

    # Important Notices
    path('admissions/important-notice/add/', views.add_important_notice_dashboard, name='add_important_notice_dashboard'),
    path('admissions/important-notice/delete/<int:notice_id>/', views.delete_important_notice_dashboard, name='delete_important_notice_dashboard'),

    # Broadcast Notices
    path('admissions/broadcast-notice/add/', views.add_broadcast_notice_dashboard, name='add_broadcast_notice_dashboard'),
    path('admissions/broadcast-notice/toggle/<int:notice_id>/', views.toggle_broadcast_notice_dashboard, name='toggle_broadcast_notice_dashboard'),
    path('admissions/broadcast-notice/delete/<int:notice_id>/', views.delete_broadcast_notice_dashboard, name='delete_broadcast_notice_dashboard'),

    # FAQs
    path('admissions/faq/add/', views.add_faq_dashboard, name='add_faq_dashboard'),
    path('admissions/faq/delete/<int:faq_id>/', views.delete_faq_dashboard, name='delete_faq_dashboard'),

    # Application Status
    path('admissions/application/status/<int:app_id>/', views.update_application_status_dashboard, name='update_application_status_dashboard'),
    path('dashboard/<str:section>/', views.admin_dashboard, name='admin_dashboard_section'),

    path('gallery/', views.admin_dashboard_gallery, name='admin_dashboard_gallery'),
    path('gallery/album/add/', views.add_album_dashboard, name='add_album_dashboard'),
    path('gallery/album/edit/<int:album_id>/', views.edit_album_dashboard, name='edit_album_dashboard'),
    path('gallery/album/delete/<int:album_id>/', views.delete_album_dashboard, name='delete_album_dashboard'),
    path('gallery/album/<int:album_id>/upload/', views.add_gallery_images_dashboard, name='add_gallery_images_dashboard'),
    path('gallery/image/edit/<int:image_id>/', views.edit_gallery_image_dashboard, name='edit_gallery_image_dashboard'),
    path('gallery/image/delete/<int:image_id>/', views.delete_gallery_image_dashboard, name='delete_gallery_image_dashboard'),
]
