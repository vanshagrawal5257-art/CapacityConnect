from django.db import models
from django.conf import settings


class Course(models.Model):

    title = models.CharField(max_length=200)

    description = models.TextField()

    trainer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_courses"
    )

    duration_hours = models.PositiveIntegerField(default=1)

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Enrollment(models.Model):

    trainee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="course_enrollments"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )

    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["trainee", "course"],
                name="unique_trainee_course_enrollment"
            )
        ]

    def __str__(self):
        return f"{self.trainee.username} - {self.course.title}"