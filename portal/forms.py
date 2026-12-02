
import os

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import StdProfile, ApplDocument, SchScheme


# ==================================================
# STUDENT REGISTRATION FORM
# ==================================================

class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2"
        ]


# ==================================================
# STUDENT PROFILE FORM
# ==================================================

class StdProfileForm(forms.ModelForm):

    date_of_birth = forms.DateField(
        input_formats=["%d/%m/%Y", "%Y-%m-%d"],
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "class": "form-control",
                "type": "text",
                "placeholder": "DD/MM/YYYY",
                "inputmode": "numeric",
            }
        )
    )

    class Meta:
        model = StdProfile

        fields = [
            "full_name",
            "date_of_birth",
            "gender",
            "phone",
            "identity_proof",
            "address",
            "state",
            "education_level",
            "education_status",
            "course",
            "institution",
            "current_year",
            "tenth_grade",
            "twelfth_grade",
            "bachelors_grade",
            "tenth_marks_card",
            "twelfth_marks_card",
            "bachelors_marks_card",
            "annual_family_income",
            "category",
        ]

        widgets = {
            "address": forms.Textarea(
                attrs={"rows": 3}
            ),

            "tenth_grade": forms.TextInput(
                attrs={
                    "placeholder": "e.g. 92%, 9.2 CGPA or A+"
                }
            ),

            "twelfth_grade": forms.TextInput(
                attrs={
                    "placeholder": "e.g. 90%, 9.0 CGPA or A+"
                }
            ),

            "bachelors_grade": forms.TextInput(
                attrs={
                    "placeholder": "Optional - e.g. 8.5 CGPA"
                }
            ),

            "tenth_marks_card": forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png"}),
            "twelfth_marks_card": forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png"}),
            "bachelors_marks_card": forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png"}),
            "identity_proof": forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png"}),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

        for name in [
            "gender",
            "education_level",
            "education_status",
            "category"
        ]:
            self.fields[name].widget.attrs["class"] = "form-select"

        for name in [
            "bachelors_grade",
            "tenth_grade",
            "twelfth_grade",
        ]:
            self.fields[name].required = False

        self.fields["identity_proof"].required = not bool(
            getattr(self.instance, "identity_proof", None)
        )


    def clean(self):
        cleaned_data = super().clean()
        allowed_extensions = {".pdf", ".jpg", ".jpeg", ".png"}
        for field_name in (
            "tenth_marks_card",
            "twelfth_marks_card",
            "bachelors_marks_card",
            "identity_proof",
        ):
            uploaded_file = cleaned_data.get(field_name)
            if uploaded_file and hasattr(uploaded_file, "size"):
                extension = os.path.splitext(uploaded_file.name)[1].lower()
                if extension not in allowed_extensions:
                    self.add_error(field_name, "Only PDF, JPG, JPEG and PNG files are allowed.")
                elif uploaded_file.size > 5 * 1024 * 1024:
                    self.add_error(field_name, "File size must not exceed 5 MB.")

        return cleaned_data


# ==================================================
# APPLICATION DOCUMENT FORM
# ==================================================

class ApplDocumentForm(forms.ModelForm):

    class Meta:
        model = ApplDocument

        fields = [
            "document_name",
            "file"
        ]

        widgets = {
            "document_name": forms.Select(
                attrs={"class": "form-select"}
            ),

            "file": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }

    def clean_file(self):

        uploaded_file = self.cleaned_data.get("file")

        if uploaded_file:

            extension = os.path.splitext(
                uploaded_file.name
            )[1].lower()

            allowed_extensions = [
                ".pdf", ".jpg", ".jpeg", ".png"
            ]

            if extension not in allowed_extensions:
                raise forms.ValidationError(
                    "Only PDF, JPG, JPEG and PNG files are allowed."
                )

            if uploaded_file.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "File size must not exceed 5 MB."
                )

        return uploaded_file


# ==================================================
# ADMIN SCHOLARSHIP CREATION FORM
# ==================================================


