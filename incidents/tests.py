import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import IncidentCategory, IncidentReport

User = get_user_model()


def make_user(username, role, n):
    return User.objects.create_user(
        username=username,
        password="StrongPass123!",
        email=f"{username}@cit.edu",
        id_number=f"21-0000-{n:03d}",
        role_code=role,
    )


class IncidentBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = IncidentCategory.objects.create(name="Safety Hazard")
        cls.student = make_user("student1", User.Role.STUDENT, 1)
        cls.other = make_user("student2", User.Role.STUDENT, 2)
        cls.faculty = make_user("faculty1", User.Role.FACULTY, 3)
        cls.admin = make_user("admin1", User.Role.ADMIN, 4)
        cls.report = IncidentReport.objects.create(
            reporter=cls.student,
            category=cls.category,
            title="Broken railing",
            location="Library 2F",
            narrative="The railing on the second floor is loose and unsafe.",
        )

    def valid_data(self, **overrides):
        past = timezone.now() - timedelta(hours=1)
        data = {
            "title": "Water spill in hallway",
            "category": self.category.pk,
            "location": "Building A",
            "incident_datetime": past.strftime("%Y-%m-%d %H:%M"),
            "urgency": "MEDIUM",
            "narrative": "A large water spill is blocking the hallway near room 204.",
        }
        data.update(overrides)
        return data


class IncidentCreateTests(IncidentBase):
    def test_valid_report_is_created(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("incident_create"), self.valid_data())
        self.assertEqual(IncidentReport.objects.count(), 2)
        new = IncidentReport.objects.get(title="Water spill in hallway")
        self.assertRedirects(response, reverse("incident_detail", args=[new.pk]))
        self.assertEqual(new.reporter, self.student)
        self.assertEqual(new.status, IncidentReport.Status.SUBMITTED)

    def test_short_narrative_is_rejected(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("incident_create"), self.valid_data(narrative="too short"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(IncidentReport.objects.count(), 1)

    def test_future_date_is_rejected(self):
        future = (timezone.now() + timedelta(days=2)).strftime("%Y-%m-%d %H:%M")
        self.client.force_login(self.student)
        response = self.client.post(reverse("incident_create"), self.valid_data(incident_datetime=future))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(IncidentReport.objects.count(), 1)

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_disallowed_file_type_is_rejected(self):
        bad = SimpleUploadedFile("virus.exe", b"MZ fake", content_type="application/octet-stream")
        self.client.force_login(self.student)
        response = self.client.post(reverse("incident_create"), {**self.valid_data(), "evidence_file": bad})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(IncidentReport.objects.count(), 1)


class IncidentAccessTests(IncidentBase):
    def test_login_required_on_all_incident_urls(self):
        urls = [
            reverse("incident_list"),
            reverse("incident_create"),
            reverse("incident_detail", args=[self.report.pk]),
            reverse("incident_update", args=[self.report.pk]),
            reverse("incident_delete", args=[self.report.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}", fetch_redirect_response=False)

    def test_other_student_cannot_view_report(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("incident_detail", args=[self.report.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_student_cannot_edit_report(self):
        self.client.force_login(self.other)
        url = reverse("incident_update", args=[self.report.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, self.valid_data(title="Hacked title")).status_code, 403)
        self.report.refresh_from_db()
        self.assertEqual(self.report.title, "Broken railing")

    def test_other_student_cannot_delete_report(self):
        self.client.force_login(self.other)
        response = self.client.post(reverse("incident_delete", args=[self.report.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(IncidentReport.objects.filter(pk=self.report.pk).exists())

    def test_student_cannot_change_status_through_review_form(self):
        self.client.force_login(self.student)
        self.client.post(
            reverse("incident_detail", args=[self.report.pk]),
            {"status": "RESOLVED", "urgency": "LOW", "staff_notes": "self-resolved"},
        )
        self.report.refresh_from_db()
        self.assertEqual(self.report.status, IncidentReport.Status.SUBMITTED)

    def test_anonymous_reporter_is_masked_for_faculty(self):
        self.report.is_anonymous = True
        self.report.save()
        self.client.force_login(self.faculty)
        response = self.client.get(reverse("incident_detail", args=[self.report.pk]))
        self.assertContains(response, "Anonymous")
        self.assertNotContains(response, "student1")


class IncidentUpdateDeleteTests(IncidentBase):
    def test_faculty_can_update_status(self):
        self.client.force_login(self.faculty)
        self.client.post(
            reverse("incident_detail", args=[self.report.pk]),
            {"status": "UNDER_REVIEW", "urgency": "HIGH", "assigned_staff": self.faculty.pk, "staff_notes": "Checking."},
        )
        self.report.refresh_from_db()
        self.assertEqual(self.report.status, IncidentReport.Status.UNDER_REVIEW)

    def test_locked_report_cannot_be_edited(self):
        self.report.status = IncidentReport.Status.RESOLVED
        self.report.save()
        self.client.force_login(self.student)
        response = self.client.post(reverse("incident_update", args=[self.report.pk]), self.valid_data(title="New title"))
        self.assertRedirects(response, reverse("incident_detail", args=[self.report.pk]))
        self.report.refresh_from_db()
        self.assertEqual(self.report.title, "Broken railing")

    def test_get_does_not_delete_but_post_does(self):
        self.client.force_login(self.student)
        url = reverse("incident_delete", args=[self.report.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(IncidentReport.objects.filter(pk=self.report.pk).exists())
        self.assertRedirects(self.client.post(url), reverse("incident_list"))
        self.assertFalse(IncidentReport.objects.filter(pk=self.report.pk).exists())

    def test_invalid_id_shows_custom_404(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("incident_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")