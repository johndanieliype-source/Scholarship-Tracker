from django.contrib import admin
from .models import StdProfile, SchScheme, ApplRecord, ApplDocument

@admin.register(StdProfile)
class StdProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "course", "education_level", "category")
    search_fields = ("full_name", "user__username", "course")

@admin.register(SchScheme)
class SchSchemeAdmin(admin.ModelAdmin):
    list_display = ("name", "eligible_course", "deadline", "is_active")
    list_filter = ("is_active", "eligible_category")
    search_fields = ("name", "eligible_course")

class ApplDocumentInline(admin.TabularInline):
    model = ApplDocument
    extra = 0

@admin.register(ApplRecord)
class ApplRecordAdmin(admin.ModelAdmin):
    list_display = ("student", "scholarship", "applied_at", "status")
    list_filter = ("status", "scholarship")
    search_fields = ("student__full_name", "scholarship__name")
    inlines = [ApplDocumentInline]

@admin.register(ApplDocument)
class ApplDocumentAdmin(admin.ModelAdmin):
    list_display = ("document_name", "application", "uploaded_at")
