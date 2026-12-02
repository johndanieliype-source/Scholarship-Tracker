from email.mime import application
import json
import csv
import re

from aiohttp import request
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.db.models import Count
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import (
    RegistrationForm,
    StdProfileForm,
    ApplDocumentForm,
    ScholarshipForm,
    SchApplForm
)
from .models import StdProfile, SchScheme, ApplRecord, ApplDocument
# --------------------------------------------------
# APPLICATION PROFILE SNAPSHOT
# --------------------------------------------------

def get_profile_snapshot(student):
    """
    Capture the student's saved profile values.
    File fields are compared using their stored file names.
    """

    snapshot = {}

    excluded_fields = {"id", "user", "created_at"}

    for field in student._meta.concrete_fields:

        if field.name in excluded_fields:
            continue

        value = getattr(student, field.name)

        if hasattr(value, "name"):
            value = value.name

        elif value is not None:
            value = str(value)

        snapshot[field.name] = value

    return snapshot


# --------------------------------------------------
# DELETE APPLICATION AND ITS UPLOADED FILES
# --------------------------------------------------

def delete_application_and_files(application):
    """
    Delete uploaded files from storage and delete the
    application and its related document records.
    """

    documents = list(application.documents.all())

    for document in documents:
        if document.file:
            document.file.delete(save=False)

    application.delete()


# --------------------------------------------------
# ROLE-BASED LOGIN
# --------------------------------------------------

class RoleBasedLoginView(LoginView):
    template_name = "registration/login.html"

    def get_success_url(self):
        if self.request.user.is_staff or self.request.user.is_superuser:
            return "/staff/dashboard/"

        return "/"


# --------------------------------------------------
# HOME
# --------------------------------------------------

def home(request):
    scholarships = SchScheme.objects.filter(
        is_active=True
    ).order_by("deadline")[:6]

    return render(request, "home.html", {
        "scholarships": scholarships
    })


# --------------------------------------------------
# STUDENT REGISTRATION
# --------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect("admin_profile")

        return redirect("student_profile")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Your account has been created successfully."
            )

            return redirect("student_profile")
    else:
        form = RegistrationForm()

    return render(request, "registration/register.html", {
        "form": form
    })


# --------------------------------------------------
# STUDENT PROFILE
# --------------------------------------------------

@login_required
def student_profile(request):

    # Admin accounts must use the admin profile.
    if request.user.is_staff or request.user.is_superuser:
        return redirect("admin_profile")

    profile = StdProfile.objects.filter(
        user=request.user
    ).first()

    if request.method == "POST":
        form = StdProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()

            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({
                    "success": True,
                    "message": "Profile saved successfully."
                })

            messages.success(
                request,
                "Your student profile has been saved."
            )

            return redirect("student_profile")

        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({
                "success": False,
                "errors": form.errors.get_json_data()
            }, status=400)

    else:
        form = StdProfileForm(instance=profile)

    return render(request, "student/profile.html", {
        "form": form,
        "profile": profile
    })


# --------------------------------------------------
# SCHOLARSHIP ELIGIBILITY CHECK
# --------------------------------------------------

def grade_to_percentage(grade):
    """Convert a stored grade such as 92%, 9.2 CGPA, or 9.2 to percentage."""
    if not grade:
        return None

    grade_text = str(grade).strip().casefold()
    match = re.search(r"-?\d+(?:\.\d+)?", grade_text)

    if not match:
        return None

    score = float(match.group())
    is_cgpa = "cgpa" in grade_text or ("%" not in grade_text and score <= 10)

    if score < 0:
        return None

    if is_cgpa:
        if score > 10:
            return None
        score *= 10

    if score > 100:
        return None

    return score


