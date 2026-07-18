
from django.contrib import admin
from .models import School

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'state', 'tuition', 'school_type')
    list_filter = ('school_type', 'gender_profile', 'state')
    search_fields = ('name', 'city', 'description')
    prepopulated_fields = {'slug': ('name',)}