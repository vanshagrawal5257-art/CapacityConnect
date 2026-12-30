from django.contrib import admin
from .models import CourseCertificate


@admin.register(CourseCertificate)
class CourseCertificateAdmin(admin.ModelAdmin):

    list_display = (
        "trainee",
        "course",
        "average_score",
        "quizzes_completed",
        "total_quizzes",
        "issued_at",
    )

    search_fields = (
        "trainee__username",
        "course__title",
        "certificate_id",
    )

    readonly_fields = (
        "certificate_id",
        "issued_at",
        "average_score",
        "quizzes_completed",
        "total_quizzes",
    )