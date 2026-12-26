from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import AuthenticationForm

from .forms import TraineeSignUpForm


def signup(request):

    if request.method == "POST":
        form = TraineeSignUpForm(request.POST)

        if form.is_valid():
            form.save()

            return render(
                request,
                "accounts/signup.html",
                {
                    "form": TraineeSignUpForm(),
                    "success": "Account created successfully!"
                }
            )

    else:
        form = TraineeSignUpForm()

    return render(
        request,
        "accounts/signup.html",
        {"form": form}
    )


def user_login(request):

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()

            auth_login(request, user)

            return redirect("dashboard")

    else:
        form = AuthenticationForm(request)

    return render(
        request,
        "accounts/login.html",
        {"form": form}
    )

@require_POST
def user_logout(request):
    auth_logout(request)
    return redirect("home")