def check_eligibility(student, scholarship):

    student_course = re.sub(
        r"[^a-z0-9]+",
        " ",
        student.course.casefold()
    ).strip()

    eligible_course = re.sub(
        r"[^a-z0-9]+",
        " ",
        scholarship.eligible_course.casefold()
    ).strip()

    if "data science" in eligible_course:

        words = set(student_course.split())

        course_matches = (
            "data science" in student_course
            or "bca" in words
            or "bachelor of computer applications" in student_course
            or "computer science" in student_course
            or {"bsc", "cs"}.issubset(words)
            or "bachelor of science computer science" in student_course
        )

    else:

        course_matches = (
            bool(student_course and eligible_course)
            and (
                eligible_course in student_course
                or student_course in eligible_course
            )
        )

    reasons = []

    # Use the Bachelor's degree grade as the general academic score
    # for scholarship minimum-percentage eligibility, regardless of level.
    required_grades = [
        ("Bachelor's Degree", student.bachelors_grade),
    ]

    for qualification, raw_grade in required_grades:
        grade_percentage = grade_to_percentage(raw_grade)

        if grade_percentage is None:
            reasons.append(
                f"Please enter a valid {qualification} percentage or CGPA."
            )
        elif grade_percentage < float(scholarship.minimum_percentage):
            reasons.append(
                f"Your {qualification} score ({grade_percentage:g}%) is below "
                f"the required {scholarship.minimum_percentage}%."
            )

    if student.annual_family_income > scholarship.maximum_family_income:
        reasons.append(
            "Your annual family income exceeds the scholarship limit."
        )

    if (
        student.category.strip().casefold()
        != scholarship.eligible_category.strip().casefold()
    ):
        reasons.append(
            "Your category does not match the scholarship requirements."
        )

    if not course_matches:
        reasons.append(
            "Your course does not match the scholarship requirements."
        )

    if scholarship.deadline < timezone.localdate():
        reasons.append(
            "The application deadline has passed."
        )

    if not scholarship.is_active:
        reasons.append(
            "This scholarship is currently inactive."
        )

    return len(reasons) == 0, reasons


# --------------------------------------------------
# SCHOLARSHIP LIST
# --------------------------------------------------

def scholarship_list(request):

    scholarships = SchScheme.objects.filter(
        is_active=True
    ).order_by("deadline")

    query = request.GET.get("q", "").strip()

    if query:
        scholarships = scholarships.filter(
            name__icontains=query
        )

    paginator = Paginator(scholarships, 6)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "scholarships/list.html", {
        "page_obj": page_obj,
        "scholarships": page_obj,
        "query": query
    })


# --------------------------------------------------
# SCHOLARSHIP DETAILS
# --------------------------------------------------

def scholarship_detail(request, scholarship_id):

    scholarship = get_object_or_404(
        SchScheme,
        id=scholarship_id
    )

    eligible = None
    reasons = []
    profile = None

    if request.user.is_authenticated:
        if not request.user.is_staff and not request.user.is_superuser:

            profile = StdProfile.objects.filter(
                user=request.user
            ).first()

            if profile:
                eligible, reasons = check_eligibility(
                    profile,
                    scholarship
                )

    return render(request, "scholarships/detail.html", {
        "scholarship": scholarship,
        "eligible": eligible,
        "reasons": reasons,
        "profile": profile
    })


# --------------------------------------------------
# AJAX ELIGIBILITY CHECK
# --------------------------------------------------

@login_required
def check_scholarship_eligibility(request, scholarship_id):

    if request.user.is_staff or request.user.is_superuser:
        return JsonResponse({
            "eligible": False,
            "message": "Admin accounts cannot check student eligibility."
        }, status=403)

    scholarship = get_object_or_404(
        SchScheme,
        id=scholarship_id,
        is_active=True
    )

    profile = StdProfile.objects.filter(
        user=request.user
    ).first()

    if not profile:
        return JsonResponse({
            "eligible": False,
            "message": "Please complete your student profile first."
        })

    eligible, reasons = check_eligibility(
        profile,
        scholarship
    )

    if eligible:
        return JsonResponse({
            "eligible": True,
            "message": "You meet the requirements. Upload admission proof to apply."
        })

    return JsonResponse({
        "eligible": False,
        "message": "You do not currently meet the requirements.",
        "reasons": reasons
    })

