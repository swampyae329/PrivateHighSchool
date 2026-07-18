from django.shortcuts import render, get_object_or_404
from django.db.models import Avg, Q
from .models import School, Review


def school_list(request):
    # Base queryset optimizing database hits for related models
    queryset = School.objects.all()

    # Capture search and filter arguments from the URL
    search_query = request.GET.get('search', '')
    max_tuition = request.GET.get('max_tuition', '')
    school_type = request.GET.get('school_type', '')
    gender_profile = request.GET.get('gender_profile', '')

    # Apply filters dynamically based on user input
    if search_query:
        queryset = queryset.filter(
            Q(name__icontains=search_query) |
            Q(city__icontains=search_query) |
            Q(state__icontains=search_query)
        )
    if max_tuition:
        queryset = queryset.filter(tuition__lte=max_tuition)
    if school_type:
        queryset = queryset.filter(school_type=school_type)
    if gender_profile:
        queryset = queryset.filter(gender_profile=gender_profile)

    context = {
        'schools': queryset,
        'search_query': search_query,
        'max_tuition': max_tuition,
        'school_type': school_type,
        'gender_profile': gender_profile,
    }
    return render(request, "schools/templates/school_list.html", context)


def school_detail(request, slug):
    # Retrieve a single school profile or return a 404 error
    school = get_object_or_404(School, slug=slug)

    # Fetch reviews and calculate the mathematical average rating
    reviews = school.reviews.all().order_by('-created_at')
    average_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0.0

    context = {
        'school': school,
        'reviews': reviews,
        'average_rating': round(average_rating, 1),
    }
    return render(request, "schools/templates/school_detail.html", context)