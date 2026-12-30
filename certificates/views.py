from decimal import Decimal

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden

from accounts.models import User

from courses.models import Course, Enrollment

from .models import CourseCertificate
from .services import get_course_completion


@login_required(login_url="login")
def my_certificates(request):

    if request.user.role != User.Role.TRAINEE:
        return HttpResponseForbidden(
            "This page is available only for trainees."
        )

    enrollments = Enrollment.objects.filter(
        trainee=request.user
    ).select_related("course")

    course_rows = []

    for enrollment in enrollments:

        course = enrollment.course

        completion = get_course_completion(
            request.user,
            course
        )

        certificate = CourseCertificate.objects.filter(
            trainee=request.user,
            course=course
        ).first()

        course_rows.append({

            "course": course,

            "completion": completion,

            "certificate": certificate,

        })

    return render(
        request,
        "certificates/my_certificates.html",
        {
            "course_rows": course_rows
        }
    )


@login_required(login_url="login")
@require_POST
def issue_certificate(request, course_id):

    if request.user.role != User.Role.TRAINEE:
        return HttpResponseForbidden(
            "Only trainees can receive certificates."
        )

    course = get_object_or_404(
        Course,
        id=course_id
    )

    enrolled = Enrollment.objects.filter(
        trainee=request.user,
        course=course
    ).exists()

    if not enrolled:
        return HttpResponseForbidden(
            "You are not enrolled in this course."
        )

    completion = get_course_completion(
        request.user,
        course
    )

    if not completion["eligible"]:

        messages.error(
            request,
            completion["reason"]
        )

        return redirect("my_certificates")

    certificate, created = CourseCertificate.objects.get_or_create(

        trainee=request.user,

        course=course,

        defaults={

            "average_score": Decimal(
                str(completion["average_score"])
            ),

            "quizzes_completed": completion["quizzes_completed"],

            "total_quizzes": completion["total_quizzes"],

        }

    )

    if created:

        messages.success(
            request,
            "Your certificate has been generated successfully!"
        )

    else:

        messages.info(
            request,
            "Your certificate has already been issued."
        )

    return redirect(
        "certificate_detail",
        certificate_id=certificate.certificate_id
    )


@login_required(login_url="login")
def certificate_detail(request, certificate_id):

    certificate = get_object_or_404(
        CourseCertificate.objects.select_related(
            "trainee",
            "course",
            "course__trainer"
        ),
        certificate_id=certificate_id
    )

    is_owner = certificate.trainee_id == request.user.id

    is_admin = (
        request.user.is_superuser
        or request.user.role == User.Role.ADMIN
    )

    is_trainer = (
        request.user.role == User.Role.TRAINER
        and certificate.course.trainer_id == request.user.id
    )

    if not (is_owner or is_admin or is_trainer):

        return HttpResponseForbidden(
            "You cannot access this certificate."
        )

    return render(
        request,
        "certificates/certificate_detail.html",
        {
            "certificate": certificate
        }
    )


def verify_certificate(request, certificate_id):

    certificate = CourseCertificate.objects.filter(
        certificate_id=certificate_id
    ).select_related(
        "trainee",
        "course"
    ).first()

    return render(
        request,
        "certificates/verify_certificate.html",
        {
            "certificate": certificate,
            "valid": certificate is not None
        }
    )