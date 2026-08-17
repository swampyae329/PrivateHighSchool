from django.db import models

class Album(models.Model):
    CATEGORY_CHOICES = [
        ('ACADEMIC', 'Academic Records & Outstanding Students'),
        ('EXTRACURRICULAR', 'Extra-Curricular Activities (Student Life)'),
        ('EVENTS', 'School Events & Ceremonies'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='EVENTS')
    description = models.TextField(blank=True, null=True)
    pass_rate = models.CharField(max_length=50, blank=True, null=True, help_text="ဥပမာ - 100%")
    distinction_count = models.CharField(max_length=100, blank=True, null=True, help_text="ဥပမာ - 28 Distinction Holders")
    cover_image = models.ImageField(upload_to='albums/covers/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"

class GalleryImage(models.Model):
    album = models.ForeignKey(Album, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='gallery/')
    caption = models.TextField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.album.title}"