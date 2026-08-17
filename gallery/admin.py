from django.contrib import admin
from django.db import models
from django.forms import Textarea
from .models import Album, GalleryImage


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 3
    formfield_overrides = {
        models.CharField: {
            'widget': Textarea(attrs={'rows': 3, 'cols': 30})
        },
        models.TextField: {
            'widget': Textarea(attrs={'rows': 3, 'cols': 30})
        },
    }


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'pass_rate', 'distinction_count', 'created_at')
    list_filter = ('category',)

    fieldsets = (
        (None, {
            'fields': ('title', 'category', 'description', 'cover_image')
        }),
        ('Academic Achievements (အောင်ချက်နှင့် ထူးချွန်မှုများ)', {
            'classes': ('group-academic',),
            'fields': (('pass_rate', 'distinction_count'),),
            'description': 'Academic Category အတွက်သာ ဖြည့်ရန်။'
        }),
    )

    inlines = [GalleryImageInline]

    def render_change_form(self, request, context, add=False, change=False, form_url='', obj=None):
        response = super().render_change_form(request, context, add, change, form_url, obj)

        # response ကို အရင် render လုပ်လိုက်သဖြင့် ContentNotRenderedError မတက်တော့ပါ
        response.render()

        custom_js = """
        <script type="text/javascript">
            document.addEventListener('DOMContentLoaded', function() {
                function toggleAcademic() {
                    var categorySelect = document.getElementById('id_category');
                    var academicGroup = document.querySelector('.group-academic');

                    if (categorySelect && academicGroup) {
                        if (categorySelect.value === 'ACADEMIC') {
                            academicGroup.style.display = 'block';
                        } else {
                            academicGroup.style.display = 'none';
                        }
                    }
                }

                var categorySelect = document.getElementById('id_category');
                if (categorySelect) {
                    toggleAcademic();
                    categorySelect.addEventListener('change', toggleAcademic);
                }
            });
        </script>
        """
        response.content = response.content.replace(b'</body>', custom_js.encode('utf-8') + b'</body>')
        return response