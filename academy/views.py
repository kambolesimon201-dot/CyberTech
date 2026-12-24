import logging
import smtplib

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.db.models import Count, Max
from django.db.utils import DatabaseError
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ContactMessageForm, PersonalNotesForm, SignUpForm
from .models import (
    ContactMessage,
    Course,
    Enrollment,
    Lesson,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
)


logger = logging.getLogger(__name__)


def health(request):
    try:
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        logger.exception("Database health check failed")
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})


def home(request):
    return render(request, "index.html")


def services(request):
    enrolled_course_ids = set()
    if request.user.is_authenticated:
        enrolled_course_ids = set(
            Enrollment.objects.filter(user=request.user).values_list("course_id", flat=True)
        )
    return render(
        request,
        "academy/services.html",
        {
            "courses": Course.objects.filter(is_listed=True),
            "enrolled_course_ids": enrolled_course_ids,
        },
    )


def contact(request):
    form = ContactMessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        contact_message = form.save()
        if settings.CONTACT_EMAIL:
            subject = "New Cyber Tech contact message"
            body = (
                f"Name: {contact_message.first_name} {contact_message.last_name}\n"
                f"Email: {contact_message.email}\n"
                f"Phone: {contact_message.phone or 'Not provided'}\n\n"
                f"Message:\n{contact_message.message}"
            )
            try:
                sent_count = send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL,
                    [settings.CONTACT_EMAIL],
                    fail_silently=False,
                )
            except (OSError, smtplib.SMTPException):
                logger.exception("Could not send contact enquiry notification")
            else:
                if not sent_count:
                    logger.error("Email backend did not send contact enquiry notification")
        messages.success(request, "Thank you. Your message has been received.")
        return redirect("contact")
    return render(request, "academy/contact.html", {"form": form})


def _send_enrollment_email(enrollment):
    course = enrollment.course
    subject = f"You're enrolled in {course.title} | Cyber Tech"
    body = (
        f"Hi {enrollment.name},\n\n"
        f"You're enrolled in {course.title} at Cyber Tech — WHERE IDEAS MEET SKILLS.\n\n"
        f"Level: {course.level}\n"
        f"Duration: {course.duration}\n\n"
        "Your lessons, course notes, and private study notes are ready here:\n"
        f"{settings.PUBLIC_SITE_URL}{reverse('course-detail', args=[course.pk])}\n\n"
        "Keep learning,\n"
        "Cyber Tech"
    )
    try:
        sent_count = send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [enrollment.email],
            fail_silently=False,
        )
    except (OSError, smtplib.SMTPException):
        logger.exception(
            "Could not send enrollment confirmation for course %s to %s",
            course.pk,
            enrollment.email,
        )
        return

    if sent_count and settings.EMAIL_BACKEND.endswith("console.EmailBackend"):
        logger.warning(
            "Enrollment email for course %s was written to the development console, "
            "not delivered to %s",
            course.pk,
            enrollment.email,
        )
    elif not sent_count:
        logger.error(
            "Email backend did not send enrollment confirmation for course %s to %s",
            course.pk,
            enrollment.email,
        )


def _enroll_user(user, course):
    email = user.email.strip().lower()
    if not email:
        raise ValueError("Add an email address to your account before enrolling.")
    name = user.get_full_name().strip() or user.get_username()

    try:
        with transaction.atomic():
            enrollment = Enrollment.objects.select_for_update().filter(
                course=course,
                email__iexact=email,
            ).first()
            if enrollment is None:
                enrollment, created = Enrollment.objects.get_or_create(
                    course=course,
                    email=email,
                    defaults={"name": name, "user": user},
                )
            else:
                created = False
    except IntegrityError:
        enrollment = Enrollment.objects.get(course=course, email__iexact=email)
        created = False

    if enrollment.user_id is not None and enrollment.user_id != user.pk:
        raise ValueError("This enrollment is linked to a different account. Contact support for help.")

    if enrollment.user_id is None:
        enrollment.user = user
        enrollment.save(update_fields=["user"])

    if created:
        _send_enrollment_email(enrollment)
    return enrollment


def signup(request):
    if request.user.is_authenticated:
        return redirect("my-learning")

    course_id = request.POST.get("course_id") or request.GET.get("course", "")
    course = (
        Course.objects.filter(pk=course_id, is_listed=True).first()
        if course_id.isdigit()
        else None
    )
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        if course:
            try:
                _enroll_user(user, course)
            except ValueError as error:
                messages.error(request, str(error))
        return redirect("home")

    return render(request, "academy/signup.html", {"form": form, "course": course})


def signin(request):
    if request.user.is_authenticated:
        return redirect("my-learning")

    next_url = request.POST.get("next") or request.GET.get("next", "")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect("my-learning")
        messages.error(request, "Those sign-in details don't match an account. Try again.")

    return render(request, "academy/signin.html", {"next": next_url})


