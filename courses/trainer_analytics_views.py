from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from accounts.models import User
from .models import Course, Enrollment, QuizAttempt


@login_required(login_url="login")
def trainer_analytics(request):

    if request.user.is_superuser or request.user.role == User.Role.ADMIN:
        courses = Course.objects.all().order_by("-created_at")

    elif request.user.role == User.Role.TRAINER:
        courses = Course.objects.filter(
            trainer=request.user
        ).order_by("-created_at")

    else:
        return HttpResponseForbidden(
            "Only trainers and admins can view analytics."
        )

    courses = list(courses)

    course_ids = [course.id for course in courses]

    all_attempts = list(
        QuizAttempt.objects.filter(
            quiz__course_id__in=course_ids
        ).select_related(
            "trainee",
            "quiz",
            "quiz__course"
        ).order_by("-submitted_at")
    )

    # Latest attempt for each student in each quiz
    latest_attempts = {}

    for attempt in all_attempts:

        key = (attempt.quiz_id, attempt.trainee_id)

        if key not in latest_attempts:
            latest_attempts[key] = attempt

    latest_list = list(latest_attempts.values())

    total_students = Enrollment.objects.filter(
        course_id__in=course_ids
    ).values("trainee_id").distinct().count()

    total_attempts = len(all_attempts)

    overall_percentages = []

    course_stats = []

    for course in courses:

        course_latest = [
            attempt
            for attempt in latest_list
            if attempt.quiz.course_id == course.id
        ]

        course_percentages = []

        for attempt in course_latest:

            percentage = (
                round(
                    attempt.score / attempt.total_points * 100, 2
                )
                if attempt.total_points else 0
            )

            attempt.percentage = percentage

            course_percentages.append(percentage)
            overall_percentages.append(percentage)

        average_score = (
            round(
                sum(course_percentages) / len(course_percentages), 2
            )
            if course_percentages else 0
        )

        quiz_stats = []

        for quiz in course.quizzes.all():

            quiz_attempts = [
                attempt
                for attempt in course_latest
                if attempt.quiz_id == quiz.id
            ]

            quiz_scores = [
                attempt.percentage
                for attempt in quiz_attempts
            ]

            quiz_average = (
                round(sum(quiz_scores) / len(quiz_scores), 2)
                if quiz_scores else 0
            )

            quiz_stats.append({
                "quiz": quiz,
                "attempt_count": len(quiz_attempts),
                "average_score": quiz_average
            })

        student_count = Enrollment.objects.filter(
            course=course
        ).values("trainee_id").distinct().count()

        course_stats.append({
            "course": course,
            "student_count": student_count,
            "enrollment_count": Enrollment.objects.filter(
                course=course
            ).count(),
            "quiz_count": course.quizzes.count(),
            "attempt_count": QuizAttempt.objects.filter(
                quiz__course=course
            ).count(),
            "average_score": average_score,
            "quiz_stats": quiz_stats,
            "recent_attempts": course_latest[:5]
        })

    overall_average = (
        round(
            sum(overall_percentages) / len(overall_percentages), 2
        )
        if overall_percentages else 0
    )

    return render(
        request,
        "courses/trainer_analytics.html",
        {
            "course_stats": course_stats,
            "total_courses": len(courses),
            "total_students": total_students,
            "total_attempts": total_attempts,
            "overall_average": overall_average
        }
    )