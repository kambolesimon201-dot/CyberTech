from django.contrib import admin

from .models import (
    Course,
    CourseModule,
    ContactMessage,
    Enrollment,
    Lesson,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
)


admin.site.site_header = "Cyber Tech administration"
admin.site.site_title = "Cyber Tech admin"
admin.site.index_title = "WHERE IDEAS MEET SKILLS"


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "phone", "created_at")
    search_fields = ("first_name", "last_name", "email", "message")
    readonly_fields = ("created_at",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "level", "is_listed", "is_featured", "video_embed_url")
    list_filter = ("category", "level", "is_listed", "is_featured")
    search_fields = ("title", "description", "instructor")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "course", "user", "created_at")
    list_filter = ("course", "created_at")
    search_fields = ("name", "email", "course__title")
    readonly_fields = ("created_at",)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "module", "order", "estimated_minutes")
    list_filter = ("course",)
    search_fields = ("title", "summary", "course__title")
    ordering = ("course", "order")


@admin.register(CourseModule)
class CourseModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order")
    list_filter = ("course",)
    search_fields = ("title", "summary", "course__title")
    ordering = ("course", "order")


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("lesson", "order", "prompt", "correct_answer")
    list_filter = ("lesson__course",)
    search_fields = ("prompt", "lesson__title", "lesson__course__title")
    ordering = ("lesson__course", "lesson__order", "order")


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "is_completed", "updated_at")
    list_filter = ("is_completed", "lesson__course")
    search_fields = ("user__username", "lesson__title", "lesson__course__title")
    readonly_fields = ("updated_at",)


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "score", "correct_count", "total_questions", "submitted_at")
    list_filter = ("lesson__course", "submitted_at")
    search_fields = ("user__username", "lesson__title", "lesson__course__title")
    readonly_fields = ("submitted_at",)
