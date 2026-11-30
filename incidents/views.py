from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import CustomUser
from .forms import IncidentReportForm, IncidentStaffReviewForm
from .models import EvidenceAttachment, IncidentReport


def _is_staff_reviewer(user):
    return user.role_code in {
        CustomUser.Role.FACULTY,
        CustomUser.Role.SECURITY,
        CustomUser.Role.ADMIN,
    }


@login_required
def incident_list_view(request):
    user = request.user
    status_filter = request.GET.get("status", "").strip()
    urgency_filter = request.GET.get("urgency", "").strip()

    if _is_staff_reviewer(user):
        reports = IncidentReport.objects.select_related("category", "reporter", "assigned_staff")
        is_reviewer = True
    else:
        reports = IncidentReport.objects.select_related("category", "assigned_staff").filter(
            reporter=user
        )
        is_reviewer = False

    if status_filter:
        reports = reports.filter(status=status_filter)
    if urgency_filter:
        reports = reports.filter(urgency=urgency_filter)

    context = {
        "reports": reports,
        "is_reviewer": is_reviewer,
        "status_choices": IncidentReport.Status.choices,
        "urgency_choices": IncidentReport.Urgency.choices,
        "selected_status": status_filter,
        "selected_urgency": urgency_filter,
    }
    return render(request, "incidents/incident_list.html", context)


@login_required
def incident_create_view(request):
    if request.method == "POST":
        form = IncidentReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.status = IncidentReport.Status.SUBMITTED
            report.save()

            evidence_file = form.cleaned_data.get("evidence_file")
            if evidence_file:
                EvidenceAttachment.objects.create(report=report, file=evidence_file)

            messages.success(
                request,
                f"Incident report #{report.pk} has been submitted successfully.",
            )
            return redirect("incident_detail", pk=report.pk)
        messages.error(request, "Please fix the errors below before submitting your report.")
    else:
        form = IncidentReportForm()

    return render(request, "incidents/incident_form.html", {"form": form, "mode": "create"})


@login_required
def incident_detail_view(request, pk):
    report = get_object_or_404(
        IncidentReport.objects.select_related("category", "reporter", "assigned_staff").prefetch_related(
            "attachments"
        ),
        pk=pk,
    )
    user = request.user
    is_reviewer = _is_staff_reviewer(user)
    is_owner = report.reporter_id == user.pk

    if not (is_reviewer or is_owner):
        raise PermissionDenied("You do not have permission to view this incident report.")

    review_form = None
    if is_reviewer:
        if request.method == "POST":
            review_form = IncidentStaffReviewForm(request.POST, instance=report)
            if review_form.is_valid():
                updated_report = review_form.save(commit=False)
                if not updated_report.assigned_staff:
                    updated_report.assigned_staff = user
                updated_report.save()
                messages.success(request, f"Report #{report.pk} review details updated.")
                return redirect("incident_detail", pk=report.pk)
            messages.error(request, "Please correct the review form errors.")
        else:
            review_form = IncidentStaffReviewForm(instance=report)

    can_edit_own = is_owner and not report.is_locked
    can_delete_own = is_owner and report.status == IncidentReport.Status.SUBMITTED

    context = {
        "report": report,
        "is_reviewer": is_reviewer,
        "is_owner": is_owner,
        "can_edit_own": can_edit_own,
        "can_delete_own": can_delete_own,
        "review_form": review_form,
    }
    return render(request, "incidents/incident_detail.html", context)


@login_required
def incident_update_view(request, pk):
    report = get_object_or_404(IncidentReport, pk=pk)

    if report.reporter_id != request.user.pk:
        raise PermissionDenied("You can only edit your own incident reports.")

    if report.is_locked:
        messages.error(
            request,
            "Resolved or dismissed incident reports are locked and cannot be edited.",
        )
        return redirect("incident_detail", pk=report.pk)

    if request.method == "POST":
        form = IncidentReportForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            updated_report = form.save()
            evidence_file = form.cleaned_data.get("evidence_file")
            if evidence_file:
                EvidenceAttachment.objects.create(report=updated_report, file=evidence_file)
            messages.success(request, f"Incident report #{report.pk} has been updated.")
            return redirect("incident_detail", pk=report.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = IncidentReportForm(instance=report)

    return render(
        request,
        "incidents/incident_form.html",
        {"form": form, "mode": "edit", "report": report},
    )


@login_required
def incident_delete_view(request, pk):
    report = get_object_or_404(IncidentReport, pk=pk)

    if report.reporter_id != request.user.pk and request.user.role_code != CustomUser.Role.ADMIN:
        raise PermissionDenied("You do not have permission to delete this report.")

    if report.reporter_id == request.user.pk and report.status != IncidentReport.Status.SUBMITTED:
        messages.error(
            request,
            "Only reports in 'Submitted' status can be withdrawn/deleted by the reporter.",
        )
        return redirect("incident_detail", pk=report.pk)

    if request.method == "POST":
        report_id = report.pk
        report.delete()
        messages.success(request, f"Incident report #{report_id} has been deleted.")
        return redirect("incident_list")

    return render(request, "incidents/incident_confirm_delete.html", {"report": report})