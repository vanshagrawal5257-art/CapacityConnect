from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from accounts.models import User
from courses.models import Course, Enrollment, QuizAttempt


@login_required(login_url="login")
def home(request):
    return render(request, "core/home.html")


@login_required(login_url="login")
def dashboard(request):

    user = request.user
    context = {}

    # ADMIN DASHBOARD
    if user.is_superuser or user.role == User.Role.ADMIN:

        context["total_users"] = User.objects.count()
        context["total_courses"] = Course.objects.count()
        context["total_enrollments"] = Enrollment.objects.count()
        context["total_attempts"] = QuizAttempt.objects.count()

        attempts = QuizAttempt.objects.select_related(
            "trainee", "quiz", "quiz__course"
        ).order_by("-submitted_at")[:10]

        context["recent_attempts"] = list(attempts)

    # TRAINER DASHBOARD
    elif user.role == User.Role.TRAINER:

        courses = Course.objects.filter(
            trainer=user
        ).order_by("-created_at")

        course_rows = []

        for course in courses:

            course_rows.append({
                "course": course,
                "enrollment_count": course.enrollments.count(),
                "quiz_count": course.quizzes.count(),
            })

        attempts = QuizAttempt.objects.filter(
            quiz__course__trainer=user
        ).select_related(
            "trainee", "quiz", "quiz__course"
        ).order_by("-submitted_at")[:10]

        context["course_rows"] = course_rows
        context["total_courses"] = courses.count()
        context["total_students"] = Enrollment.objects.filter(
            course__trainer=user
        ).values("trainee").distinct().count()

        context["total_attempts"] = QuizAttempt.objects.filter(
            quiz__course__trainer=user
        ).count()

        context["recent_attempts"] = list(attempts)

    # TRAINEE DASHBOARD
    else:

        enrollments = list(
            Enrollment.objects.filter(
                trainee=user
            ).select_related("course")
        )

        attempts = list(
            QuizAttempt.objects.filter(
                trainee=user
            ).select_related(
                "quiz", "quiz__course"
            ).order_by("-submitted_at")
        )

        for enrollment in enrollments:

            total_quizzes = enrollment.course.quizzes.filter(
                is_published=True
            ).count()

            completed_quizzes = QuizAttempt.objects.filter(
                trainee=user,
                quiz__course=enrollment.course
            ).values("quiz_id").distinct().count()

            enrollment.total_quizzes = total_quizzes
            enrollment.completed_quizzes = completed_quizzes

            enrollment.progress = (
                round(completed_quizzes / total_quizzes * 100, 1)
                if total_quizzes else 0
            )

        for attempt in attempts:

            attempt.percentage = (
                round(attempt.score / attempt.total_points * 100, 1)
                if attempt.total_points else 0
            )

        average_score = (
            round(
                sum(a.percentage for a in attempts) / len(attempts),
                1
            )
            if attempts else 0
        )

        context["enrollments"] = enrollments
        context["total_enrolled"] = len(enrollments)
        context["total_attempts"] = len(attempts)
        context["average_score"] = average_score
        context["recent_attempts"] = attempts[:5]

    return render(
        request,
        "core/dashboard.html",
        context
    )