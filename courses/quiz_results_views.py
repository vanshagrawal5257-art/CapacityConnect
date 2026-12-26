from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from accounts.models import User
from .models import QuizAttempt


@login_required(login_url="login")
def quiz_results(request):

    if request.user.is_superuser or request.user.role == User.Role.ADMIN:

        attempts = QuizAttempt.objects.all()

    elif request.user.role == User.Role.TRAINER:

        attempts = QuizAttempt.objects.filter(
            quiz__course__trainer=request.user
        )

    elif request.user.role == User.Role.TRAINEE:

        attempts = QuizAttempt.objects.filter(
            trainee=request.user
        )

    else:
        return HttpResponseForbidden("Access denied.")

    attempts = list(
        attempts.select_related(
            "trainee",
            "quiz",
            "quiz__course"
        ).order_by("-submitted_at")
    )

    for attempt in attempts:
        attempt.percentage = (
            round(
                attempt.score / attempt.total_points * 100,
                2
            )
            if attempt.total_points else 0
        )

    return render(
        request,
        "courses/quiz_results.html",
        {"attempts": attempts}
    )