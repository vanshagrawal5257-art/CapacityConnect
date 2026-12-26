from django.shortcuts import render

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