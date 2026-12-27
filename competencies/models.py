from django.db import models
from django.db.models import Q
from courses.models import Course


class Competency(models.Model):

    CATEGORY_CHOICES = [
        ("TECHNICAL", "Technical Skills"),
        ("SOFT", "Soft Skills"),
        ("DOMAIN", "Domain Knowledge"),
    ]

    name = models.CharField(
        max_length=150,
        unique=True
    )

    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="TECHNICAL"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class CourseCompetency(models.Model):

    LEVEL_CHOICES = [
        ("BEGINNER", "Beginner"),
        ("INTERMEDIATE", "Intermediate"),
        ("ADVANCED", "Advanced"),
    ]

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="competency_mappings"
    )

    competency = models.ForeignKey(
        Competency,
        on_delete=models.PROTECT,
        related_name="course_mappings"
    )

    target_level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default="BEGINNER"
    )

    is_required = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["course", "competency"],
                name="unique_course_competency"
            )
        ]

    def __str__(self):
        return f"{self.course.title} - {self.competency.name}"