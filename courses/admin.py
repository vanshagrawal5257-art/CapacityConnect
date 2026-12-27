from django.contrib import admin
from .models import (
    Course,
    Enrollment,
    CourseMaterial,
    Quiz,
    Question,
    QuizAttempt
)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "trainer",
        "duration_hours",
        "is_published",
        "created_at",
    )
    list_filter = ("is_published",)
    search_fields = ("title", "description")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("trainee", "course", "enrolled_at")
    search_fields = ("trainee__username", "course__title")


@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "uploaded_by", "uploaded_at")
    search_fields = ("title", "course__title")


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "course",
        "duration_minutes",
        "is_published"
    )
    list_filter = ("is_published",)
    search_fields = ("title", "course__title")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question_text",
        "quiz",
        "competency",
        "correct_option",
        "points"
    )
    list_filter = ("competency",)
    search_fields = ("question_text", "quiz__title")


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "trainee",
        "quiz",
        "score",
        "total_points",
        "submitted_at"
    )
    search_fields = ("trainee__username", "quiz__title")