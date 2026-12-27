from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from accounts.models import User
from courses.models import Enrollment, QuizAttempt


@login_required(login_url="login")
def my_skill_progress(request):

    if request.user.role != User.Role.TRAINEE:
        return HttpResponseForbidden(
            "This page is available only for trainees."
        )

    enrollments = Enrollment.objects.filter(
        trainee=request.user
    ).select_related(
        "course"
    ).prefetch_related(
        "course__competency_mappings__competency"
    )

    attempts = QuizAttempt.objects.filter(
        trainee=request.user
    ).select_related(
        "quiz",
        "quiz__course"
    ).order_by("-submitted_at")

    # Latest attempt for each quiz
    latest_attempts = {}

    for attempt in attempts:

        if attempt.quiz_id not in latest_attempts:
            latest_attempts[attempt.quiz_id] = attempt

    course_progress = []

    for enrollment in enrollments:

        course = enrollment.course

        course_attempts = [
            attempt
            for attempt in latest_attempts.values()
            if attempt.quiz.course_id == course.id
        ]

        skills = []

        for mapping in course.competency_mappings.all():

            earned_points = 0
            possible_points = 0
            answered_questions = 0

            for attempt in course_attempts:

                for result in attempt.question_results.values():

                    if result.get("competency_id") == mapping.competency_id:

                        earned_points += result.get(
                            "points_earned", 0
                        )

                        possible_points += result.get(
                            "points_possible", 0
                        )

                        answered_questions += 1

            assessed = (
                answered_questions > 0
                and possible_points > 0
            )

            percentage = (
                round(
                    earned_points / possible_points * 100,
                    1
                )
                if assessed else 0
            )

            skills.append({
                "name": mapping.competency.name,
                "target_level": mapping.get_target_level_display(),
                "is_required": mapping.is_required,
                "earned_points": earned_points,
                "possible_points": possible_points,
                "answered_questions": answered_questions,
                "assessed": assessed,
                "percentage": percentage,
            })

        course_progress.append({
            "course": course,
            "skills": skills,
        })

    return render(
        request,
        "competencies/skill_progress.html",
        {
            "course_progress": course_progress,
        }
    )