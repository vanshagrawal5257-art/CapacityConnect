from courses.models import QuizAttempt


PASS_PERCENTAGE = 60


def get_course_completion(trainee, course):

    quizzes = list(
        course.quizzes.filter(
            is_published=True
        ).order_by("id")
    )

    attempts = QuizAttempt.objects.filter(
        trainee=trainee,
        quiz__in=quizzes
    ).order_by("-submitted_at", "-id")

    latest_attempts = {}

    for attempt in attempts:

        if attempt.quiz_id not in latest_attempts:
            latest_attempts[attempt.quiz_id] = attempt

    quiz_results = []

    passed_count = 0
    total_score = 0
    total_points = 0

    for quiz in quizzes:

        attempt = latest_attempts.get(quiz.id)

        if attempt and attempt.total_points > 0:

            percentage = round(
                attempt.score / attempt.total_points * 100,
                2
            )

            passed = percentage >= PASS_PERCENTAGE

            score = attempt.score
            points = attempt.total_points

            total_score += score
            total_points += points

        else:

            percentage = 0
            passed = False
            score = 0
            points = 0

        if passed:
            passed_count += 1

        quiz_results.append({

            "quiz": quiz,

            "attempted": attempt is not None,

            "score": score,

            "total_points": points,

            "percentage": percentage,

            "passed": passed,

        })

    average_score = (
        round(total_score / total_points * 100, 2)
        if total_points else 0
    )

    eligible = (
        len(quizzes) > 0
        and passed_count == len(quizzes)
    )

    if not quizzes:

        reason = "No published quizzes available."

    elif eligible:

        reason = "You have completed all published quizzes."

    else:

        reason = (
            "Pass every published quiz with at least "
            f"{PASS_PERCENTAGE}% to get your certificate."
        )

    return {

        "eligible": eligible,

        "reason": reason,

        "quizzes": quiz_results,

        "quizzes_completed": passed_count,

        "total_quizzes": len(quizzes),

        "average_score": average_score,

        "pass_percentage": PASS_PERCENTAGE

    }