# ==================================================
# APPLY FOR SCHOLARSHIP
# ==================================================

@login_required
def apply(request, scholarship_id):
    if request.user.is_staff or request.user.is_superuser:
        messages.error(request, "Staff members cannot apply for scholarships.")
        return redirect("scholarship_list")

    student = StdProfile.objects.filter(user=request.user).first()
    if not student:
        messages.error(request, "Please complete your student profile first.")
        return redirect("student_profile")

    scholarship = get_object_or_404(SchScheme, id=scholarship_id, is_active=True)
    eligible, reasons = check_eligibility(student, scholarship)
    if not eligible:
        messages.error(request, "You are not eligible for this scholarship: " + ", ".join(reasons))
        return redirect("scholarship_detail", scholarship_id=scholarship.id)

    current_snapshot = get_profile_snapshot(student)
    # Rejected applications remain in history but do not block a new application.
    existing_application = ApplRecord.objects.filter(
        student=student,
        scholarship=scholarship,
        status__in=["Pending", "Approved"],
    ).first()

    replace_existing = False
    if existing_application:
        profile_changed = (
            bool(existing_application.profile_snapshot)
            and existing_application.profile_snapshot != current_snapshot
        )
        if not profile_changed:
            messages.warning(request, "You have already applied for this scholarship.")
            return redirect("my_applications")
        replace_existing = True

    form = SchApplForm(
        request.POST or None,
        request.FILES or None,
        scholarship_level=scholarship.scholarship_level,
    )

    if request.method == "POST":
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Replace only an active application when the saved profile changed.
                    if replace_existing:
                        delete_application_and_files(existing_application)

                    application = ApplRecord.objects.create(
                        student=student,
                        scholarship=scholarship,
                        status="Pending",
                        profile_snapshot=current_snapshot,
                    )

                    
# Bachelor's supporting documents remain in the student profile.
                    if scholarship.scholarship_level == "BACHELORS":

                        if not student.bachelors_marks_card or not student.identity_proof:
                            raise ValueError(
                                "Upload your Bachelor's marks card and general identity proof "
                                "in your profile before applying."
                            )

                        ApplDocument.objects.create(
                            application=application,
                            document_name="BACHELORS_MARKS_CARD",
                            file=student.bachelors_marks_card.name,
                        )

                        ApplDocument.objects.create(
                            application=application,
                            document_name="ID_PROOF",
                            file=student.identity_proof.name,
                        )


                    # Every applicant must upload admission proof or a course ID card.
                    ApplDocument.objects.create(
                        application=application,
                        document_name="MASTERS_ADMISSION_PROOF",
                        file=form.cleaned_data["masters_admission_proof"],
                    )


                messages.success(
                    request,
                    "Your scholarship application has been submitted successfully.",
                )
                return redirect("my_applications")
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("student_profile")
            except IntegrityError:
                messages.warning(
                    request,
                    "An active application for this scholarship already exists.",
                )
                return redirect("my_applications")
        else:
            messages.error(request, "Please correct the errors in the application form.")

    return render(request, "portal/apply.html", {
        "form": form,
        "student": student,
        "scholarship": scholarship,
    })

# --------------------------------------------------
# STUDENT APPLICATIONS
# --------------------------------------------------

@login_required
def my_applications(request):

    if request.user.is_staff or request.user.is_superuser:
        return redirect("admin_profile")

    student = StdProfile.objects.filter(
        user=request.user
    ).first()

    applications = (
        ApplRecord.objects
        .filter(student=student)
        .select_related("scholarship")
        .prefetch_related("documents")
        .order_by("-applied_at")
        if student
        else ApplRecord.objects.none()
    )

    return render(request, "applications/my_applications.html", {
        "applications": applications,
        "student": student
    })

# --------------------------------------------------
# UPLOAD APPLICATION DOCUMENT
# --------------------------------------------------

