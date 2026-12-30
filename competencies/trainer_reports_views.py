from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from accounts.models import User
from courses.models import Course, QuizAttempt


@login_required(login_url="login")
def trainer_competency_reports(request):

    user = request.user

    # Admin can see all courses
    if user.is_superuser or user.role == User.Role.ADMIN:
        courses = Course.objects.all()

    # Trainer can see only their own courses
    elif user.role == User.Role.TRAINER:
        courses = Course.objects.filter(trainer=user)

    else:
        return HttpResponseForbidden(
            "Only trainers and admins can access these reports."
        )

    courses = list(
        courses.prefetch_related(
            "competency_mappings__competency"
        )
    )

    course_ids = [course.id for course in courses]

    all_attempts = list(
        QuizAttempt.objects.filter(
            quiz__course_id__in=course_ids
        ).select_related(
            "trainee",
            "quiz",
            "quiz__course"
        ).order_by("-submitted_at", "-id")
    )

    # Get latest attempt per student per quiz
    latest_attempts = {}

    for attempt in all_attempts:

        key = (
            attempt.quiz_id,
            attempt.trainee_id
        )

        latest_attempts.setdefault(key, attempt)

    course_reports = []

    for course in courses:

        course_attempts = [
            attempt
            for attempt in latest_attempts.values()
            if attempt.quiz.course_id == course.id
        ]

        skill_reports = []

        for mapping in course.competency_mappings.all():

            earned_points = 0
            possible_points = 0

            assessed_students = set()
            assessed_attempts = set()
            question_count = 0

            for attempt in course_attempts:

                results = attempt.question_results or {}

                for result in results.values():

                    if result.get("competency_id") == mapping.competency_id:

                        earned_points += result.get(
                            "points_earned", 0
                        )

                        possible_points += result.get(
                            "points_possible", 0
                        )

                        assessed_students.add(
                            attempt.trainee_id
                        )

                        assessed_attempts.add(
                            attempt.id
                        )

                        question_count += 1

            assessed = possible_points > 0

            percentage = (
                round(
                    earned_points / possible_points * 100,
                    2
                )
                if assessed else 0
            )

            skill_reports.append({

                "name": mapping.competency.name,

                "category": mapping.competency.get_category_display(),

                "target_level": mapping.get_target_level_display(),

                "is_required": mapping.is_required,

                "earned_points": earned_points,

                "possible_points": possible_points,

                "percentage": percentage,

                "assessed": assessed,

                "students_assessed": len(assessed_students),

                "attempt_count": len(assessed_attempts),

                "question_count": question_count

            })

        course_reports.append({

            "course": course,

            "enrollment_count": course.enrollments.count(),

            "skills": skill_reports

        })

    total_students = len(set(
        student_id
        for course in courses
        for student_id in course.enrollments.values_list(
            "trainee_id", flat=True
        )
    ))

    return render(
        request,
        "competencies/trainer_reports.html",
        {
            "course_reports": course_reports,
            "total_courses": len(courses),
            "total_students": total_students,
            "total_attempts": len(all_attempts)
        }
    ) 