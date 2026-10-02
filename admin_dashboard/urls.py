from django.urls import path
from . import views

urlpatterns = [
    # Custom Dashboard Management Routes
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('admissions/', views.admin_dashboard_admissions, name='admin_dashboard_admissions'),
    path('manage_faculty/', views.admin_dashboard_manage_faculty, name='admin_dashboard_manage_faculty'),
    path('course_allocation/', views.admin_dashboard_course_allocation, name='admin_dashboard_course_allocation'),
    path('news/', views.admin_dashboard_school_events, name='admin_dashboard_school_events'),
    path('edit_about/', views.admin_dashboard_edit_about, name='admin_dashboard_edit_about'),
    path('add-teacher/', views.add_teacher_dashboard, name='add_teacher_dashboard'),
    path('add_admin/', views.add_admin_dashboard, name='add_admin_dashboard'),
    path('assign-class/', views.create_assignment_dashboard, name='create_assignment_dashboard'),
    path('delete-course-assignment/<int:pk>/', views.delete_course_assignment, name='delete_course_assignment'),
    path('update-about/', views.update_about_dashboard, name='update_about_dashboard'),

    path('classroom/add/', views.add_classroom_dashboard, name='add_classroom_dashboard'),
    path('subject/add/', views.add_subject_dashboard, name='add_subject_dashboard'),
    path('teachers/edit/<int:teacher_id>/', views.edit_teacher_dashboard, name='edit_teacher_dashboard'),
    path('admin/edit/<int:admin_id>/', views.edit_admin_dashboard, name='edit_admin_dashboard'),
    path('admin/delete/<str:email>/', views.delete_admin, name='delete_admin'),
    path('teachers/toggle-status/<int:teacher_id>/', views.toggle_teacher_status, name='toggle_teacher_status'),
    path('teacher/delete/<str:email>/', views.delete_teacher, name='delete_teacher'),
    path('teachers/reset-password/<int:teacher_id>/', views.reset_teacher_password, name='reset_teacher_password'),
    path('admin/reset-password/<int:adminn_id>', views.reset_admin_password, name='reset_admin_password'),
    path('admin/toggle-status/<int:admin_id>/', views.toggle_admin_status, name='toggle_admin_status'),

    path('add-news/', views.add_event_dashboard, name='add_event_dashboard'),
    path('news/approve/<int:event_id>/', views.approve_event, name='approve_event'),
    path('news/reject/<int:event_id>/', views.reject_event_dashboard, name='reject_event_dashboard'),
    path('news/edit/<int:event_id>/', views.edit_event_dashboard, name='edit_event_dashboard'),
    path('news/delete/<int:event_id>/', views.delete_event_dashboard, name='delete_event_dashboard'),

# Gallery Photo Actions
    path('news/<int:pk>/add-photo/', views.add_news_images, name='add_news_images'),
    path('news/photos/<int:pk>/edit/', views.edit_news_image_dashboard, name='edit_news_image_dashboard'),
    path('news/photos/<int:pk>/delete/', views.delete_news_image_dashboard, name='delete_news_image_dashboard'),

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
    path('delete/all_applications/', views.delete_all_application_dashboard, name='delete_all_application_dashboard'),
    # Application Status
    path('admissions/application/status/<int:app_id>/', views.update_application_status_dashboard, name='update_application_status_dashboard'),
    path('application/delete/<int:app_id>/', views.delete_application_dashboard, name='delete_application_dashboard'),
    path('dashboard/<str:section>/', views.admin_dashboard, name='admin_dashboard_section'),
    path('gallery/', views.admin_dashboard_gallery, name='admin_dashboard_gallery'),
    path('gallery/album/add/', views.add_album_dashboard, name='add_album_dashboard'),
    path('gallery/album/edit/<int:album_id>/', views.edit_album_dashboard, name='edit_album_dashboard'),
    path('gallery/album/delete/<int:album_id>/', views.delete_album_dashboard, name='delete_album_dashboard'),
    path('gallery/album/<int:album_id>/upload/', views.add_gallery_images_dashboard, name='add_gallery_images_dashboard'),
    path('gallery/image/edit/<int:image_id>/', views.edit_gallery_image_dashboard, name='edit_gallery_image_dashboard'),
    path('gallery/image/delete/<int:image_id>/', views.delete_gallery_image_dashboard, name='delete_gallery_image_dashboard'),


    path('contacts/', views.admin_contact_list, name='admin_contact_list'),
    path('contacts/<int:pk>/', views.admin_contact_detail, name='admin_contact_detail'),
    path('contacts/<int:pk>/delete/', views.admin_contact_delete, name='admin_contact_delete'),
    path('delete_all_contacts/', views.delete_all_contact_dashboard, name='delete_all_contact_dashboard'),
]