@login_required
def upload_document(request, application_id):

    if request.user.is_staff or request.user.is_superuser:
        return redirect("admin_profile")

    student = StdProfile.objects.filter(
        user=request.user
    ).first()

    if not student:
        return redirect("student_profile")

    application = get_object_or_404(
        ApplRecord,
        id=application_id,
        student=student
    )

    if request.method == "POST":

        form = ApplDocumentForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            document = form.save(commit=False)
            document.application = application
            document.save()

            messages.success(
                request,
                "Document uploaded successfully."
            )

            return redirect("my_applications")

    else:
        form = ApplDocumentForm()

    return render(request, "applications/upload_document.html", {
        "form": form,
        "application": application
    })


# --------------------------------------------------
# ADMIN ADD SCHOLARSHIP
# --------------------------------------------------

@staff_member_required
def add_scholarship(request):

    if request.method == "POST":
        form = ScholarshipForm(request.POST)

        if form.is_valid():
            scholarship = form.save()

            messages.success(
                request,
                f'"{scholarship.name}" has been added successfully.'
            )

            return redirect("admin_dashboard")

    else:
        form = ScholarshipForm()

    return render(request, "admin/add_scholarship.html", {
        "form": form
    })

# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@staff_member_required
def admin_dashboard(request):

    total_students = StdProfile.objects.count()
    total_scholarships = SchScheme.objects.count()
    total_applications = ApplRecord.objects.count()
    total_documents = ApplDocument.objects.count()

    pending_applications = ApplRecord.objects.filter(
        status="Pending"
    ).count()

    approved_applications = ApplRecord.objects.filter(
        status="Approved"
    ).count()

    # Keep the historical rejection count.
    rejected_applications = ApplRecord.objects.filter(
        status="Rejected"
    ).count()

    scholarships = SchScheme.objects.all().order_by("name")

    # Rejected applications are excluded from the visible recent list.
    recent_applications = (
        ApplRecord.objects
        .exclude(status="Rejected")
        .select_related("student", "scholarship")
        .order_by("-applied_at")[:5]
    )

    # Retain historical status totals for the chart.
    status_data = (
        ApplRecord.objects
        .values("status")
        .annotate(total=Count("id"))
        .order_by("status")
    )

    application_status_labels = [
        item["status"] for item in status_data
    ]

    application_status_data = [
        item["total"] for item in status_data
    ]

    scholarship_data_queryset = (
        ApplRecord.objects
        .values("scholarship__name")
        .annotate(total=Count("id"))
        .order_by("scholarship__name")
    )

    scholarship_labels = [
        item["scholarship__name"]
        for item in scholarship_data_queryset
    ]

    scholarship_data = [
        item["total"]
        for item in scholarship_data_queryset
    ]

    return render(request, "admin/dashboard.html", {
        "stats": [],

        "total_students": total_students,
        "total_scholarships": total_scholarships,
        "total_applications": total_applications,
        "total_documents": total_documents,

        "pending_applications": pending_applications,
        "approved_applications": approved_applications,
        "rejected_applications": rejected_applications,

        "scholarships": scholarships,
        "recent_applications": recent_applications,

        "application_status_labels": json.dumps(
            application_status_labels
        ),
        "application_status_data": json.dumps(
            application_status_data
        ),

        "scholarship_labels": json.dumps(scholarship_labels),
        "scholarship_data": json.dumps(scholarship_data),
    })

# --------------------------------------------------
# ADMIN APPLICATION MANAGEMENT
# --------------------------------------------------


