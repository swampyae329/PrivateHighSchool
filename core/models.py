from django.db import models
from django.core.validators import FileExtensionValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.conf import settings
# --- File upload paths helper functions ---
def school_logo_path(instance, filename):
    ext = filename.split('.')[-1]
    slug = instance.slug or 'school'
    return f"schools/{slug}/logo.{ext}"

def school_icon_path(instance, filename):
    slug = instance.slug or 'school'
    return f"schools/{slug}/favicon.ico"


class PrivateHighSchool(models.Model):
    # --- Curriculum & System Types ---
    CURRICULUM_CHOICES = [
        ('NATIONAL', _('Myanmar National Curriculum (MOE)')),
        ('INTERNATIONAL', _('International Curriculum (IGCSE/IB/Cambridge)')),
        ('HYBRID', _('Hybrid (National + International)')),
    ]

    # Myanmar's basic education regions
    REGION_CHOICES = [
        ('YGN', _('Yangon Region')),
        ('MDY', _('Mandalay Region')),
        ('NPT', _('Nay Pyi Taw Union Territory')),
        ('AYY', _('Ayeyarwady Region')),
        ('BGO', _('Bago Region')),
        ('MAG', _('Magway Region')),
        ('SGG', _('Sagaing Region')),
        ('TNY', _('Tanintharyi Region')),
        ('CHN', _('Chin State')),
        ('KAC', _('Kachin State')),
        ('KAH', _('Kayah State')),
        ('KAY', _('Kayin State')),
        ('MON', _('Mon State')),
        ('RNE', _('Rakhine State')),
        ('SHN', _('Shan State')),
    ]

    # --- Basic Info ---
    name_en = models.CharField(
        max_length=255,
        verbose_name=_("School Name (English)")
    )
    name_mm = models.CharField(
        max_length=255,
        verbose_name=_("School Name (Myanmar)"),
        blank=True
    )
    slug = models.SlugField(
        unique=True,
        help_text=_("Used for clean URLs (e.g., greenwood-academy)")
    )

    # --- Visual Assets (Logo & Favicon) ---
    logo = models.ImageField(
        upload_to=school_logo_path,
        blank=True,
        null=True,
        verbose_name=_("School Logo"),
        help_text=_("Upload a high-resolution logo image (JPEG/PNG preferred).")
    )
    favicon = models.FileField(
        upload_to=school_icon_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['ico'])],
        verbose_name=_("Browser Icon (Favicon)"),
        help_text=_("Must be an authentic .ico file type for web browser tabs.")
    )

    # --- MOE Regulatory Compliance ---
    moe_registration_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("MOE Registration License Number"),
        help_text=_("Official license identifier provided by the Ministry of Education.")
    )
    license_issued_date = models.DateField(verbose_name=_("License Issued Date"))
    license_expiry_date = models.DateField(verbose_name=_("License Expiry Date"))
    is_active_registration = models.BooleanField(
        default=True,
        verbose_name=_("Is Registration Active?")
    )

    # --- Educational Specifics ---
    curriculum_type = models.CharField(
        max_length=20,
        choices=CURRICULUM_CHOICES,
        default='NATIONAL',
        verbose_name=_("Curriculum Type")
    )

    # KG+12 High School tracks (Grades 10-12)
    offers_grade_10 = models.BooleanField(default=True, verbose_name=_("Offers Grade 10"))
    offers_grade_11 = models.BooleanField(default=True, verbose_name=_("Offers Grade 11"))
    offers_grade_12 = models.BooleanField(default=True, verbose_name=_("Offers Grade 12 (Matriculation Equivalent)"))

    has_boarding_hostel = models.BooleanField(
        default=False,
        verbose_name=_("Has Boarding/Hostel Facility"),
        help_text=_("Requires strict gender separation under the Private School Registration Law.")
    )

    # --- Location Data ---
    region_state = models.CharField(
        max_length=3,
        choices=REGION_CHOICES,
        verbose_name=_("Region / State")
    )
    township = models.CharField(
        max_length=100,
        verbose_name=_("Township"),
        help_text=_("e.g., Kamayut, Bahan, Chanayethazan")
    )
    address_details = models.TextField(
        verbose_name=_("Detailed Address"),
        help_text=_("Street name, Quarter, Ward details")
    )
    location_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("Google Map url"),
        help_text=_("e.g., https://www.google.map"),
        validators=[
            RegexValidator(
                regex=r"^(https?://)?(www\.)?(google\.com/maps|maps\.google\.com|goo\.gl/maps|maps\.app\.goo\.gl)/.+$",
                message=_(
                    "Must be a valid Google Maps URL (e.g., https://maps.google.com/?q=... or https://maps.app.goo.gl/...)"
                    )
                )

        ]
    )

    # --- Contact Details ---
    phone_regex = RegexValidator(
        regex=r'^\+?95\d{7,10}$|^0\d{7,10}$',
        message=_("Phone number must be entered in Myanmar formats: '09...' or '+959...'. Up to 11 digits allowed.")
    )
    primary_phone = models.CharField(validators=[phone_regex], max_length=15, verbose_name=_("Primary Phone"))
    email = models.EmailField(blank=True, verbose_name=_("Official Email Address"))
    website = models.URLField(blank=True, verbose_name=_("Website URL"))
    school_hours =models.TextField(
        blank=True,
        help_text=_("Example:\nMon-Fri: 8:00 AM - 4:00 PM\nSat: 8:00 AM - 12:00 PM\nSun: Closed")
    )

    # --- Social Media Links ---
    facebook_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("Facebook Page / Profile"),
        help_text=_("e.g., https://www.facebook.com/your-school-page"),
        validators=[
            RegexValidator(
                regex=r'^(https?://)?(www\.)?(facebook\.com|fb\.com)/.+$',
                message=_("Must be a valid Facebook URL (e.g., https://facebook.com/yourpage)")
            )
        ]
    )
    youtube_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("YouTube Channel"),
        help_text=_("e.g., https://www.youtube.com/@your-school-channel"),
        validators=[
            RegexValidator(
                regex=r'^(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+$',
                message=_("Must be a valid YouTube URL (e.g., https://youtube.com/@channel)")
            )
        ]
    )
    instagram_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("Instagram Account"),
        help_text=_("e.g., https://www.instagram.com/your-school-account"),
        validators=[
            RegexValidator(
                regex=r'^(https?://)?(www\.)?instagram\.com/.+$',
                message=_("Must be a valid Instagram URL (e.g., https://instagram.com/youraccount)")
            )
        ]
    )
    telegram_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("Telegram Channel / Group"),
        help_text=_("e.g., https://t.me/your-school-channel"),
        validators=[
            RegexValidator(
                regex=r'^(https?://)?(www\.)?(t\.me|telegram\.me)/.+$',
                message=_("Must be a valid Telegram URL (e.g., https://t.me/yourchannel)")
            )
        ]
    )

    # --- Metadata ---
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Private High School")
        verbose_name_plural = _("Private High School Profile")
        ordering = ['name_en']
        indexes = [
            models.Index(fields=['moe_registration_number']),
            models.Index(fields=['region_state', 'township']),
        ]

    def clean(self):
        super().clean()
        if not self.pk and PrivateHighSchool.objects.exists():
            raise ValidationError(_("You can only configure one Private High School instance in this system."))

    def save(self, *args, **kwargs):
        self.id = 1
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevents deletion via admin/code

    @classmethod
    def load(cls):
        """Safely fetch or initialize the singleton school instance."""
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return f"{self.name_en} ({self.get_region_state_display()})"


