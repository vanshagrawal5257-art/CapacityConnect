from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse

from courses.models import (
    Enrollment,
    CourseMaterial,
    QuizAttempt
)

from certificates.models import CourseCertificate

from .models import Notification


# 1. Course Enrollment Notification

@receiver(post_save, sender=Enrollment)
def enrollment_notification(sender, instance, created, **kwargs):

    if not created:
        return

    Notification.objects.create(

        recipient=instance.course.trainer,

        title="New Course Enrollment",

        message=(
            f"{instance.trainee.username} enrolled in "
            f"{instance.course.title}."
        ),

        notification_type="ENROLLMENT",

        target_url=reverse("course_list")

    )


# 2. Study Material Upload Notification

@receiver(post_save, sender=CourseMaterial)
def material_notification(sender, instance, created, **kwargs):

    if not created:
        return

    enrollments = instance.course.enrollments.select_related(
        "trainee"
    )

    notifications = []

    for enrollment in enrollments:

        notifications.append(

            Notification(

                recipient=enrollment.trainee,

                title="New Study Material Available",

                message=(
                    f"New material '{instance.title}' "
                    f"has been uploaded for "
                    f"{instance.course.title}."
                ),

                notification_type="MATERIAL",

                target_url=reverse(
                    "course_material_list",
                    kwargs={
                        "course_id": instance.course_id
                    }
                )

            )

        )

    Notification.objects.bulk_create(notifications)


# 3. Quiz Result Notification

@receiver(post_save, sender=QuizAttempt)
def quiz_result_notification(sender, instance, created, **kwargs):

    if not created:
        return

    result_url = reverse(
        "quiz_result",
        kwargs={
            "attempt_id": instance.id
        }
    )

    # Notify Trainee

    Notification.objects.create(

        recipient=instance.trainee,

        title="Quiz Result Available",

        message=(
            f"Your result for {instance.quiz.title} "
            f"is ready. Score: "
            f"{instance.score}/{instance.total_points}."
        ),

        notification_type="QUIZ_RESULT",

        target_url=result_url

    )

    # Notify Trainer

    Notification.objects.create(

        recipient=instance.quiz.course.trainer,

        title="Student Submitted Quiz",

        message=(
            f"{instance.trainee.username} submitted "
            f"{instance.quiz.title}."
        ),

        notification_type="QUIZ_RESULT",

        target_url=reverse("quiz_results")

    )


# 4. Certificate Issued Notification

@receiver(post_save, sender=CourseCertificate)
def certificate_notification(sender, instance, created, **kwargs):

    if not created:
        return

    Notification.objects.create(

        recipient=instance.trainee,

        title="Certificate Issued Successfully",

        message=(
            f"Your certificate for "
            f"{instance.course.title} has been issued."
        ),

        notification_type="CERTIFICATE",

        target_url=reverse(
            "certificate_detail",
            kwargs={
                "certificate_id": instance.certificate_id
            }
        )

    )