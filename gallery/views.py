from django.shortcuts import render, get_object_or_404, redirect
from .models import Album, GalleryImage


def gallery_list(request):
    category = request.GET.get('category')

    # Student Life (EXTRACURRICULAR) ကို ရွေးလိုက်ပါက သီးသန့် Student Life Page သို့ တိုက်ရိုက် ပို့ပေးမည်
    if category == 'EXTRACURRICULAR':
        return redirect('student_life')

    if category:
        albums = Album.objects.filter(category=category).order_by('-created_at')
    else:
        albums = Album.objects.all().order_by('-created_at')

    context = {
        'albums': albums,
        'selected_category': category,
        'categories': Album.CATEGORY_CHOICES,
    }
    return render(request, 'gallery/gallery_list.html', context)


def album_detail(request, pk):
    album = get_object_or_404(Album, pk=pk)

    # တကယ်လို့ Album Detail URL ကနေ EXTRACURRICULAR Album ထဲ ဝင်မိပါကလည်း Student Life Page သို့ Redirect ပို့ပေးမည်
    if album.category == 'EXTRACURRICULAR':
        return redirect('student_life')

    images = album.images.all()
    return render(request, 'gallery/album_detail.html', {'album': album, 'images': images})


# 🌟 Student Life အတွက် အယ်လ်ဘမ် မလိုဘဲ ပုံအားလုံးကို Masonry Layout ဖြင့် ပြပေးမည့် View
def student_life_view(request):
    images = GalleryImage.objects.filter(
        album__category='EXTRACURRICULAR'
    ).order_by('-uploaded_at')

    return render(request, 'gallery/student_life.html', {'images': images})