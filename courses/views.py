from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.models import User
from .models import Course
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

    return render(
        request,
        "courses/course_list.html",
        {
            "courses": courses,
            "can_create": can_manage_courses(request.user)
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