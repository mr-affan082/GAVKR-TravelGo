from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, LoginForm, ProfileUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('booking:my_bookings')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to TRAVELGO, {user.first_name or user.username}! Your account has been registered.")
            next_url = request.GET.get('next') or 'booking:my_bookings'
            return redirect(next_url)
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('booking:my_bookings')

    next_url = request.GET.get('next') or request.POST.get('next') or 'booking:my_bookings'

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username'].strip()
            password = form.cleaned_data['password']

            # Try authenticating directly with username, then email
            user = authenticate(request, username=username_or_email, password=password)
            if user is None:
                # Check by email lookup
                from django.contrib.auth.models import User
                try:
                    user_obj = User.objects.get(email__iexact=username_or_email)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect(next_url)
            else:
                messages.error(request, "Invalid username/email or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out of TRAVELGO.")
    return redirect('core:home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been updated successfully.")
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    total_bookings = request.user.bookings.count()
    active_trips = request.user.bookings.filter(status='CONFIRMED').count()

    return render(request, 'accounts/profile.html', {
        'form': form,
        'total_bookings': total_bookings,
        'active_trips': active_trips,
    })
