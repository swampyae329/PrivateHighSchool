from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import ClassAssignment, SchoolEvent,Teacher
from django.db.models import Q

# 1️⃣ TEACHER DASHBOARD HOME
@login_required
def teacher_dashboard(request):
    user_obj = request.user

    # 1️⃣ Login ဝင်ထားသော User ၏ Teacher Profile ရှာထုတ်ခြင်း
    teacher = getattr(user_obj, 'teacher_profile', None)
    if not teacher:
        teacher = Teacher.objects.filter(user=user_obj).first()

    # 2️⃣ Class Assignments Count (Model ချိတ်ဆက်မှုအပေါ် မူတည်၍ Safe ဖြစ်အောင် စစ်ခြင်း)
    try:
        assignments_count = ClassAssignment.objects.filter(teacher=teacher).count()
    except ValueError:
        assignments_count = ClassAssignment.objects.filter(teacher=user_obj).count()

    # 3️⃣ Events Count (SchoolEvent ၏ author field သည် CustomUser ဖြစ်သောကြောင့် user_obj ဖြင့် စစ်ရပါမည်)
    try:
        pending_events_count = SchoolEvent.objects.filter(author=user_obj, status='pending').count()
        approved_events_count = SchoolEvent.objects.filter(author=user_obj, status='approved').count()
    except ValueError:
        pending_events_count = SchoolEvent.objects.filter(author=teacher, status='pending').count() if teacher else 0
        approved_events_count = SchoolEvent.objects.filter(author=teacher, status='approved').count() if teacher else 0

    context = {
        'teacher': teacher,
        'assignments_count': assignments_count,
        'pending_events_count': pending_events_count,
        'approved_events_count': approved_events_count,
    }
    return render(request, 'teacher_dashboard/dashboard.html', context)
# 2️⃣ MY PROFILE PAGE
@login_required
def teacher_profile(request):
    user_obj = request.user

    # 1️⃣ Login ဝင်ထားသော User ၏ Teacher Model ကို ရှာထုတ်ခြင်း
    teacher = getattr(user_obj, 'teacher_profile', None)
    if not teacher:
        teacher = Teacher.objects.filter(user=user_obj).first()
    if not teacher and user_obj.email:
        teacher = Teacher.objects.filter(email=user_obj.email).first()

    # လုံးဝ မရှိသေးပါက Auto ဖန်တီးပေးခြင်း
    if not teacher:
        teacher = Teacher.objects.create(
            user=user_obj,
            name=user_obj.get_full_name() or user_obj.username,
            email=user_obj.email
        )

    # User နဲ့ Teacher Link ချိတ်ဆက်ထားခြင်း
    if teacher.user != user_obj:
        teacher.user = user_obj
        teacher.save()

    # 2️⃣ Save Changes နှိပ်လိုက်ချိန် အလုပ်လုပ်မည့် Logic
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        bio = request.POST.get('bio', '').strip()
        image = request.FILES.get('image')  # 🌟 Upload တင်လိုက်သော ပုံကို ရယူခြင်း

        # 🅰️ Name Update ပြုလုပ်ခြင်း (Teacher ရော User ပါ ပြိုင်တူ Update ဖြစ်မည်)
        if name:
            teacher.name = name  # Teacher Model ထဲ သိမ်းမည်

            # User Model ၏ First/Last Name ထဲသို ခွဲထည့်ခြင်း
            name_parts = name.split(' ', 1)
            user_obj.first_name = name_parts[0]
            user_obj.last_name = name_parts[1] if len(name_parts) > 1 else ''
            user_obj.save()

        # 🅱️ Bio Update ပြုလုပ်ခြင်း
        if bio is not None:
            teacher.bio = bio

        # 🅲️ Image Update ပြုလုပ်ခြင်း (Teacher & User နှစ်ခုလုံး ထဲသိမ်းပေးမည်)
        if image:
            teacher.image = image  # Teacher Model ၏ image field
            if hasattr(user_obj, 'profile_picture'):
                user_obj.profile_picture = image  # CustomUser တွင် profile_picture ရှိပါက သိမ်းမည်
            user_obj.save()

        # Database တွင် အပြီးသတ် Save ခြင်း
        teacher.save()
        messages.success(request, 'Your profile details and photo have been updated successfully!')
        return redirect('teacher_profile')

    return render(request, 'teacher_dashboard/profile.html', {'teacher': teacher})

