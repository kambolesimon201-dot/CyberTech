import re
import smtplib
from html import escape
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.db.utils import OperationalError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import (
    Course,
    CourseModule,
    Enrollment,
    Lesson,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
    ContactMessage,
)


User = get_user_model()


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PUBLIC_SITE_URL="https://learn.cybertech.example",
    CONTACT_EMAIL="support@example.com",
)
class LearningAccountTests(TestCase):
    HOME_NAV_EXPLORE_LINK = '<a class="nav-link active" href="#courses">Explore courses</a>'
    LEARNER_NAV_EXPLORE_LINK = '<a class="nav-link" href="/#courses">Explore courses</a>'
    SERVICES_NAV_LINK = '<a class="nav-link" href="/services/">Services</a>'

    @classmethod
    def setUpTestData(cls):
        cls.course = Course.objects.create(
            title="Python Basics",
            category="Development",
            level="Beginner",
            duration="4 weeks",
            description="Learn Python fundamentals.",
            instructor="Alex",
            video_embed_url="https://www.youtube-nocookie.com/embed/rfscVS0vtbw",
        )
        cls.lesson = Lesson.objects.create(
            course=cls.course,
            title="Python foundations",
            summary="Write your first small program.",
            learning_objectives="Use a variable\nPrint a result",
            lesson_notes="Variables store values.\n\nUse clear names.",
            video_embed_url=cls.course.video_embed_url,
            order=1,
        )
        cls.user = User.objects.create_user(
            username="alex",
            email="alex@example.com",
            password="Secure-Learner-Password-913!",
        )

    def enroll_user(self, user=None):
        return Enrollment.objects.create(
            course=self.course,
            user=user or self.user,
            name=(user or self.user).username,
            email=(user or self.user).email,
        )

    def test_home_has_services_navigation_and_keeps_catalog_on_services_page(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Python Basics")
        self.assertContains(response, "WHERE IDEAS MEET SKILLS")
        self.assertContains(response, "Cyber Tech")
        self.assertNotContains(response, '<span class="brand-mark"')
        self.assertContains(response, reverse("services"))
        self.assertContains(response, reverse("contact"))
        self.assertContains(response, reverse("signup"))
        self.assertContains(response, reverse("signin"))
        self.assertContains(response, "tel:+260772421778")
        self.assertContains(response, "+260 763 517 825")
        self.assertNotContains(response, self.HOME_NAV_EXPLORE_LINK)

    def test_services_lists_course_images_and_keeps_symbol_fallback(self):
        course_images = {
            "Cloud Computing Basics": "images/courses/cloud-computing.jpg",
            "Data Analytics with Python": "images/courses/data-analytics.jpg",
            "Introduction to Artificial Intelligence": "images/courses/artificial-intelligence.webp",
            "Python for Everyone": "images/courses/python-development.jpg",
            "Cybersecurity Foundations": "images/courses/cybersecurity.jpg",
            "Web Development Fundamentals": "images/courses/web-development.jpg",
            "SQL & Database Design": "images/courses/sql-databases.png",
        }
        for title, image_path in course_images.items():
            Course.objects.create(
                title=title,
                category="Development",
                level="Beginner",
                duration="4 weeks",
                description=f"Learn {title}.",
                instructor="Alex",
                art_image=image_path,
            )
        Course.objects.create(
            title="Course without an image",
            category="Development",
            level="Beginner",
            duration="2 weeks",
            description="A fallback card.",
            instructor="Alex",
        )

        response = self.client.get(reverse("services"))

        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        cards = re.findall(
            r'(?s)<article class="course-card[^"]*".*?</article>',
            html,
        )
        for title, image_path in course_images.items():
            matching_card = next(
                (
                    card for card in cards
                    if f"<h2>{escape(title)}</h2>" in card
                    and f'/static/{image_path.rsplit(".", 1)[0]}' in card
                ),
                None,
            )
            self.assertIsNotNone(matching_card, f"Missing card for {title}")
            self.assertRegex(
                matching_card,
                rf'src="/static/{re.escape(image_path.rsplit(".", 1)[0])}(?:\.[a-f0-9]+)?\.{re.escape(image_path.rsplit(".", 1)[1])}"',
            )
            self.assertIn(
                f'alt="{escape(title, quote=True)} course image"',
                matching_card,
            )
        self.assertContains(
            response,
            '<span class="course-art-symbol" aria-hidden="true">✳</span>',
        )
        self.assertNotContains(response, "Product Design Essentials")

    def test_contact_form_saves_submission_and_notifies_configured_inbox(self):
        response = self.client.post(
            reverse("contact"),
            {
                "first_name": "Ari",
                "last_name": "Learner",
                "email": "ari@example.com",
                "phone": "+260 971 111 222",
                "message": "I would like to know more about the Python course.",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your message has been received.")
        message = ContactMessage.objects.get()
        self.assertEqual(message.first_name, "Ari")
        self.assertEqual(message.email, "ari@example.com")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["support@example.com"])
        self.assertIn("Python course", mail.outbox[0].body)

    def test_contact_form_rejects_invalid_email_without_saving(self):
        response = self.client.post(
            reverse("contact"),
            {
                "first_name": "Ari",
                "last_name": "Learner",
                "email": "not-an-email",
                "message": "Please contact me.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid email address.")
        self.assertFalse(ContactMessage.objects.exists())
        self.assertEqual(mail.outbox, [])

    def test_unlisted_course_cannot_be_enrolled_from_public_catalog(self):
        course = Course.objects.create(
            title="Product Design Essentials",
            category="Design",
            level="Beginner",
            duration="4 weeks",
            description="Learn product design.",
            instructor="Riley Morgan",
            is_listed=False,
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("enroll"), {"course_id": course.pk})

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Enrollment.objects.filter(course=course).exists())

    def test_signin_and_signup_pages_hide_explore_navigation_for_signed_out_visitors(self):
        for page in ("signin", "signup"):
            with self.subTest(page=page):
                response = self.client.get(reverse(page))

                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, self.LEARNER_NAV_EXPLORE_LINK)
                self.assertNotContains(response, self.SERVICES_NAV_LINK)
                self.assertContains(response, "tel:+260772421778")
                self.assertContains(response, "tel:+260763517825")

    def test_signup_with_course_enrolls_and_returns_to_home(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newlearner",
                "first_name": "New",
                "last_name": "Learner",
                "email": "newlearner@example.com",
                "password1": "Secure-Learner-Password-913!",
                "password2": "Secure-Learner-Password-913!",
                "course_id": self.course.pk,
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.redirect_chain,
            [(reverse("home"), 302)],
        )
        learner = User.objects.get(username="newlearner")
        self.assertEqual(learner.get_full_name(), "New Learner")
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertTrue(
            Enrollment.objects.filter(course=self.course, user=learner).exists()
        )
        self.assertContains(response, "My learning")
        self.assertContains(response, self.SERVICES_NAV_LINK)
        services_response = self.client.get(reverse("services"))
        self.assertContains(services_response, "Python Basics")
        self.assertContains(services_response, "Continue")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["newlearner@example.com"])
        self.assertIn("Python Basics", mail.outbox[0].subject)
        self.assertIn(
            f"https://learn.cybertech.example{reverse('course-detail', args=[self.course.pk])}",
            mail.outbox[0].body,
        )

    def test_signup_without_course_returns_to_home(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newlearner",
                "email": "newlearner@example.com",
                "password1": "Secure-Learner-Password-913!",
                "password2": "Secure-Learner-Password-913!",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain, [(reverse("home"), 302)])
        self.assertContains(response, self.SERVICES_NAV_LINK)

    def test_signup_rejects_duplicate_email_case_insensitively(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "seconduser",
                "email": "ALEX@example.com",
                "password1": "Secure-Learner-Password-913!",
                "password2": "Secure-Learner-Password-913!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertFalse(User.objects.filter(username="seconduser").exists())

    def test_signin_and_signout(self):
        response = self.client.post(
            reverse("signin"),
            {"username": "alex", "password": "Secure-Learner-Password-913!"},
            follow=True,
        )

        self.assertRedirects(response, reverse("my-learning"))
        self.assertContains(response, "My courses")
        self.assertContains(response, self.SERVICES_NAV_LINK)

        response = self.client.post(reverse("signout"), follow=True)

        self.assertRedirects(response, reverse("signin"))
        self.assertContains(response, "Sign in to Cyber Tech")
        self.assertContains(response, reverse("signup"))
        self.assertNotContains(response, self.LEARNER_NAV_EXPLORE_LINK)

        protected_response = self.client.get(reverse("my-learning"))
        self.assertRedirects(
            protected_response,
            f"{reverse('signin')}?next={reverse('my-learning')}",
        )

    def test_authenticated_enrollment_opens_course_and_email_is_not_duplicated(self):
        self.client.force_login(self.user)
        payload = {"course_id": self.course.pk}
        first_response = self.client.post(reverse("enroll"), payload)
        second_response = self.client.post(reverse("enroll"), payload)

        self.assertRedirects(
            first_response, reverse("course-detail", args=[self.course.pk])
        )
        self.assertRedirects(
            second_response, reverse("course-detail", args=[self.course.pk])
        )
        self.assertEqual(Enrollment.objects.filter(user=self.user).count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_existing_email_enrollment_is_linked_to_new_account(self):
        legacy_enrollment = Enrollment.objects.create(
            course=self.course,
            name="Alex",
            email="ALEX@example.com",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("enroll"),
            {"course_id": self.course.pk},
        )

        self.assertRedirects(
            response, reverse("course-detail", args=[self.course.pk])
        )
        legacy_enrollment.refresh_from_db()
        self.assertEqual(legacy_enrollment.user, self.user)
        self.assertEqual(Enrollment.objects.filter(course=self.course).count(), 1)
        self.assertEqual(len(mail.outbox), 0)

    def test_anonymous_enrollment_leads_to_course_specific_signup(self):
        response = self.client.post(reverse("enroll"), {"course_id": self.course.pk})

        self.assertRedirects(
            response,
            f"{reverse('signup')}?course={self.course.pk}",
        )

    def test_only_enrolled_learners_can_open_course_lessons(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("lesson-detail", args=[self.lesson.pk]))

        self.assertEqual(response.status_code, 403)

        self.enroll_user()
        response = self.client.get(reverse("lesson-detail", args=[self.lesson.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Complete lesson notes")
        self.assertContains(response, "Variables store values.")
        self.assertContains(response, "Your study notes")

    def test_personal_notes_are_saved_per_learner(self):
        self.client.force_login(self.user)
        self.enroll_user()

        response = self.client.post(
            reverse("lesson-detail", args=[self.lesson.pk]),
            {"action": "save_notes", "personal_notes": "Review variable naming."},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Review variable naming.")
        progress = LessonProgress.objects.get(user=self.user, lesson=self.lesson)
        self.assertEqual(progress.personal_notes, "Review variable naming.")
        self.assertFalse(progress.is_completed)

    def test_personal_notes_are_not_shared_between_learners(self):
        self.enroll_user()
        LessonProgress.objects.create(
            user=self.user,
            lesson=self.lesson,
            personal_notes="Alex private revision note",
        )
        other_user = User.objects.create_user(
            username="otherlearner",
            email="other@example.com",
            password="Secure-Learner-Password-913!",
        )
        self.enroll_user(other_user)
        self.client.force_login(other_user)

        response = self.client.get(reverse("lesson-detail", args=[self.lesson.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Alex private revision note")
        self.assertEqual(
            LessonProgress.objects.get(user=self.user, lesson=self.lesson).personal_notes,
            "Alex private revision note",
        )

    def test_lesson_completion_updates_course_and_dashboard_progress(self):
        self.client.force_login(self.user)
        self.enroll_user()

        response = self.client.post(
            reverse("lesson-detail", args=[self.lesson.pk]),
            {"action": "toggle_complete", "is_completed": "true"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            LessonProgress.objects.get(user=self.user, lesson=self.lesson).is_completed
        )
        self.assertContains(response, "Mark as not complete")
        dashboard = self.client.get(reverse("my-learning"))
        self.assertContains(dashboard, "100%")

    @patch("academy.views.send_mail", side_effect=smtplib.SMTPException("mail server unavailable"))
    def test_email_failure_does_not_block_course_access(self, send_mail_mock):
        self.client.force_login(self.user)
        with self.assertLogs("academy.views", level="ERROR"):
            response = self.client.post(
                reverse("enroll"),
                {"course_id": self.course.pk},
                follow=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python foundations")
        self.assertTrue(Enrollment.objects.filter(user=self.user, course=self.course).exists())
        send_mail_mock.assert_called_once()

    def test_email_is_required_for_enrollment(self):
        user_without_email = User.objects.create_user(
            username="noemail",
            password="Secure-Learner-Password-913!",
        )
        self.client.force_login(user_without_email)

        response = self.client.post(
            reverse("enroll"),
            {"course_id": self.course.pk},
            follow=True,
        )

        self.assertContains(response, "Add an email address to your account")
        self.assertFalse(Enrollment.objects.filter(user=user_without_email).exists())

    def test_learning_dashboard_requires_signin(self):
        response = self.client.get(reverse("my-learning"))

        self.assertRedirects(
            response,
            f"{reverse('signin')}?next={reverse('my-learning')}",
        )

    def test_password_reset_flow_sends_link_to_registered_account(self):
        response = self.client.post(
            reverse("password-reset"),
            {"email": self.user.email},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Check your email")
        self.assertEqual(len(mail.outbox), 1)
        reset_url = re.search(
            r"http://testserver(?P<path>/password-reset/[^/]+/[^/]+/)",
            mail.outbox[0].body,
        )
        self.assertIsNotNone(reset_url)

        response = self.client.get(reset_url.group("path"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a new password")
        response = self.client.post(
            response.wsgi_request.path,
            {
                "new_password1": "New-Secure-Learner-Password-913!",
                "new_password2": "New-Secure-Learner-Password-913!",
            },
            follow=True,
        )
        self.assertContains(response, "Password updated")
        self.assertTrue(
            self.client.login(
                username="alex",
                password="New-Secure-Learner-Password-913!",
            )
        )

    def test_database_health_endpoint(self):
        response = self.client.get(reverse("health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    @patch("django.db.backends.base.base.BaseDatabaseWrapper.cursor", side_effect=OperationalError("offline"))
    def test_database_health_endpoint_reports_unavailable_without_database_details(
        self, _cursor_mock
    ):
        with self.assertLogs("academy.views", level="ERROR"):
            response = self.client.get(reverse("health"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
        self.assertNotContains(response, "offline", status_code=503)


class CurriculumAndQuizTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_curriculum", stdout=StringIO())
        cls.user = User.objects.create_user(
            username="curriculumlearner",
            email="curriculum@example.com",
            password="Secure-Curriculum-Password-913!",
        )
        cls.course = Course.objects.get(title="Cybersecurity Foundations")
        cls.enrollment = Enrollment.objects.create(
            course=cls.course,
            user=cls.user,
            name=cls.user.username,
            email=cls.user.email,
        )

    def test_seed_creates_complete_outline_notes_and_quizzes_for_all_catalog_courses(self):
        self.assertEqual(Course.objects.count(), 8)
        self.assertEqual(Course.objects.filter(is_listed=True).count(), 7)
        self.assertEqual(CourseModule.objects.count(), 42)
        self.assertEqual(
            Lesson.objects.filter(course__is_listed=True).count(),
            42,
        )
        self.assertEqual(QuizQuestion.objects.count(), 168)
        expected_images = {
            "Cloud Computing Basics": "images/courses/cloud-computing.jpg",
            "Data Analytics with Python": "images/courses/data-analytics.jpg",
            "Introduction to Artificial Intelligence": "images/courses/artificial-intelligence.webp",
            "Python for Everyone": "images/courses/python-development.jpg",
            "Cybersecurity Foundations": "images/courses/cybersecurity.jpg",
            "Web Development Fundamentals": "images/courses/web-development.jpg",
            "SQL & Database Design": "images/courses/sql-databases.png",
        }
        self.assertFalse(Course.objects.get(title="Product Design Essentials").is_listed)
        for course in Course.objects.filter(is_listed=True):
            with self.subTest(course=course.title):
                if course.title in expected_images:
                    self.assertEqual(course.art_image, expected_images[course.title])
                self.assertEqual(course.modules.count(), 6)
                self.assertEqual(course.lessons.count(), 6)
                for lesson in course.lessons.all():
                    self.assertGreater(len(lesson.lesson_notes), 500)
                    self.assertIn("PRACTICE LAB", lesson.lesson_notes)
                    self.assertIn("PROFESSIONAL PRACTICE", lesson.lesson_notes)
                    self.assertEqual(lesson.quiz_questions.count(), 4)

    def test_rerunning_curriculum_seed_preserves_private_notes_and_progress(self):
        lesson = self.course.lessons.first()
        progress = LessonProgress.objects.create(
            user=self.user,
            lesson=lesson,
            is_completed=True,
            personal_notes="Keep this learner note.",
        )

        call_command("seed_curriculum", stdout=StringIO())

        progress.refresh_from_db()
        self.assertEqual(progress.personal_notes, "Keep this learner note.")
        self.assertTrue(progress.is_completed)
        self.assertEqual(self.course.lessons.count(), 6)
        self.assertEqual(lesson.quiz_questions.count(), 4)

    def test_quiz_requires_every_answer_and_retains_attempt_feedback(self):
        lesson = self.course.lessons.first()
        questions = list(lesson.quiz_questions.all())
        self.client.force_login(self.user)
        lesson_url = reverse("lesson-detail", args=[lesson.pk])

        incomplete = self.client.post(
            lesson_url,
            {"action": "submit_quiz", f"question_{questions[0].pk}": "A"},
        )
        self.assertEqual(incomplete.status_code, 200)
        self.assertContains(incomplete, "Answer every question")
        self.assertEqual(QuizAttempt.objects.count(), 0)

        failed_answers = {
            f"question_{question.pk}": (
                "B" if question.correct_answer == "A" else "A"
            )
            for question in questions
        }
        failed = self.client.post(
            lesson_url,
            {"action": "submit_quiz", **failed_answers},
            follow=True,
        )
        failed_attempt = QuizAttempt.objects.get()
        self.assertEqual(failed_attempt.score, 0)
        self.assertFalse(failed_attempt.passed)
        self.assertContains(failed, "Keep practicing and try again")
        self.assertContains(failed, "Correct answer:")

        passing_answers = {
            f"question_{question.pk}": question.correct_answer
            for question in questions
        }
        passed = self.client.post(
            lesson_url,
            {"action": "submit_quiz", **passing_answers},
            follow=True,
        )
        self.assertEqual(QuizAttempt.objects.count(), 2)
        self.assertContains(passed, "Knowledge check passed")
        self.assertContains(passed, "Best 100%")

        other_user = User.objects.create_user(
            username="quizobserver",
            email="quizobserver@example.com",
            password="Secure-Observer-Password-913!",
        )
        Enrollment.objects.create(
            course=self.course,
            user=other_user,
            name=other_user.username,
            email=other_user.email,
        )
        self.client.force_login(other_user)
        private_result = self.client.get(
            f"{lesson_url}?attempt={QuizAttempt.objects.order_by('-id').first().pk}"
        )
        self.assertEqual(private_result.status_code, 200)
        self.assertNotContains(private_result, 'class="quiz-result')

    def test_course_progress_combines_lesson_completion_and_passed_quizzes(self):
        lesson = self.course.lessons.first()
        questions = list(lesson.quiz_questions.all())
        QuizAttempt.objects.create(
            user=self.user,
            lesson=lesson,
            score=75,
            correct_count=3,
            total_questions=4,
            submitted_answers={
                str(question.pk): question.correct_answer
                for question in questions[:3]
            },
        )
        LessonProgress.objects.create(
            user=self.user,
            lesson=lesson,
            is_completed=True,
        )
        self.client.force_login(self.user)

        course_page = self.client.get(reverse("course-detail", args=[self.course.pk]))
        dashboard = self.client.get(reverse("my-learning"))

        self.assertContains(course_page, "17%")
        self.assertContains(course_page, "1 of 6 quizzes passed")
        self.assertContains(dashboard, "1/6 lessons")
        self.assertContains(dashboard, "1/6 quizzes passed")
