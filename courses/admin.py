from django.contrib import admin
from .models import Course, Enrollment, CourseMaterial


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

    search_fields = (
        "trainee__username",
        "course__title",
    )


@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "course",
        "uploaded_by",
        "uploaded_at",
    )

    search_fields = ("title", "course__title")