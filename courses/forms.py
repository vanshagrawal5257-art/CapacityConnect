from django import forms
from .models import Course, CourseMaterial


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