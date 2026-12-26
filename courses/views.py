from django.shortcuts import (
    render, redirect, get_object_or_404
)
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import FileResponse, Http404
import os

from accounts.models import User

from django.db import transaction

from .models import Course, Enrollment, CourseMaterial, Quiz

from .forms import (
    CourseForm,
    CourseMaterialForm,
    QuizForm,
    QuestionFormSet
)

def can_manage_courses(user):
    return (
        user.is_superuser
        or user.role in [User.Role.TRAINER, User.Role.ADMIN]
    )


def can_manage_course(user, course):
    if user.is_superuser or user.role == User.Role.ADMIN:
        return True

    return (
        user.role == User.Role.TRAINER
        and course.trainer_id == user.id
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
        messages.error(request, "Only trainees can enroll.")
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


# Study Material List

@login_required(login_url="login")
def course_material_list(request, course_id):

    course = get_object_or_404(Course, pk=course_id)

    allowed = can_manage_course(request.user, course)

    if request.user.role == User.Role.TRAINEE:
        allowed = (
            course.is_published
            and Enrollment.objects.filter(
                trainee=request.user,
                course=course
            ).exists()
        )

    if not allowed:
        messages.error(request, "You do not have access to these materials.")
        return redirect("course_list")

    materials = course.materials.order_by("-uploaded_at")

    return render(
        request,
        "courses/material_list.html",
        {
            "course": course,
            "materials": materials,
            "can_upload": can_manage_course(request.user, course),
        }
    )


# Upload Study Material

@login_required(login_url="login")
def course_material_upload(request, course_id):

    course = get_object_or_404(Course, pk=course_id)

    if not can_manage_course(request.user, course):
        messages.error(request, "You cannot upload materials here.")
        return redirect("course_list")

    if request.method == "POST":
        form = CourseMaterialForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            material = form.save(commit=False)
            material.course = course
            material.uploaded_by = request.user
            material.save()

            messages.success(
                request,
                "Study material uploaded successfully!"
            )

            return redirect(
                "course_material_list",
                course_id=course.id
            )

    else:
        form = CourseMaterialForm()

    return render(
        request,
        "courses/material_form.html",
        {
            "form": form,
            "course": course,
        }
    )


# Secure Material Download

@login_required(login_url="login")
def course_material_download(request, material_id):

    material = get_object_or_404(
        CourseMaterial,
        pk=material_id
    )

    course = material.course

    allowed = can_manage_course(request.user, course)

    if request.user.role == User.Role.TRAINEE:
        allowed = (
            course.is_published
            and Enrollment.objects.filter(
                trainee=request.user,
                course=course
            ).exists()
        )

    if not allowed:
        messages.error(request, "You cannot download this material.")
        return redirect("course_list")

    try:
        file_handle = material.file.open("rb")
    except (FileNotFoundError, OSError):
        raise Http404("Material file not found.")

    return FileResponse(
        file_handle,
        as_attachment=True,
        filename=os.path.basename(material.file.name)
    )

@login_required(login_url="login")
def quiz_list(request, course_id):

    course = get_object_or_404(Course, pk=course_id)

    allowed = can_manage_course(request.user, course)

    if request.user.role == User.Role.TRAINEE:
        allowed = (
            course.is_published
            and Enrollment.objects.filter(
                trainee=request.user,
                course=course
            ).exists()
        )

    if not allowed:
        messages.error(request, "You cannot access these quizzes.")
        return redirect("course_list")

    quizzes = course.quizzes.all()

    if request.user.role == User.Role.TRAINEE:
        quizzes = quizzes.filter(is_published=True)

    return render(
        request,
        "courses/quiz_list.html",
        {
            "course": course,
            "quizzes": quizzes,
            "can_create": can_manage_course(request.user, course)
        }
    )


@login_required(login_url="login")
def quiz_create(request, course_id):

    course = get_object_or_404(Course, pk=course_id)

    if not can_manage_course(request.user, course):
        messages.error(request, "You cannot create quizzes for this course.")
        return redirect("course_list")

    quiz = Quiz(course=course)

    if request.method == "POST":

        quiz_form = QuizForm(request.POST)
        question_formset = QuestionFormSet(
            request.POST,
            instance=quiz
        )

        if quiz_form.is_valid() and question_formset.is_valid():

            with transaction.atomic():

                quiz = quiz_form.save(commit=False)
                quiz.course = course
                quiz.save()

                question_formset.instance = quiz
                question_formset.save()

            messages.success(request, "Quiz created successfully!")

            return redirect(
                "quiz_list",
                course_id=course.id
            )

    else:
        quiz_form = QuizForm()
        question_formset = QuestionFormSet(instance=quiz)

    return render(
        request,
        "courses/quiz_form.html",
        {
            "course": course,
            "form": quiz_form,
            "question_formset": question_formset
        }
    )