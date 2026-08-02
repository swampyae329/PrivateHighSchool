from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # မူလ Form ဖြည့်မည့် စာမျက်နှာ
    path("", views.index, name="admissions"),

    # ✨ Form Submit ပြီးပါက Summary & PDF Download စာမျက်နှာသို့ သွားမည့် Path
    path("application/<int:pk>/", views.application_detail, name="application_detail"),
    path('verify_email_otp/', views.verify_email_otp_view, name='verify_email_otp'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)