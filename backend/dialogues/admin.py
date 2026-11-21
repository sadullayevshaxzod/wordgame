from django.contrib import admin
from .models import Dialogue, DialogueLine


class LineInline(admin.TabularInline):
    model = DialogueLine
    extra = 1



@admin.register(Dialogue)
class DialogueAdmin(admin.ModelAdmin):
    list_display = ["title", "level", "is_published"]
    list_filter = ["level", "topics", "is_published"]
    search_fields = ["title"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [LineInline]
    filter_horizontal = ["topics", "vocabulary"]

from django.forms.models import BaseInlineFormSet
from django.db.models import Max

class OrderedLines(BaseInlineFormSet):
    def save_new(self, form, commit=True):
        form.instance.order = (self.instance.lines.aggregate(n=Max('order'))['n'] or 0) + 1
        return super().save_new(form, commit=commit)

LineInline.formset = OrderedLines
LineInline.fields = ['speaker', 'text_en', 'text_uz']
LineInline.extra = 2
DialogueAdmin.fields = ['title','slug','level','topics','description','cover','audio','video_url','is_published']
DialogueAdmin.filter_horizontal = ['topics']
DialogueAdmin.formfield_overrides = {}

_original_choice_field = DialogueAdmin.formfield_for_choice_field

def beginner_choice_field(self,db_field,request,**kwargs):
    if db_field.name == 'level':kwargs['choices']=[('A1','A1'),('A2','A2'),('B1','B1'),('AB','A1–A2 umumiy')]
    return _original_choice_field(self,db_field,request,**kwargs)

DialogueAdmin.formfield_for_choice_field = beginner_choice_field