@login_required
def signout(request):
    if request.method != "POST":
        return redirect("home")
    logout(request)
    return redirect("signin")


@login_required
def my_learning(request):
    enrollments = list(
        Enrollment.objects.filter(user=request.user)
        .select_related("course")
        .order_by("-created_at")
    )
    course_ids = [enrollment.course_id for enrollment in enrollments]
    lessons_by_course = {}
    for course_id, lesson_id in Lesson.objects.filter(
        course_id__in=course_ids
    ).values_list("course_id", "id"):
        lessons_by_course.setdefault(course_id, []).append(lesson_id)
    completed_counts = dict(
        LessonProgress.objects.filter(
            user=request.user,
            is_completed=True,
            lesson__course_id__in=course_ids,
        )
        .values_list("lesson__course_id")
        .annotate(count=Count("id"))
    )
    quiz_lesson_ids = set(
        QuizQuestion.objects.filter(lesson__course_id__in=course_ids)
        .values_list("lesson_id", flat=True)
        .distinct()
    )
    best_scores = dict(
        QuizAttempt.objects.filter(
            user=request.user,
            lesson__course_id__in=course_ids,
        )
        .values_list("lesson_id")
        .annotate(best_score=Max("score"))
    )
    for enrollment in enrollments:
        course_lessons = lessons_by_course.get(enrollment.course_id, [])
        enrollment.lesson_count = len(course_lessons)
        enrollment.completed_count = completed_counts.get(enrollment.course_id, 0)
        course_quiz_ids = quiz_lesson_ids.intersection(course_lessons)
        enrollment.quiz_count = len(course_quiz_ids)
        enrollment.passed_quiz_count = sum(
            best_scores.get(lesson_id, 0) >= 70 for lesson_id in course_quiz_ids
        )
        total_milestones = enrollment.lesson_count + enrollment.quiz_count
        enrollment.progress_percent = round(
            (enrollment.completed_count + enrollment.passed_quiz_count)
            / total_milestones
            * 100
        ) if total_milestones else 0
    return render(request, "academy/my_learning.html", {"enrollments": enrollments})


def _course_progress(user, course):
    lesson_ids = list(course.lessons.values_list("id", flat=True))
    return set(
        LessonProgress.objects.filter(
            user=user,
            lesson_id__in=lesson_ids,
            is_completed=True,
        ).values_list("lesson_id", flat=True)
    )


