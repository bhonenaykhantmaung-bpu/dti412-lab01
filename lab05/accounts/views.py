from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .forms import CustomUserRegistrationForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# Challenge B: Registration Page
def register(request):
    if request.method == 'POST':
        form = CustomUserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created! Please log in.")
            return redirect('login')
    else:
        form = CustomUserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


# Challenge A: Profile Page
@login_required
def profile(request):
    groups = list(request.user.groups.values_list('name', flat=True))
    if request.user.is_superuser and 'Admin' not in groups:
        groups.append('Admin')
    assigned_role = ', '.join(groups) if groups else 'No Role Assigned'
    return render(request, 'accounts/profile.html', {
        'user': request.user,
        'assigned_role': assigned_role,
    })


# Challenge C: Dynamic Dashboard
@login_required
def dashboard(request):
    user = request.user
    is_admin = user.is_superuser or user.groups.filter(name='Admin').exists()
    is_lecturer = user.groups.filter(name='Lecturer').exists()
    is_student = user.groups.filter(name='Student').exists()

    context = {
        'user': user,
        'is_admin': is_admin,
        'is_lecturer': is_lecturer,
        'is_student': is_student,
        'my_requests': InternshipRequest.objects.filter(student=user) if is_student else None,
        'request_form': InternshipRequestForm() if is_student else None,
        'review_queue': InternshipRequest.objects.all() if (is_lecturer or is_admin) else None,
        'all_users': CustomUser.objects.all() if is_admin else None,
    }
    return render(request, 'accounts/dashboard.html', context)


# Challenge D: Student Request Creation
@login_required
def create_internship_request(request):
    if not request.user.groups.filter(name='Student').exists():
        raise PermissionDenied

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship_req = form.save(commit=False)
            internship_req.student = request.user
            internship_req.save()
            messages.success(request, "Internship request submitted.")
    return redirect('dashboard')


# Challenge D: Lecturer Evaluation & Approval Controls
@login_required
def evaluate_internship_request(request, pk):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied

    internship_req = get_object_or_404(InternshipRequest, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            internship_req.status = 'APPROVED'
            internship_req.save()
            messages.success(request, f"Approved {internship_req.student.username}'s request.")
        elif action == 'reject':
            internship_req.status = 'REJECTED'
            internship_req.save()
            messages.info(request, f"Rejected {internship_req.student.username}'s request.")
    return redirect('dashboard')


@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    return render(request, 'accounts/lecturer_dashboard.html')