from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from accounts.models import User
from .models import Quiz, Question, Enrollment, QuizAttempt


@login_required(login_url="login")
def quiz_attempt(request, quiz_id):

    if request.user.role != User.Role.TRAINEE:
        messages.error(request, "Only trainees can attempt quizzes.")
        return redirect("course_list")

    quiz = get_object_or_404(
        Quiz.objects.select_related("course"),
        pk=quiz_id,
        is_published=True,
        course__is_published=True
    )

    enrolled = Enrollment.objects.filter(
        trainee=request.user,
        course=quiz.course
    ).exists()

    if not enrolled:
        return HttpResponseForbidden(
            "You must enroll in this course to attempt its quiz."
        )

    questions = list(quiz.questions.all())

    if not questions:
        messages.error(request, "This quiz has no questions.")
        return redirect("quiz_list", course_id=quiz.course_id)

    if request.method == "POST":

        allowed_options = {
            choice[0] for choice in Question.OPTION_CHOICES
        }

        answers = {}
        missing_answers = []

        for question in questions:

            selected = request.POST.get(
                f"question_{question.id}"
            )

            if selected not in allowed_options:
                missing_answers.append(question.id)
            else:
                answers[str(question.id)] = selected

        if missing_answers:

            return render(
                request,
                "courses/quiz_attempt.html",
                {
                    "quiz": quiz,
                    "questions": questions,
                    "error": "Please answer every question.",
                }
            )

        score = 0
        total_points = 0
        question_results = {}

        for question in questions:

            selected = answers[str(question.id)]

            is_correct = (
                selected == question.correct_option
            )

            earned_points = (
                question.points if is_correct else 0
            )

            score += earned_points
            total_points += question.points

            question_results[str(question.id)] = {
                "competency_id": question.competency_id,
                "selected_option": selected,
                "is_correct": is_correct,
                "points_possible": question.points,
                "points_earned": earned_points,
            }

        attempt = QuizAttempt.objects.create(
            trainee=request.user,
            quiz=quiz,
            answers=answers,
            question_results=question_results,
            score=score,
            total_points=total_points
        )

        return redirect(
            "quiz_result",
            attempt_id=attempt.id
        )

    return render(
        request,
        "courses/quiz_attempt.html",
        {
            "quiz": quiz,
            "questions": questions,
        }
    )


@login_required(login_url="login")
def quiz_result(request, attempt_id):

    attempt = get_object_or_404(
        QuizAttempt.objects.select_related(
            "quiz",
            "quiz__course",
            "trainee"
        ),
        pk=attempt_id
    )

    is_owner = attempt.trainee_id == request.user.id

    is_admin = (
        request.user.is_superuser
        or request.user.role == User.Role.ADMIN
    )

    is_trainer = (
        request.user.role == User.Role.TRAINER
        and attempt.quiz.course.trainer_id == request.user.id
    )

    if not (is_owner or is_admin or is_trainer):
        return HttpResponseForbidden(
            "You cannot view this result."
        )

    percentage = (
        round(
            attempt.score / attempt.total_points * 100,
            2
        )
        if attempt.total_points else 0
    )

    return render(
        request,
        "courses/quiz_result.html",
        {
            "attempt": attempt,
            "percentage": percentage,
        }
    )