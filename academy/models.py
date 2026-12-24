from urllib.parse import urlsplit

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models


class Course(models.Model):
    CATEGORY_CHOICES = [
        ("Development", "Development"),
        ("Data", "Data & AI"),
        ("Design", "Design"),
        ("Security", "Cybersecurity"),
    ]

    LEVEL_CHOICES = [
        ("Beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
    ]

    title = models.CharField(max_length=140)
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES)
    level = models.CharField(max_length=24, choices=LEVEL_CHOICES)
    duration = models.CharField(max_length=40)
    description = models.CharField(max_length=240)
    instructor = models.CharField(max_length=100)
    art_style = models.CharField(max_length=24, default="violet")
    art_symbol = models.CharField(max_length=8, default="✳")
    art_image = models.CharField(max_length=100, blank=True)
    is_listed = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.9)
    video_embed_url = models.URLField(
        blank=True,
        help_text="Use an HTTPS YouTube privacy-enhanced or Vimeo embed URL.",
    )
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "title"]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.video_embed_url:
            parsed_url = urlsplit(self.video_embed_url)
            allowed_hosts = {
                "youtube-nocookie.com",
                "www.youtube-nocookie.com",
                "player.vimeo.com",
            }
            if (
                parsed_url.scheme != "https"
                or parsed_url.hostname not in allowed_hosts
                or not parsed_url.path.startswith("/embed/")
            ):
                raise ValidationError(
                    {
                        "video_embed_url": (
                            "Use an HTTPS YouTube privacy-enhanced or Vimeo embed URL."
                        )
                    }
                )


class CourseModule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=160)
    summary = models.CharField(max_length=280)
    learning_outcomes = models.TextField(help_text="Write one learning outcome per line.")
    project_brief = models.TextField(blank=True, help_text="Optional applied project for this module.")
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["course", "order"], name="unique_course_module_order")
        ]

    def __str__(self):
        return f"{self.course.title}: {self.title}"


class Enrollment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="course_enrollments",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=120)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["course", "email"], name="unique_course_enrollment")
        ]

    def __str__(self):
        return f"{self.name} — {self.course}"


class ContactMessage(models.Model):
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    email = models.EmailField()
    phone = models.CharField(max_length=32, blank=True)
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.created_at:%Y-%m-%d}"


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    module = models.ForeignKey(
        CourseModule,
        on_delete=models.SET_NULL,
        related_name="lessons",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    summary = models.CharField(max_length=280)
    learning_objectives = models.TextField(help_text="Write one learning objective per line.")
    lesson_notes = models.TextField(help_text="The lesson text and reference notes shown to learners.")
    video_embed_url = models.URLField(
        blank=True,
        help_text="Optional HTTPS YouTube privacy-enhanced or Vimeo embed URL.",
    )
    estimated_minutes = models.PositiveSmallIntegerField(default=20)
    order = models.PositiveSmallIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["course", "order"], name="unique_course_lesson_order")
        ]

    def __str__(self):
        return f"{self.course.title}: {self.title}"

    def clean(self):
        super().clean()
        if self.video_embed_url:
            parsed_url = urlsplit(self.video_embed_url)
            allowed_hosts = {
                "youtube-nocookie.com",
                "www.youtube-nocookie.com",
                "player.vimeo.com",
            }
            if (
                parsed_url.scheme != "https"
                or parsed_url.hostname not in allowed_hosts
                or not parsed_url.path.startswith("/embed/")
            ):
                raise ValidationError(
                    {
                        "video_embed_url": (
                            "Use an HTTPS YouTube privacy-enhanced or Vimeo embed URL."
                        )
                    }
                )


class QuizQuestion(models.Model):
    ANSWER_CHOICES = [
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
    ]

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="quiz_questions")
    prompt = models.CharField(max_length=500)
    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)
    correct_answer = models.CharField(max_length=1, choices=ANSWER_CHOICES)
    explanation = models.TextField()
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["lesson", "order"], name="unique_lesson_question_order")
        ]

    def __str__(self):
        return f"{self.lesson}: question {self.order}"


class LessonProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress_records")
    is_completed = models.BooleanField(default=False)
    personal_notes = models.TextField(blank=True, max_length=10000)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "lesson"], name="unique_user_lesson_progress")
        ]

    def __str__(self):
        return f"{self.user} — {self.lesson}"


class QuizAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts",
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="quiz_attempts")
    score = models.PositiveSmallIntegerField(validators=[MaxValueValidator(100)])
    correct_count = models.PositiveSmallIntegerField()
    total_questions = models.PositiveSmallIntegerField()
    submitted_answers = models.JSONField(default=dict)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at", "-id"]

    @property
    def passed(self):
        return self.score >= 70

    def __str__(self):
        return f"{self.user} — {self.lesson} ({self.score}%)"
