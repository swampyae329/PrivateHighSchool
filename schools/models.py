from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# (Keep your existing School model here)
class School(models.Model):
    SCHOOL_TYPES = [
        ('DAY', 'Day School'),
        ('BOARDING', 'Boarding School'),
        ('BOTH', 'Day & Boarding'),
    ]

    GENDER_TYPES = [
        ('COED', 'Co-educational'),
        ('BOYS', 'All-Boys'),
        ('GIRLS', 'All-Girls'),
    ]

    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField()

    # Location
    address = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=20)

    # Classification
    school_type = models.CharField(max_length=10, choices=SCHOOL_TYPES, default='DAY')
    gender_profile = models.CharField(max_length=10, choices=GENDER_TYPES, default='COED')
    religious_affiliation = models.CharField(max_length=100, blank=True, null=True)

    # Key Metrics
    tuition = models.PositiveIntegerField(help_text="Annual tuition fee in USD")
    student_body_size = models.PositiveIntegerField()
    student_teacher_ratio = models.DecimalField(max_digits=4, decimal_places=1)
    acceptance_rate = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage value (0-100)"
    )

    # Media & Contact
    logo = models.ImageField(upload_to='school_logos/', blank=True, null=True)
    website = models.URLField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
class Review(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='reviews')
    reviewer_name = models.CharField(max_length=100)
    relationship = models.CharField(
        max_length=50,
        choices=[('PARENT', 'Parent'), ('ALUMNI', 'Alumni'), ('STUDENT', 'Current Student')]
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Rating from 1 to 5 stars"
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reviewer_name}'s {self.rating}-star review for {self.school.name}"