from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import ClassAssignment, SchoolEvent,Teacher
from django.db.models import Q
import random
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import update_session_auth_hash

# 1️⃣ TEACHER DASHBOARD HOME
@login_required
def teacher_dashboard(request):
    user_obj = request.user
    if not user_obj.role == 'TEACHER':
        return redirect('logout')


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


@login_required
def teacher_profile(request):
    user_obj = request.user
    teacher = getattr(user_obj, 'teacher_profile', None) or Teacher.objects.filter(user=user_obj).first()

    if not teacher and user_obj.email:
        teacher = Teacher.objects.filter(email=user_obj.email).first()

    if not teacher:
        teacher = Teacher.objects.create(
            user=user_obj,
            name=user_obj.get_full_name() or user_obj.username,
            email=user_obj.email
        )

    if teacher.user != user_obj:
        teacher.user = user_obj
        teacher.save()

    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        emergency_contact_name = request.POST.get('emergency_contact_name', '').strip()
        emergency_contact_phone = request.POST.get('emergency_contact_phone', '').strip()
        permanent_address = request.POST.get('permanent_address', '').strip()
        bio = request.POST.get('bio', '').strip()
        image = request.FILES.get('image')

        # 🌟 1. CustomUser (User Model) Data
        if hasattr(user_obj, 'phone'): user_obj.phone = phone
        if hasattr(user_obj, 'emergency_contact_name'): user_obj.emergency_contact_name = emergency_contact_name
        if hasattr(user_obj, 'emergency_contact_phone'): user_obj.emergency_contact_phone = emergency_contact_phone
        if hasattr(user_obj, 'permanent_address'): user_obj.permanent_address = permanent_address
        if hasattr(user_obj, 'bio'): user_obj.bio = bio

        if image and hasattr(user_obj, 'profile_picture'):
            user_obj.profile_picture = image

        user_obj.save()  # Saves user model & handles file upload

        # 🌟 2. Teacher Profile Model Data
        teacher.phone = phone
        teacher.emergency_contact_name = emergency_contact_name
        teacher.emergency_contact_phone = emergency_contact_phone
        teacher.permanent_address = permanent_address
        teacher.bio = bio

        # Point to user_obj's saved profile picture field instead of re-reading request.FILES
        if image:
            if hasattr(user_obj, 'profile_picture') and user_obj.profile_picture:
                teacher.image = user_obj.profile_picture
            else:
                teacher.image = image

        teacher.save()

        messages.success(request, 'Your profile details have been updated successfully!')
        return redirect('teacher_profile')

    failed_attempts = request.session.get('pwd_failed_attempts', 0)
    is_locked_out = failed_attempts >= 3

    context = {
        'teacher': teacher,
        'failed_attempts': failed_attempts,
        'is_locked_out': is_locked_out,
        'show_otp_modal': request.session.pop('show_otp_modal', False),
        'show_forgot_otp_modal': request.session.pop('show_forgot_otp_modal', False),
        'show_new_password_modal': request.session.pop('show_new_password_modal', False),

    }
    return render(request, 'teacher_dashboard/profile.html', context)

def change_password_by_old(request):
        if request.method == 'POST':
            old_password = request.POST.get('old_password', '').strip()
            new_password = request.POST.get('new_password', '').strip()
            confirm_password = request.POST.get('confirm_password', '').strip()

            failed_attempts = request.session.get('pwd_failed_attempts', 0)

            # 🛑 ၅ ကြိမ်ပြည့်၍ Locked ဖြစ်နေပါက လက်မခံပါ
            if failed_attempts >= 3:
                messages.error(request,
                               'စကားဝှက်အဟောင်း ၇ ကြိမ် မှားယွင်းထားသဖြင့် Locked ဖြစ်သွားပါသည်။ ကျေးဇူးပြု၍ Admin ထံမှ Reset Password ပြန်လည် တောင်းဆိုပေးပါရန်။')
                return redirect('teacher_profile')

            # 1. Old Password စစ်ခြင်း
            if not request.user.check_password(old_password):
                failed_attempts += 1
                request.session['pwd_failed_attempts'] = failed_attempts

                if failed_attempts >= 3:
                    messages.error(request,
                                   'စကားဝှက်အဟောင်း ၇ ကြိမ် မှားယွင်းသွားပါပြီ။ Admin ထံမှ Reset Password ပြန်လည် တောင်းဆိုပေးပါရန်။')
                else:
                    remaining = 3 - failed_attempts
                    messages.error(request,
                                   f'စကားဝှက်အဟောင်း မှားယွင်းနေပါသည်! (နောက်ထပ် {remaining} ကြိမ် မှားပါက Locked ဖြစ်ပါမည်)')
                return redirect('teacher_profile')

            # 2. New Password စစ်ခြင်း
            if new_password != confirm_password:
                    messages.error(request, 'စကားဝှက်အသစ် နှစ်ခု ကိုက်ညီမှု မရှိပါ။ ပြန်လည် ရိုက်ထည့်ပေးပါ။')
                    return redirect('teacher_profile')

            if len(new_password) < 6:
                    messages.error(request, 'စကားဝှက်အသစ်သည် အနည်းဆုံး စာလုံး/ဂဏန်း ၆ လုံး ရှိရပါမည်။')
                    return redirect('teacher_profile')
            if request.user.check_password(old_password):
                user = request.user
                user.set_password(new_password)
                user.save()
                messages.success(request, 'စကားဝှက် အသစ်ကို အောင်မြင်စွာ ပြောင်းလဲပြီးပါပြီ!')
                return redirect('teacher_profile')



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