@staff_member_required
def admin_applications(request):

    # Display all applications, including rejected ones.
    applications = (
        ApplRecord.objects
        .all()
        .select_related("student", "scholarship")
        .prefetch_related("documents")
        .order_by("-applied_at")
    )

    student_search = request.GET.get("student", "").strip()
    scholarship_search = request.GET.get("scholarship", "").strip()
    status_filter = request.GET.get("status", "").strip()

    if student_search:
        applications = applications.filter(
            student__full_name__icontains=student_search
        )

    if scholarship_search:
        applications = applications.filter(
            scholarship__name__icontains=scholarship_search
        )

    if status_filter in {"Pending", "Approved", "Rejected"}:
        applications = applications.filter(status=status_filter)

    paginator = Paginator(applications, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "admin/applications.html", {
        "applications": page_obj,
        "page_obj": page_obj,
        "student_search": student_search,
        "scholarship_search": scholarship_search,
        "status_filter": status_filter,
        "status_choices": ApplRecord.STATUS_CHOICES,
    })


# --------------------------------------------------
# ADMIN REVIEW APPLICATION
# --------------------------------------------------

@staff_member_required
def review_application(request, application_id):

    application = get_object_or_404(
        ApplRecord,
        id=application_id
    )

    if request.method == "POST":

        new_status = request.POST.get("status")
        remarks = request.POST.get("remarks", "").strip()

        if new_status not in [
            "Approved",
            "Rejected",
            "Pending"
        ]:
            messages.error(
                request,
                "Invalid application status."
            )

            return redirect("admin_applications")

        if new_status == "Rejected":
            application.status = "Rejected"
            application.remarks = remarks
            application.save(update_fields=["status", "remarks", "updated_at"])

            messages.success(
                request,
                "Application rejected. The record and documents have been retained."
        )

            return redirect("admin_applications")

        application.status = new_status
        application.remarks = remarks
        application.save()

        messages.success(
            request,
            "Application reviewed successfully."
        )

        return redirect("admin_applications")

    return render(request, "admin/review_application.html", {
        "application": application
    })
# --------------------------------------------------
# ADMIN CSV EXPORT
# --------------------------------------------------

@staff_member_required
def export_applications_csv(request):

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        'attachment; filename="scholarship_applications.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        "Application ID",
        "Student",
        "Scholarship",
        "Applied On",
        "Status",
        "Remarks"
    ])

    applications = (
        ApplRecord.objects
        .select_related("student", "scholarship")
        .order_by("-applied_at")
    )

    for application in applications:
        writer.writerow([
            application.id,
            application.student.full_name,
            application.scholarship.name,
            application.applied_at.strftime("%d-%m-%Y"),
            application.status,
            application.remarks
        ])

    return response


# --------------------------------------------------
# ADMIN PROFILE
# --------------------------------------------------

@login_required
def admin_profile(request):

    if not request.user.is_staff and not request.user.is_superuser:
        return redirect("student_profile")

    return render(request, "admin/profile.html")
# --------------------------------------------------
# ADMIN EDIT SCHOLARSHIP (AJAX)
# --------------------------------------------------

@staff_member_required
def edit_scholarship(request, scholarship_id):
    scholarship = get_object_or_404(SchScheme, id=scholarship_id)

    if request.method == "POST":
        form = ScholarshipForm(
            request.POST,
            instance=scholarship
        )

        if form.is_valid():
            form.save()

            return JsonResponse({
                "success": True,
                "message": "Scholarship updated successfully."
            })

        return JsonResponse({
            "success": False,
            "errors": form.errors.get_json_data()
        }, status=400)

    form = ScholarshipForm(instance=scholarship)

    return render(request, "admin/edit_scholarship.html", {
        "form": form,
        "scholarship": scholarship
    })


# --------------------------------------------------
# ADMIN DELETE SCHOLARSHIP (AJAX)
# --------------------------------------------------

@staff_member_required
def delete_scholarship(request, scholarship_id):
    scholarship = get_object_or_404(SchScheme, id=scholarship_id)

    if request.method == "POST":
        scholarship_name = scholarship.name
        scholarship.delete()

        return JsonResponse({
            "success": True,
            "message": f'"{scholarship_name}" was deleted successfully.'
        })

    return render(request, "admin/del_scholarships.html", {        "scholarship": scholarship
    })
