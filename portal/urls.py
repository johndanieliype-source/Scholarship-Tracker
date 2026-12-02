
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # General pages
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),

    # Authentication
    path(
        "login/",
        views.RoleBasedLoginView.as_view(),
        name="login"
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # Student profile
    path(
        "profile/",
        views.student_profile,
        name="student_profile"
    ),

    # Admin profile
    path(
        "staff/profile/",
        views.admin_profile,
        name="admin_profile"
    ),

    # Scholarships
    path(
        "scholarships/",
        views.scholarship_list,
        name="scholarship_list"
    ),
    path(
        "scholarships/<int:scholarship_id>/",
        views.scholarship_detail,
        name="scholarship_detail"
    ),
    path(
        "scholarships/<int:scholarship_id>/check-eligibility/",
        views.check_scholarship_eligibility,
        name="check_scholarship_eligibility"
    ),
    path(
        "scholarships/<int:scholarship_id>/apply/",
        views.apply,
        name="apply"
    ),

    # Student applications
    path(
        "applications/",
        views.my_applications,
        name="my_applications"
    ),
    path(
        "applications/<int:application_id>/documents/upload/",
        views.upload_document,
        name="upload_document"
    ),

    # Admin dashboard and application management
    path(
        "staff/dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),
    path(
        "staff/scholarships/add/", 
        views.add_scholarship, 
        name="add_scholarship"
    ),
    path(
        "staff/applications/",
        views.admin_applications,
        name="admin_applications"
    ),
    path(
        "staff/applications/export/",
        views.export_applications_csv,
        name="export_applications_csv"
    ),
    path(
        "staff/applications/<int:application_id>/review/",
        views.review_application,
        name="review_application"
    ),
    path(
        "staff/scholarships/<int:scholarship_id>/edit/",
        views.edit_scholarship,
        name="edit_scholarship"
    ),
    path(
        "staff/scholarships/<int:scholarship_id>/delete/",
        views.delete_scholarship,
        name="del_scholarship"
    ),
]
