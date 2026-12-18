from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from orders.services import get_or_create_cart

from .forms import ProfileForm, SignUpForm


def signup_view(request):
    """Register a new user account and preserve any guest cart items."""
    if request.user.is_authenticated:
        return redirect("store:product_list")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            get_or_create_cart(request)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("store:product_list")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile_view(request):
    """View and update the authenticated user's profile and shipping defaults."""
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile.html", {"form": form})
