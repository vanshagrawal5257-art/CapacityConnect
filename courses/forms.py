from django import forms
from django.forms import inlineformset_factory

from .models import (
    Course,
    CourseMaterial,
    Quiz,
    Question
)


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
                "rows": 5,
                "placeholder": "Describe your course"
            }),
            "duration_hours": forms.NumberInput(attrs={
                "min": 1
            }),
        }


class CourseMaterialForm(forms.ModelForm):

    class Meta:
        model = CourseMaterial

        fields = ["title", "file"]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter material title"
            }),
        }


class QuizForm(forms.ModelForm):

    class Meta:
        model = Quiz

        fields = [
            "title",
            "description",
            "duration_minutes",
            "is_published",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter quiz title"
            }),
            "description": forms.Textarea(attrs={
                "rows": 3
            }),
            "duration_minutes": forms.NumberInput(attrs={
                "min": 1
            }),
        }


class QuestionForm(forms.ModelForm):

    class Meta:
        model = Question

        fields = [
            "question_text",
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
                "rows": 3,
                "placeholder": "Enter your question"
            }),
        }


QuestionFormSet = inlineformset_factory(
    Quiz,
    Question,
    form=QuestionForm,
    extra=5,
    min_num=1,
    validate_min=True,
    can_delete=True
)