class ScholarshipForm(forms.ModelForm):

    CATEGORY_CHOICES = [
        ("General", "General"),
        ("OBC", "OBC"),
        ("SC", "SC"),
        ("ST", "ST"),
        ("EWS", "EWS"),
    ]

    COURSE_CHOICES = [
        ("", "Select Eligible Course"),

        # Bachelor's degrees
        ("Bachelor of Arts (B.A.)", "Bachelor of Arts (B.A.)"),
        ("Bachelor of Commerce (B.Com.)", "Bachelor of Commerce (B.Com.)"),
        ("Bachelor of Science (B.Sc.)", "Bachelor of Science (B.Sc.)"),
        ("Bachelor of Computer Applications (BCA)", "Bachelor of Computer Applications (BCA)"),
        ("Bachelor of Business Administration (BBA)", "Bachelor of Business Administration (BBA)"),
        ("Bachelor of Technology (B.Tech.)", "Bachelor of Technology (B.Tech.)"),
        ("Bachelor of Engineering (B.E.)", "Bachelor of Engineering (B.E.)"),
        ("Bachelor of Pharmacy (B.Pharm.)", "Bachelor of Pharmacy (B.Pharm.)"),
        ("Bachelor of Architecture (B.Arch.)", "Bachelor of Architecture (B.Arch.)"),
        ("Bachelor of Design (B.Des.)", "Bachelor of Design (B.Des.)"),
        ("Bachelor of Education (B.Ed.)", "Bachelor of Education (B.Ed.)"),
        ("Bachelor of Law (LLB)", "Bachelor of Law (LLB)"),
        ("Bachelor of Fine Arts (BFA)", "Bachelor of Fine Arts (BFA)"),
        ("Bachelor of Social Work (BSW)", "Bachelor of Social Work (BSW)"),
        ("Bachelor of Computer Science", "Bachelor of Computer Science"),
        ("Bachelor of Vocational Studies (B.Voc.)", "Bachelor of Vocational Studies (B.Voc.)"),
        ("Bachelor of Hotel Management (BHM)", "Bachelor of Hotel Management (BHM)"),
        ("Bachelor of Dental Surgery (BDS)", "Bachelor of Dental Surgery (BDS)"),
        ("Bachelor of Medicine (MBBS)", "Bachelor of Medicine (MBBS)"),
        ("Bachelor of Physiotherapy (BPT)", "Bachelor of Physiotherapy (BPT)"),
        ("Bachelor of Nursing (B.Sc. Nursing)", "Bachelor of Nursing (B.Sc. Nursing)"),
        ("Bachelor of Computer Science and Engineering", "Bachelor of Computer Science and Engineering"),
        ("Bachelor of Statistics", "Bachelor of Statistics"),
        ("Bachelor of Mathematics", "Bachelor of Mathematics"),

        # Master's degrees
        ("Master of Arts (M.A.)", "Master of Arts (M.A.)"),
        ("Master of Commerce (M.Com.)", "Master of Commerce (M.Com.)"),
        ("Master of Science (M.Sc.)", "Master of Science (M.Sc.)"),
        ("Master of Computer Applications (MCA)", "Master of Computer Applications (MCA)"),
        ("Master of Business Administration (MBA)", "Master of Business Administration (MBA)"),
        ("Master of Technology (M.Tech.)", "Master of Technology (M.Tech.)"),
        ("Master of Engineering (M.E.)", "Master of Engineering (M.E.)"),
        ("Master of Social Work (MSW)", "Master of Social Work (MSW)"),

        ("Other", "Other"),
    ]

    eligible_category = forms.ChoiceField(
        choices=[("", "Select Category")] + CATEGORY_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Eligible Category"
    )

    eligible_course = forms.ChoiceField(
        choices=COURSE_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Eligible Course"
    )

    deadline = forms.DateField(
        input_formats=["%d/%m/%Y", "%Y-%m-%d"],
        widget=forms.DateInput(
            format="%d/%m/%Y",
            attrs={
                "class": "form-control",
                "type": "text",
                "placeholder": "DD/MM/YYYY",
                "inputmode": "numeric",
            }
        )
    )

    class Meta:
        model = SchScheme

        fields = [
            "name",
            "description",
            "minimum_percentage",
            "scholarship_level",
            "maximum_family_income",
            "eligible_category",
            "eligible_course",
            "deadline",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control"}
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4
                }
            ),

            "minimum_percentage": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01"
                }
            ),

            "maximum_family_income": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01"
                }
            ),

            "is_active": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),

            "scholarship_level": forms.Select(
                attrs={"class": "form-select"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Preserve an existing course value when editing a scholarship,
        # even if it is not in the predefined dropdown.
        existing_course = getattr(self.instance, "eligible_course", "")

        existing_values = [
            value for value, label in self.fields["eligible_course"].choices
        ]

        if existing_course and existing_course not in existing_values:
            self.fields["eligible_course"].choices += [
                (existing_course, existing_course)
            ]

# ==================================================
# SCHOLARSHIP APPLICATION FORM
# ==================================================


class SchApplForm(forms.Form):
    """
    Every scholarship applicant must upload course admission proof
    or a course ID card.
    """

    masters_admission_proof = forms.FileField(
        label="Course Admission Proof or Course ID Card",
        required=True,
        widget=forms.ClearableFileInput(attrs={
            "class": "form-control",
            "accept": ".pdf,.jpg,.jpeg,.png",
        }),
    )

    def __init__(self, *args, scholarship_level=None, **kwargs):
        # Accept scholarship_level for compatibility with existing views.
        # Do not remove the upload field for any scholarship level.
        super().__init__(*args, **kwargs)

    @staticmethod
    def validate_upload(uploaded_file):
        allowed_extensions = {
            ".pdf", ".jpg", ".jpeg", ".png"
        }

        extension = os.path.splitext(uploaded_file.name)[1].lower()

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                "Only PDF, JPG, JPEG and PNG files are allowed."
            )

        if uploaded_file.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "File size must not exceed 5 MB."
            )

        return uploaded_file

    def clean_masters_admission_proof(self):
        uploaded_file = self.cleaned_data.get(
            "masters_admission_proof"
        )

        if uploaded_file:
            return self.validate_upload(uploaded_file)

        return uploaded_file