class AboutPage(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    story = models.TextField(blank=True, null=True)
    vision = models.TextField(blank=True, null=True) # 👈 ဤနေရာတွင် blank, null တိုးပေးပါ
    mission = models.TextField(blank=True, null=True) # 👈 ဤနေရာတွင် blank, null တိုးပေးပါ
    principal_name = models.CharField(max_length=255, blank=True, null=True)
    principal_image = models.ImageField(upload_to='about/', blank=True, null=True)
    principal_message = models.TextField(blank=True, null=True)
    class Meta:
        verbose_name = "About Page Content"
        verbose_name_plural = "About Page Contents"

    def str(self):
        return self.title if self.title else "School About Page Configuration"

    class Meta:
        verbose_name = "About Page Content"
        verbose_name_plural = "About Page Content"

    # 🌟 Quality Control: Admin ကနေ Row အသစ်တွေအများကြီး ထပ်ဆောက်လိုမရအောင် ထိန်းချုပ်ခြင်း
    def clean(self):
        if not self.pk and AboutPage.objects.exists():
            raise ValidationError("You can only configure one About Page instance. Please edit the existing one.")

    def save(self, *args, **kwargs):
        self.id = 1
        self.pk = 1
        super().save(*args, **kwargs)

    def str(self):
        return self.title


# 1. Admission Application Model
# =========================================================================
class StudentApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    GRADE_CHOICES = [
        ('grade_10', 'Grade 10'),
        ('grade_11', 'Grade 11'),
        ('grade_12', 'Grade 12'),
    ]

    student_name = models.CharField(max_length=100)
    parent_name = models.CharField(max_length=100)
    email = models.EmailField()

    phone_regex = RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be valid.")
    phone_number = models.CharField(validators=[phone_regex], max_length=17)

    applied_grade = models.CharField(max_length=20, choices=GRADE_CHOICES)
    previous_school = models.CharField(max_length=200, blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def str(self):
        return f"{self.student_name} - {self.applied_grade} ({self.status})"


# =========================================================================
# 2. Academic System Models
# =========================================================================


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)

    def str(self):
        return self.name



class Classroom(models.Model):
    name = models.CharField(max_length=50)
    room_number = models.CharField(max_length=20, blank=True, null=True)

    def str(self): # ✅ Fixed str
        return self.name


class ClassAssignment(models.Model):
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    academic_year = models.CharField(max_length=20, default="2026-2027")

    def str(self): # ✅ Fixed str
        return f"{self.teacher.name} -> {self.classroom.name} ({self.subject.name})"

    class Meta:
        unique_together = ('teacher', 'classroom', 'subject', 'academic_year')
# 3. School Events & News Announcements Model
# =========================================================================
class SchoolEvent(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    event_date = models.DateField()
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Foreign key referencing CustomUser dynamic model setting
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='school_events',  # Added related_name for easy reverse queries (e.g. user.school_events.all())
    )

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='approved'
    )
    admin_remark = models.TextField(blank=True, null=True)

    def __str__(self):  # Fixed typo: double underscores (__str__) are required
        return self.title