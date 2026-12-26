from django.contrib import admin
from .models import Course, Enrollment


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
    list_display = (
        "trainee",
        "course",
        "enrolled_at",
    )

    search_fields = (
        "trainee__username",
        "course__title",
    )