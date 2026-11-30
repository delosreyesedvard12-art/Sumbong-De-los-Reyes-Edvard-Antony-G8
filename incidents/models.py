from django.db import models
from django.conf import settings
from django.utils import timezone


class IncidentCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Incident Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class IncidentReport(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        ESCALATED = "ESCALATED", "Escalated"
        RESOLVED = "RESOLVED", "Resolved"
        DISMISSED = "DISMISSED", "Dismissed"

    class Urgency(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="incident_reports",
    )

    assigned_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_incidents",
    )

    category = models.ForeignKey(
        IncidentCategory,
        on_delete=models.PROTECT,
        related_name="reports",
    )

    title = models.CharField(max_length=150)
    location = models.CharField(
        max_length=150,
        help_text="Building, floor, room, or specific campus area",
    )

    incident_datetime = models.DateTimeField(default=timezone.now)
    narrative = models.TextField(
        help_text="Provide at least 20 characters describing what happened."
    )

    urgency = models.CharField(
        max_length=15,
        choices=Urgency.choices,
        default=Urgency.MEDIUM,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )

    is_anonymous = models.BooleanField(
        default=False,
        help_text="Hide your identity in staff review queues while keeping audit records intact.",
    )
    staff_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} - {self.title} ({self.get_status_display()})"

    @property
    def is_locked(self):
        return self.status in {self.Status.RESOLVED, self.Status.DISMISSED}


class EvidenceAttachment(models.Model):
    report = models.ForeignKey(
        IncidentReport,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    file = models.FileField(upload_to="evidence/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evidence for Report #{self.report_id}"

