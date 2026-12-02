from django.db import models
from django.contrib.auth.models import User


class StdProfile(models.Model):

    EDUCATION_LEVELS = [
        ("Diploma", "Diploma"),
        ("Bachelor's", "Bachelor's"),
        ("Master's", "Master's"),
        ("Doctorate", "Doctorate"),
        ("Other", "Other"),
    ]

    EDUCATION_STATUSES = [
        ("Pursuing", "Currently Pursuing"),
        ("Completed", "Completed"),
    ]

    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]

    CATEGORY_CHOICES = [
        ("General", "General"),
        ("OBC", "OBC"),
        ("SC", "SC"),
        ("ST", "ST"),
        ("EWS", "EWS"),
    ]

    YEAR_CHOICES = [
        ("Final", "Final"),
        ("1", "1"),
        ("2", "2"),
        ("3", "3"),
        ("4", "4"),
        ("Other", "Other"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )

    # --------------------------------------------------
    # PERSONAL INFORMATION
    # --------------------------------------------------

    full_name = models.CharField(max_length=150)

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=20,
        choices=GENDER_CHOICES
    )

    phone = models.CharField(max_length=15)

    address = models.TextField()

    state = models.CharField(max_length=100)

    # --------------------------------------------------
    # CURRENT EDUCATIONAL INFORMATION
    # --------------------------------------------------

    education_level = models.CharField(
        max_length=50,
        choices=EDUCATION_LEVELS,
        default="Bachelor's"
    )

    education_status = models.CharField(
        max_length=20,
        choices=EDUCATION_STATUSES,
        default="Pursuing"
    )

    course = models.CharField(
        max_length=150,
        verbose_name="Current / Most Recent Course"
    )

    institution = models.CharField(max_length=200)

    current_year = models.CharField(
        max_length=10,
        choices=YEAR_CHOICES,
        default="1"
    )

    # --------------------------------------------------
    # ACADEMIC QUALIFICATIONS
    # --------------------------------------------------

    # 10th Standard

    tenth_grade = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="10th Standard Grade / Percentage / CGPA"
    )

    tenth_marks_card = models.FileField(
        upload_to="marks_cards/10th/",
        blank=True,
        null=True,
        verbose_name="10th Standard Marks Card"
    )

    # 12th Standard

    twelfth_grade = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="12th Standard Grade / Percentage / CGPA"
    )

    twelfth_marks_card = models.FileField(
        upload_to="marks_cards/12th/",
        blank=True,
        null=True,
        verbose_name="12th Standard Marks Card"
    )

    # Bachelor's Degree

    bachelors_grade = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Bachelor's Degree Grade / Percentage / CGPA"
    )

    bachelors_marks_card = models.FileField(
        upload_to="marks_cards/bachelors/",
        blank=True,
        null=True,
        verbose_name="Bachelor's Degree Marks Card"
    )

    identity_proof = models.FileField(
        upload_to="identity_proofs/",
        blank=True,
        null=True,
        verbose_name="General Identity Proof (Aadhaar / Passport / Student ID)"
    )

    # Master's Degree

    masters_grade = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Master's Degree Grade / Percentage / CGPA"
    )

    masters_marks_card = models.FileField(
        upload_to="marks_cards/masters/",
        blank=True,
        null=True,
        verbose_name="Master's Degree Marks Card"
    )

    # --------------------------------------------------
    # SCHOLARSHIP ELIGIBILITY
    # Bachelor's grade is used for minimum-percentage checks.
    # --------------------------------------------------

    # --------------------------------------------------
    # FINANCIAL INFORMATION
    # Income is entered in Lakhs Per Annum (LPA)
    # Example: 3.50 represents ₹3,50,000
    # --------------------------------------------------

    annual_family_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Annual Family Income (in LPA)"
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


# ==================================================
# SCHOLARSHIP SCHEME
# ==================================================

class SchScheme(models.Model):

    name = models.CharField(max_length=200)

    description = models.TextField()

    minimum_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    maximum_family_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Maximum Family Income (in LPA)"
    )

    eligible_category = models.CharField(max_length=50)

    eligible_course = models.CharField(max_length=150)

    deadline = models.DateField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    SCHOLARSHIP_LEVEL_CHOICES = [
        ("BACHELORS", "Bachelor's"),
        ("MASTERS", "Master's"),
    ]

    scholarship_level = models.CharField(
        max_length=20,
        choices=SCHOLARSHIP_LEVEL_CHOICES,
        default="BACHELORS"
    )
    DOCUMENT_TYPE_CHOICES = [
        ("BACHELORS_MARKS_CARD", "Bachelor's Marks Card"),
        ("MASTERS_MARKS_CARD", "Master's Marks Card"),
        ("MASTERS_ADMISSION_PROOF", "Master's Course Admission Proof or Student ID Card"),
        ("ID_PROOF", "General Identity Proof"),
    ]

    def __str__(self):
        return self.name


# ==================================================
# SCHOLARSHIP APPLICATION RECORD
# ==================================================

class ApplRecord(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    student = models.ForeignKey(
        StdProfile,
        on_delete=models.CASCADE,
        related_name="applications"
    )

    scholarship = models.ForeignKey(
        SchScheme,
        on_delete=models.CASCADE,
        related_name="applications"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    remarks = models.TextField(blank=True)

    applied_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)
    profile_snapshot = models.JSONField(
        default=dict,
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "scholarship"],
                condition=models.Q(status__in=["Pending", "Approved"]),
                name="unique_student_scholarship_application"
            )
        ]

        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.student.full_name} - {self.scholarship.name}"


# ==================================================
# APPLICATION DOCUMENTS
# ==================================================

class ApplDocument(models.Model):
    application = models.ForeignKey(
        ApplRecord,
        on_delete=models.CASCADE,
        related_name="documents"
    )
 
    DOCUMENT_TYPE_CHOICES = [
        ("BACHELORS_MARKS_CARD", "Bachelor's Marks Card"),
        ("MASTERS_MARKS_CARD", "Master's Marks Card"),
        (
            "MASTERS_ADMISSION_PROOF",
            "Course Admission Proof or Course ID Card"
        ),
        ("ID_PROOF", "General Identity Proof"),
    ]

    document_name = models.CharField(
        max_length=30,
        choices=DOCUMENT_TYPE_CHOICES
    )

    file = models.FileField(upload_to="documents/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document_name} - {self.application}"