def enroll(request):
    if request.method != "POST":
        return redirect("home")
    if not request.user.is_authenticated:
        course_id = request.POST.get("course_id", "")
        signup_url = reverse("signup")
        if course_id.isdigit():
            return redirect(f"{signup_url}?course={course_id}")
        return redirect(signup_url)

    course = get_object_or_404(
        Course, pk=request.POST.get("course_id"), is_listed=True
    )
    try:
        _enroll_user(request.user, course)
    except ValueError as error:
        messages.error(request, str(error))
        return redirect("home")
    return redirect("course-detail", pk=course.pk)


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not Enrollment.objects.filter(course=course, user=request.user).exists():
        messages.info(request, "Enroll in this course to unlock its lessons and notes.")
        return redirect("home")

    lessons = list(course.lessons.all())
    completed_ids = _course_progress(request.user, course)
    best_scores = dict(
        QuizAttempt.objects.filter(user=request.user, lesson__course=course)
        .values_list("lesson_id")
        .annotate(best_score=Max("score"))
    )
    quiz_lesson_ids = set(
        QuizQuestion.objects.filter(lesson__course=course)
        .values_list("lesson_id", flat=True)
        .distinct()
    )
    passed_quiz_ids = {
        lesson_id for lesson_id, score in best_scores.items() if score >= 70
    }
    for lesson in lessons:
        lesson.is_completed = lesson.pk in completed_ids
        lesson.best_quiz_score = best_scores.get(lesson.pk)
        lesson.quiz_passed = lesson.pk in passed_quiz_ids
    modules = list(course.modules.all())
    for module in modules:
        module.lesson_list = [lesson for lesson in lessons if lesson.module_id == module.pk]
        module.outcome_list = module.learning_outcomes.splitlines()
    completion_milestones = len(lessons) + len(quiz_lesson_ids)
    completed_milestones = len(completed_ids) + len(
        passed_quiz_ids.intersection(quiz_lesson_ids)
    )
    return render(
        request,
        "academy/course_detail.html",
        {
            "course": course,
            "lessons": lessons,
            "modules": modules,
            "completed_ids": completed_ids,
            "completed_count": len(completed_ids),
            "quiz_count": len(quiz_lesson_ids),
            "passed_quiz_count": len(passed_quiz_ids.intersection(quiz_lesson_ids)),
            "progress_percent": round(
                completed_milestones / completion_milestones * 100
            ) if completion_milestones else 0,
        },
    )


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("course"), pk=pk)
    course = lesson.course
    if not Enrollment.objects.filter(course=course, user=request.user).exists():
        return HttpResponseForbidden("Enroll in this course before opening its lessons.")

    progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    notes_form = PersonalNotesForm(instance=progress)
    quiz_questions = list(lesson.quiz_questions.all())
    quiz_error = ""
    submitted_answers = {}
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_notes":
            notes_form = PersonalNotesForm(request.POST, instance=progress)
            if notes_form.is_valid():
                notes_form.save()
                messages.success(request, "Your private lesson notes have been saved.")
                return redirect("lesson-detail", pk=lesson.pk)
        elif action == "toggle_complete":
            progress.is_completed = request.POST.get("is_completed") == "true"
            progress.save(update_fields=["is_completed", "updated_at"])
            return redirect("lesson-detail", pk=lesson.pk)
        elif action == "submit_quiz":
            submitted_answers = {
                str(question.pk): request.POST.get(f"question_{question.pk}", "")
                for question in quiz_questions
            }
            if not quiz_questions:
                quiz_error = "This lesson's quiz is not available yet."
            elif any(answer not in {"A", "B", "C", "D"} for answer in submitted_answers.values()):
                quiz_error = "Answer every question before submitting the quiz."
            else:
                correct_count = sum(
                    submitted_answers[str(question.pk)] == question.correct_answer
                    for question in quiz_questions
                )
                score = round(correct_count * 100 / len(quiz_questions))
                attempt = QuizAttempt.objects.create(
                    user=request.user,
                    lesson=lesson,
                    score=score,
                    correct_count=correct_count,
                    total_questions=len(quiz_questions),
                    submitted_answers=submitted_answers,
                )
                return redirect(f"{reverse('lesson-detail', args=[lesson.pk])}?attempt={attempt.pk}")
        else:
            return HttpResponseForbidden("Unsupported lesson action.")

    lessons = list(course.lessons.all())
    lesson_index = lessons.index(lesson)
    completed_ids = _course_progress(request.user, course)
    attempt_id = request.GET.get("attempt", "")
    quiz_attempt = None
    if attempt_id.isdigit():
        quiz_attempt = QuizAttempt.objects.filter(
            pk=attempt_id,
            user=request.user,
            lesson=lesson,
        ).first()
    attempts = list(
        QuizAttempt.objects.filter(user=request.user, lesson=lesson)[:5]
    )
    best_quiz_score = QuizAttempt.objects.filter(
        user=request.user,
        lesson=lesson,
    ).aggregate(best_score=Max("score"))["best_score"]
    if quiz_attempt is None and attempts:
        quiz_attempt = attempts[0]
    answer_labels = {
        "A": "option_a",
        "B": "option_b",
        "C": "option_c",
        "D": "option_d",
    }
    for question in quiz_questions:
        question.answer_options = [
            (answer, getattr(question, field_name))
            for answer, field_name in answer_labels.items()
        ]
        question.selected_answer = submitted_answers.get(str(question.pk), "")
    quiz_results = []
    if quiz_attempt:
        for question in quiz_questions:
            selected = quiz_attempt.submitted_answers.get(str(question.pk), "")
            correct_text = getattr(question, answer_labels[question.correct_answer])
            selected_text = (
                getattr(question, answer_labels[selected]) if selected in answer_labels else ""
            )
            quiz_results.append(
                {
                    "question": question,
                    "selected": selected,
                    "is_correct": selected == question.correct_answer,
                    "correct_answer": question.correct_answer,
                    "correct_text": correct_text,
                    "selected_text": selected_text,
                }
            )
    lesson_video_url = lesson.video_embed_url
    if not lesson_video_url and lesson.order == 1:
        lesson_video_url = course.video_embed_url
    return render(
        request,
        "academy/lesson_detail.html",
        {
            "course": course,
            "lesson": lesson,
            "lesson_video_url": lesson_video_url,
            "lesson_objectives": lesson.learning_objectives.splitlines(),
            "notes_form": notes_form,
            "completed_ids": completed_ids,
            "quiz_questions": quiz_questions,
            "quiz_error": quiz_error,
            "submitted_answers": submitted_answers,
            "quiz_attempt": quiz_attempt,
            "quiz_results": quiz_results,
            "quiz_attempts": attempts,
            "best_quiz_score": best_quiz_score,
            "previous_lesson": lessons[lesson_index - 1] if lesson_index else None,
            "next_lesson": lessons[lesson_index + 1] if lesson_index + 1 < len(lessons) else None,
        },
    )
