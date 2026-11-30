from django.contrib import admin
from .models import EvidenceAttachment, IncidentCategory, IncidentReport

class EvidenceAttachmentInline(admin.TabularInline):
    model = EvidenceAttachment
    extra = 0

@admin.register(IncidentCategory)
class IncidentCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name"]

@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "category", "reporter", "urgency", "status", "created_at"]
    list_filter = ["status", "urgency", "category"]
    search_fields = ["title", "location", "narrative", "reporter__username"]
    inlines = [EvidenceAttachmentInline]