# 3️⃣ CLASS ALLOCATIONS PAGE

@login_required
def teacher_classes(request):
    user_obj = request.user
    teacher = getattr(user_obj, 'teacher_profile', None) or Teacher.objects.filter(user=user_obj).first()

    # 🌟 ClassAssignment.teacher က CustomUser ကို မျှော်လင့်ထားသဖြင့် user_obj ဖြင့် အဓိက ရှာဖွေခြင်း
    try:
        assigned_classes = ClassAssignment.objects.filter(teacher=user_obj)
    except ValueError:
        assigned_classes = ClassAssignment.objects.filter(teacher=teacher) if teacher else []

    # 🌟 HTML Template ထဲတွင် ခေါ်ထားနိုင်သည့် Variable နာမည်များ အကုန် Safe ဖြစ်အောင် ပိုပေးခြင်း
    context = {
        'teacher': teacher,
        'assigned_classes': assigned_classes,
        'classes': assigned_classes,
        'allocations': assigned_classes,
        'assignments': assigned_classes,
    }
    return render(request, 'teacher_dashboard/classes.html', context)
# 4️⃣ SUBMIT NEWS / EVENT FORM
@login_required
def add_event_submission(request):
    user_obj = request.user
    teacher = getattr(user_obj, 'teacher_profile', None) or Teacher.objects.filter(user=user_obj).first()

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        event_date = request.POST.get('event_date')
        image = request.FILES.get('image')

        # 🌟 author field က CustomUser ရော Teacher Model ပါ Safe ဖြစ်အောင် စစ်သိမ်းခြင်း
        try:
            SchoolEvent.objects.create(
                author=user_obj,  # 👈 request.user (CustomUser) ကို ထည့်ပေးရပါမည်
                title=title,
                description=description,
                event_date=event_date,
                image=image,
                status='pending'  # Admin ဘက်သို Pending အဖြစ် ရောက်သွားမည်
            )
        except ValueError:
            SchoolEvent.objects.create(
                author=teacher,
                title=title,
                description=description,
                event_date=event_date,
                image=image,
                status='pending'
            )

        messages.success(request, f'Event "{title}" submitted successfully for review!')
        return redirect('submission_history')

    return render(request, 'teacher_dashboard/add_event.html', {'teacher': teacher})
# 5️⃣ SUBMISSION HISTORY TRACKER
@login_required
def submission_history(request):
    user_obj = request.user

    # 1️⃣ Login ဝင်ထားသော User ၏ Teacher Profile ကို ရှာထုတ်ခြင်း
    teacher = getattr(user_obj, 'teacher_profile', None)
    if not teacher:
        teacher = Teacher.objects.filter(user=user_obj).first()

    # 2️⃣ Submissions (SchoolEvents) များကို Safe ဖြစ်အောင် ဆွဲထုတ်ခြင်း
    try:
        # author field က CustomUser/UserModel ဖြစ်နေပါက
        submissions = SchoolEvent.objects.filter(author=user_obj).order_by('-created_at')
    except ValueError:
        # author field က Teacher Model ဖြစ်နေပါက
        submissions = SchoolEvent.objects.filter(author=teacher).order_by('-created_at') if teacher else []

    context = {
        'teacher': teacher,
        'submissions': submissions,
        'events': submissions,  # Template ထဲတွင် 'events' ဟု သုံးထားပါကပါ အဆင်ပြေစေရန်
    }
    return render(request, 'teacher_dashboard/submission_history.html', context)