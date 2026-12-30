import uuid

from django.db import models
from django.conf import settings

from courses.models import Course


class CourseCertificate(models.Model):

    certificate_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    trainee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_certificates"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="certificates"
    )

    average_score = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    quizzes_completed = models.PositiveIntegerField(
        default=0
    )

    total_quizzes = models.PositiveIntegerField(
        default=0
    )

    issued_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=["trainee", "course"],
                name="unique_trainee_course_certificate"
            )
        ]

        ordering = ["-issued_at"]

    def __str__(self):
        return f"{self.trainee.username} - {self.course.title}"