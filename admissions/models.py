from django.db import models

# 1. HERO SECTION

class HeroSection(models.Model):
    title = models.CharField(max_length=255, default="Welcome to Admissions")
    subtitle = models.TextField(default="Apply for the upcoming academic year")


    academic_year = models.CharField(max_length=100, default="2026 - 2027 Academic Year",
                                     help_text="e.g. 2026 - 2027 Academic Year")
    admission_period = models.CharField(max_length=200, default="June 1 - July 31, 2026",
                                        help_text="e.g. June 1 to July 31")

    background_image = models.ImageField(upload_to='hero/', blank=True, null=True)

    class Meta:
        verbose_name = "Hero Section"
        verbose_name_plural = "Hero Section"

    def __str__(self):
        return self.title
# 2. MISSION & VISION SECTION
class MissionVision(models.Model):
    mission_text = models.TextField(help_text="Enter Mission Statement")
    vision_text = models.TextField(help_text="Enter Vision Statement")

    class Meta:
        verbose_name = "Mission & Vision"
        verbose_name_plural = "Mission & Vision"

    def __str__(self):
        return "Mission & Vision Settings"


# 3. HOW TO APPLY - REQUIREMENTS
class AdmissionRequirement(models.Model):
    requirement_text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0, help_text="Order of display")

    class Meta:
        ordering = ['order']
        verbose_name = "Admission Requirement"
        verbose_name_plural = "How to Apply - Requirements"

    def __str__(self):
        return self.requirement_text


# 4. HOW TO APPLY - IMPORTANT NOTICES
class ImportantNotice(models.Model):
    notice_text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Important Notice Item"
        verbose_name_plural = "How to Apply - Important Notices"

    def __str__(self):
        return self.notice_text


# 5. BROADCAST NOTICES
class Notice(models.Model):
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Broadcast Notice"
        verbose_name_plural = "Notices (Broadcast)"

    def __str__(self):
        return self.message[:50]


# 6. FAQ SECTION
class FAQ(models.Model):
    ICON_CHOICES = [
        ('fa-circle-question', 'Default (Question Circle)'),
        ('fa-school', 'School / Environment'),
        ('fa-utensils', 'Cafeteria / Food'),
        ('fa-bus', 'Transport / Bus'),
        ('fa-chalkboard-user', 'Teacher / Education'),
        ('fa-trophy', 'Activities / Sports'),
        ('fa-star', 'Star / Highlight'),
    ]

    question = models.CharField(max_length=500)
    answer = models.TextField()
    icon_class = models.CharField(max_length=50, choices=ICON_CHOICES, default='fa-circle-question')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


# 7. ONLINE ADMISSION APPLICATION
class StudentApplication(models.Model):
    student_name = models.CharField(max_length=255)
    parent_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    grade_applying_for = models.CharField(max_length=100)
    address = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, default='pending')
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = "Student Application"
        verbose_name_plural = "Admission Applications"

    def __str__(self):
        return f"{self.student_name} - {self.grade_applying_for}"