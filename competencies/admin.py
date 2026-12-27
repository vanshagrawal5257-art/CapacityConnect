from django.contrib import admin
from .models import Competency, CourseCompetency


@admin.register(Competency)
class CompetencyAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "created_at",
    )

    list_filter = ("category",)

    search_fields = ("name",)


@admin.register(CourseCompetency)
class CourseCompetencyAdmin(admin.ModelAdmin):

    list_display = (
        "course",
        "competency",
        "target_level",
        "is_required",
    )

    list_filter = (
        "target_level",
        "is_required",
    )

    search_fields = (
        "course__title",
        "competency__name",
    )