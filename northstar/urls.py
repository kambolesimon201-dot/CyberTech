from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from academy import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("enroll/", views.enroll, name="enroll"),
    path("signup/", views.signup, name="signup"),
    path("signin/", views.signin, name="signin"),
    path("signout/", views.signout, name="signout"),
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="academy/password_reset_form.html",
            email_template_name="academy/password_reset_email.txt",
            subject_template_name="academy/password_reset_subject.txt",
            success_url=reverse_lazy("password-reset-done"),
        ),
        name="password-reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="academy/password_reset_done.html"
        ),
        name="password-reset-done",
    ),
    path(
        "password-reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="academy/password_reset_confirm.html",
            success_url=reverse_lazy("password-reset-complete"),
        ),
        name="password-reset-confirm",
    ),
    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="academy/password_reset_complete.html"
        ),
        name="password-reset-complete",
    ),
    path("my-learning/", views.my_learning, name="my-learning"),
    path("courses/<int:pk>/", views.course_detail, name="course-detail"),
    path("lessons/<int:pk>/", views.lesson_detail, name="lesson-detail"),
    path("health/", views.health, name="health"),
]
