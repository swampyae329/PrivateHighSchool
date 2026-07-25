from django.shortcuts import render
from .models import AboutPage

def home(request):
    return render(request, 'core/home.html')


def about_view(request):
    # Retrieve the first record from the AboutPage table
    about_data = AboutPage.objects.first()

    context = {
        'about': about_data
    }
    return render(request, 'core/about.html', context)