@login_required(login_url='login')
def change_password_request(request):
    if request.method == 'POST':
        # Form မှ ဒေတာများကို ဖတ်ယူခြင်း
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        # (၁) စကားဝှက်အဟောင်း မှန်/မမှန် စစ်ဆေးခြင်း
        if not user.check_password(old_password):
            messages.error(request, "စကားဝှက်အဟောင်း မှားယွင်းနေပါသည်။ သေချာစွာ ပြန်လည်ရိုက်ထည့်ပါ။")
            return redirect('teacher_profile')

        # (၂) စကားဝှက်အသစ် နှစ်ခု တူ/မတူ စစ်ဆေးခြင်း
        if new_password != confirm_password:
            messages.error(request, "စကားဝှက်အသစ်နှစ်ခု တူညီမှုမရှိပါ။ ပြန်လည်စစ်ဆေးပါ။")
            return redirect('teacher_profile')

        # (၃) အားလုံးမှန်ကန်ပါက Password အသစ် ပြောင်းပေးခြင်း
        user.set_password(new_password)
        user.save()

        # (၄) Password ပြောင်းပြီးပါက Log Out ဖြစ်မသွားအောင် Session ကို Update ပြန်လုပ်ပေးခြင်း
        update_session_auth_hash(request, user)

        messages.success(request, "စကားဝှက်ကို အောင်မြင်စွာ ပြောင်းလဲပြီးပါပြီ။")
        return redirect('teacher_profile')

    # POST method မဟုတ်ပါက Profile စာမျက်နှာသို ပြန်လွှတ်မည်
    return redirect('teacher_profile')

@login_required(login_url='login')
def request_forgot_password_otp(request):
    user = request.user
    if not user.email:
        messages.error(request, "သင့်အကောင့်တွင် Email မရှိသဖြင့် OTP ပို၍မရပါ။")
        return redirect('teacher_profile')

    # ဂဏန်း ၆ လုံးပါ OTP ထုတ်မည်
    otp = str(random.randint(100000, 999999))
    request.session['forgot_pass_otp'] = otp

    subject = 'Password Reset OTP - School SIS'
    message = f'မင်္ဂလာပါ,\n\nသင့်အကောင့်အတွက် Password အသစ်ပြောင်းရန် OTP ကုဒ်မှာ: {otp} ဖြစ်ပါသည်။'

    try:
        send_mail(subject, message, 'your-sender-email@gmail.com', [user.email])
        request.session['show_forgot_otp_modal'] = True
        messages.success(request, 'OTP ကုဒ်ကို သင့် Email သို ပေးပိုလိုက်ပါပြီ။')
    except Exception as e:
        messages.error(request, 'Email ပိုရာတွင် အခက်အခဲရှိနေပါသည်။')
        print(f"Email Error: {e}")  # ယာယီ Error စစ်ရန်

    return redirect('teacher_profile')

# (၂) ပိုထားသော OTP ကို မှန်/မမှန် စစ်ဆေးမည့် View
@login_required(login_url='login')
def verify_password_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp_code', '').strip()
        saved_otp = request.session.get('forgot_pass_otp')

        if not saved_otp:
            messages.error(request, "OTP သက်တမ်းကုန်သွားပါပြီ။ ပြန်လည်တောင်းဆိုပါ။")
            return redirect('teacher_profile')

        if entered_otp == saved_otp:
            # OTP မှန်ကန်ပါက New Password ပေးပြောင်းရန် ခွင့်ပြုမည်
            request.session['can_reset_password'] = True
            request.session['show_new_password_modal'] = True
            messages.success(request, "OTP မှန်ကန်ပါသည်။ စကားဝှက်အသစ် သတ်မှတ်နိုင်ပါပြီ။")
        else:
            request.session['show_forgot_otp_modal'] = True
            messages.error(request, "OTP မှားယွင်းနေပါသည်။ သေချာစွာ ပြန်လည်စစ်ဆေးပါ။")

    return redirect('teacher_profile')


# (၃) OTP မှန်ကန်ပြီးနောက် Password အသစ် ပြောင်းမည့် View
@login_required(login_url='login')
def set_new_password_via_otp(request):
    if request.method == 'POST':
        if not request.session.get('can_reset_password'):
            messages.error(request, "ခွင့်ပြုချက်မရှိပါ။ OTP အရင်တောင်းပါ။")
            return redirect('teacher_profile')

        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password and new_password == confirm_password:
            user = request.user
            user.set_password(new_password)
            user.save()

            # Password ပြောင်းပြီး Log Out ဖြစ်မသွားအောင် ထိန်းပေးခြင်း (အရေးကြီးသည်)
            update_session_auth_hash(request, user)

            # Session ထဲက မလိုအပ်တော့တဲ့ Data တွေ ဖျက်ပစ်ခြင်း
            request.session.pop('forgot_pass_otp', None)
            request.session.pop('can_reset_password', None)

            messages.success(request, "စကားဝှက်အသစ်ကို အောင်မြင်စွာ ပြောင်းလဲပြီးပါပြီ။")
        else:
            request.session['show_new_password_modal'] = True
            messages.error(request, "စကားဝှက်အသစ်နှစ်ခု တူညီမှုမရှိပါ။ ပြန်လည်ရိုက်ထည့်ပါ။")

    return redirect('teacher_profile')

