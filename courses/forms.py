from django import forms
from django.forms import inlineformset_factory, BaseInlineFormSet

from .models import Course, CourseMaterial, Quiz, Question
from competencies.models import Competency


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        fields = [
            "title",
            "description",
            "duration_hours",
            "is_published",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter course name"
            }),
            "description": forms.Textarea(attrs={
                "rows": 5
            }),
            "duration_hours": forms.NumberInput(attrs={
                "min": 1
            }),
        }


class CourseMaterialForm(forms.ModelForm):

    class Meta:
        model = CourseMaterial
        fields = ["title", "file"]


class QuizForm(forms.ModelForm):

    class Meta:
        model = Quiz
        fields = [
            "title",
            "description",
            "duration_minutes",
            "is_published",
        ]


class QuestionForm(forms.ModelForm):

    class Meta:
        model = Question

        fields = [
            "question_text",
            "competency",
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "correct_option",
            "points",
            "order",
        ]

        widgets = {
            "question_text": forms.Textarea(attrs={
                "rows": 3
            })
        }


class BaseQuestionFormSet(BaseInlineFormSet):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        course_id = getattr(self.instance, "course_id", None)

        competencies = Competency.objects.none()

        if course_id:
            competencies = Competency.objects.filter(
                course_mappings__course_id=course_id
            ).distinct()

        for form in self.forms:
            if "competency" in form.fields:
                form.fields["competency"].queryset = competencies
                form.fields["competency"].required = True


QuestionFormSet = inlineformset_factory(
    Quiz,
    Question,
    form=QuestionForm,
    formset=BaseQuestionFormSet,
    extra=5,
    min_num=1,
    validate_min=True,
    can_delete=True
)