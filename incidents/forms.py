import os
from django import forms
from .models import EvidenceAttachment, IncidentCategory, IncidentReport

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


class IncidentReportForm(forms.ModelForm):
    evidence_file = forms.FileField(
        required=False,
        help_text="Optional: Upload JPEG, PNG, or PDF (max 10 MB).",
    )

    class Meta:
        model = IncidentReport
        fields = [
            "title",
            "category",
            "location",
            "incident_datetime",
            "urgency",
            "narrative",
            "is_anonymous",
        ]
        widgets = {
            "incident_datetime": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-control"}
            ),
            "narrative": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = IncidentCategory.objects.filter(is_active=True)
        for field_name, field in self.fields.items():
            if field_name == "is_anonymous":
                field.widget.attrs["class"] = "form-check-input"
            elif "class" not in field.widget.attrs:
                field.widget.attrs["class"] = "form-control"

    def clean_narrative(self):
        narrative = (self.cleaned_data.get("narrative") or "").strip()
        if len(narrative) < 20:
            raise forms.ValidationError(
                "Please provide a detailed narrative of at least 20 characters."
            )
        return narrative

    def clean_evidence_file(self):
        uploaded_file = self.cleaned_data.get("evidence_file")
        if not uploaded_file:
            return None

        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                "Unsupported file type. Only JPG, JPEG, PNG, and PDF files are allowed."
            )
        if uploaded_file.size > MAX_FILE_SIZE_BYTES:
            raise forms.ValidationError("File size must not exceed 10 MB.")
        return uploaded_file


class IncidentStaffReviewForm(forms.ModelForm):
    class Meta:
        model = IncidentReport
        fields = ["status", "urgency", "assigned_staff", "staff_notes"]
        widgets = {
            "staff_notes": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if "class" not in field.widget.attrs:
                field.widget.attrs["class"] = "form-control"