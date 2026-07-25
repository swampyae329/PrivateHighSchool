from django.shortcuts import render, redirect
from django.contrib import messages
from .models import (
    HeroSection,
    MissionVision,
    AdmissionRequirement,
    ImportantNotice,
    Notice,
    FAQ
)
from .forms import StudentApplicationForm


def index(request):
    # Admin Dashboard မှ လက်ရှိ Web Page အတွက် လိုအပ်သော Data များ ခေါ်ယူခြင်း
    hero = HeroSection.objects.first()
    mission_vision = MissionVision.objects.first()
    requirements = AdmissionRequirement.objects.all()
    important_notices = ImportantNotice.objects.all()
    notices = Notice.objects.filter(is_active=True)
    faqs = FAQ.objects.all()

    # Form Submission Processing (ကျောင်းသား လျှောက်လွှာတင်သည့် အပိုင်း)
    if request.method == 'POST':
        form = StudentApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Your registration has been submitted successfully! We will contact you via email after approval.'
            )
            return redirect('/admissions/')
    else:
        form = StudentApplicationForm()

    # Dynamic Data များနှင့် Form ကို Template သို့ ပို့ပေးခြင်း
    context = {
        "hero": hero,
        "mission_vision": mission_vision,
        "requirements": requirements,
        "important_notices": important_notices,
        "notices": notices,
        "faqs": faqs,
        "form": form,
    }

    return render(request, "admissions/index.html", context)