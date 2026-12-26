from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from accounts.models import User
from .models import Course, Enrollment
from .forms import CourseForm


def can_manage_courses(user):
    return (
        user.is_superuser
        or user.role in [User.Role.TRAINER, User.Role.ADMIN]
    )


@login_required(login_url="login")
def course_list(request):

    if request.user.is_superuser or request.user.role == User.Role.ADMIN:
        courses = Course.objects.all()

    elif request.user.role == User.Role.TRAINER:
        courses = Course.objects.filter(trainer=request.user)

    else:
        courses = Course.objects.filter(is_published=True)

    enrolled_course_ids = []

    if request.user.role == User.Role.TRAINEE:
        enrolled_course_ids = list(
            Enrollment.objects.filter(
                trainee=request.user
            ).values_list("course_id", flat=True)
        )

    return render(
        request,
        "courses/course_list.html",
        {
            "courses": courses,
            "can_create": can_manage_courses(request.user),
            "enrolled_course_ids": enrolled_course_ids,
        }
    )


@login_required(login_url="login")
def course_create(request):

    if not can_manage_courses(request.user):
        messages.error(request, "You are not allowed to create courses.")
        return redirect("course_list")

    if request.method == "POST":
        form = CourseForm(request.POST)

        if form.is_valid():
            course = form.save(commit=False)
            course.trainer = request.user
            course.save()

            messages.success(request, "Course created successfully!")
            return redirect("course_list")

    else:
        form = CourseForm()

    return render(
        request,
        "courses/course_form.html",
        {"form": form}
    )


@login_required(login_url="login")
@require_POST
def enroll_course(request, course_id):

    if request.user.role != User.Role.TRAINEE:
        messages.error(request, "Only trainees can enroll in courses.")
        return redirect("course_list")

    course = get_object_or_404(
        Course,
        pk=course_id,
        is_published=True
    )

    enrollment, created = Enrollment.objects.get_or_create(
        trainee=request.user,
        course=course
    )

    if created:
        messages.success(request, "Successfully enrolled!")
    else:
        messages.info(request, "You are already enrolled.")

    return redirect("course_list")


@login_required(login_url="login")
def my_courses(request):

    if request.user.role != User.Role.TRAINEE:
        messages.error(request, "This page is for trainees only.")
        return redirect("course_list")

    enrollments = Enrollment.objects.filter(
        trainee=request.user
    ).select_related("course", "course__trainer")

    return render(
        request,
        "courses/my_courses.html",
        {"enrollments": enrollments}
    )