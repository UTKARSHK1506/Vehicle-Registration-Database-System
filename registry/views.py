from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST

from .models import Vehicle, VehicleLog
from .forms import VehicleForm, RegisterForm


def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    stats = {
        'total_vehicles': Vehicle.objects.count(),
        'total_users': User.objects.count(),
    }

    return render(request, 'registry/home.html', {
        'stats': stats,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome to RideRegistry!')
            return redirect('dashboard')
        messages.error(request, 'Please correct the errors below to complete registration.')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    admin_user = is_admin(request.user)
    if admin_user:
        base_qs = Vehicle.objects.all()
        stats = {
            'total_vehicles': base_qs.count(),
            'active_vehicles': base_qs.filter(status='Active').count(),
            'total_users': User.objects.count(),
        }
    else:
        base_qs = Vehicle.objects.filter(owner=request.user)
        stats = {
            'total_vehicles': base_qs.count(),
            'active_vehicles': base_qs.filter(status='Active').count(),
            'total_users': None,
        }

    vehicles_qs = base_qs.select_related('owner')

    query = request.GET.get('q', '').strip()
    filter_brand = request.GET.get('brand', '').strip()
    filter_type = request.GET.get('type', '').strip()
    sort_by = request.GET.get('sort', '-created_at').strip()

    allowed_sorts = {
        '-created_at': '-created_at',
        'created_at': 'created_at',
        'brand': 'brand',
        '-brand': '-brand',
        '-registration_date': '-registration_date',
        'registration_date': 'registration_date',
        'status': 'status',
    }
    order_field = allowed_sorts.get(sort_by, '-created_at')

    if query:
        vehicles_qs = vehicles_qs.filter(
            Q(brand__icontains=query) |
            Q(model_name__icontains=query) |
            Q(registration_number__icontains=query) |
            Q(registered_owner_name__icontains=query)
        )

    if filter_brand:
        vehicles_qs = vehicles_qs.filter(brand__iexact=filter_brand)

    if filter_type:
        vehicles_qs = vehicles_qs.filter(vehicle_type__iexact=filter_type)

    vehicles_qs = vehicles_qs.order_by(order_field)

    paginator = Paginator(vehicles_qs, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    brands_available = base_qs.values_list('brand', flat=True).distinct().order_by('brand')
    types_available = base_qs.values_list('vehicle_type', flat=True).distinct().order_by('vehicle_type')

    context = {
        'vehicles': page_obj,
        'stats': stats,
        'is_admin': admin_user,
        'brands_available': brands_available,
        'types_available': types_available,
        'current_q': query,
        'current_brand': filter_brand,
        'current_type': filter_type,
        'current_sort': sort_by if sort_by in allowed_sorts else '-created_at',
        'has_filters': bool(query or filter_brand or filter_type or (sort_by and sort_by != '-created_at')),
    }

    return render(request, 'registry/dashboard.html', context)


@login_required
def add_vehicle(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.owner = request.user
            vehicle.save()

            VehicleLog.objects.create(
                vehicle=vehicle,
                action='Created',
                performed_by=request.user,
            )

            messages.success(request, f'Vehicle {vehicle.registration_number} registered successfully.')
            return redirect('dashboard')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = VehicleForm(user=request.user)

    return render(request, 'registry/vehicle_form.html', {
        'form': form,
        'title': 'Add Vehicle',
        'is_admin': is_admin(request.user),
    })


@login_required
def edit_vehicle(request, pk):
    if is_admin(request.user):
        vehicle = get_object_or_404(Vehicle, pk=pk)
    else:
        vehicle = get_object_or_404(Vehicle, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = VehicleForm(request.POST, request.FILES, instance=vehicle, user=request.user)
        if form.is_valid():
            vehicle = form.save(commit=False)
            if not is_admin(request.user):
                vehicle.owner = request.user
            vehicle.save()

            VehicleLog.objects.create(
                vehicle=vehicle,
                action='Updated',
                performed_by=request.user,
            )

            messages.success(request, f'Vehicle {vehicle.registration_number} updated successfully.')
            return redirect('dashboard')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = VehicleForm(instance=vehicle, user=request.user)

    return render(request, 'registry/vehicle_form.html', {
        'form': form,
        'title': 'Edit Vehicle',
        'vehicle': vehicle,
        'is_admin': is_admin(request.user),
    })


@login_required
def delete_vehicle(request, pk):
    if is_admin(request.user):
        vehicle = get_object_or_404(Vehicle, pk=pk)
    else:
        vehicle = get_object_or_404(Vehicle, pk=pk, owner=request.user)

    if request.method == 'POST':
        reg_no = vehicle.registration_number
        vehicle.delete()
        messages.success(request, f'Vehicle {reg_no} deleted successfully.')
        return redirect('dashboard')

    return render(request, 'registry/vehicle_confirm_delete.html', {
        'vehicle': vehicle,
        'is_admin': is_admin(request.user),
    })


@login_required
def vehicle_detail(request, pk):
    if is_admin(request.user):
        vehicle = get_object_or_404(Vehicle, pk=pk)
    else:
        vehicle = get_object_or_404(Vehicle, pk=pk, owner=request.user)

    logs = vehicle.logs.all().order_by('-action_date')

    return render(request, 'registry/vehicle_detail.html', {
        'vehicle': vehicle,
        'logs': logs,
        'is_admin': is_admin(request.user),
    })


@login_required
def user_management(request):
    if not is_admin(request.user):
        raise PermissionDenied("You do not have permission to access user management.")

    users_qs = User.objects.all().order_by('-date_joined')
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if query:
        users_qs = users_qs.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    if status_filter == 'active':
        users_qs = users_qs.filter(is_active=True)
    elif status_filter == 'inactive':
        users_qs = users_qs.filter(is_active=False)
    elif status_filter == 'admin':
        users_qs = users_qs.filter(Q(is_superuser=True) | Q(groups__name='Admin')).distinct()

    return render(request, 'registry/user_management.html', {
        'users': users_qs,
        'current_q': query,
        'current_status': status_filter,
        'total_users_count': User.objects.count(),
        'active_users_count': User.objects.filter(is_active=True).count(),
        'is_admin': True,
    })


@login_required
@require_POST
def toggle_user_active(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied("You do not have permission to perform this action.")

    target_user = get_object_or_404(User, pk=pk)
    if target_user.pk == request.user.pk:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('user_management')

    if target_user.is_superuser and target_user.is_active and User.objects.filter(is_superuser=True, is_active=True).count() <= 1:
        messages.error(request, 'Cannot deactivate the last active superuser.')
        return redirect('user_management')

    target_user.is_active = not target_user.is_active
    target_user.save(update_fields=['is_active'])
    state_label = 'activated' if target_user.is_active else 'deactivated'
    messages.success(request, f'User "{target_user.username}" has been {state_label}.')
    return redirect('user_management')


@login_required
@require_POST
def delete_user(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied("You do not have permission to perform this action.")

    target_user = get_object_or_404(User, pk=pk)
    if target_user.pk == request.user.pk:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('user_management')

    if target_user.is_superuser and User.objects.filter(is_superuser=True).count() <= 1:
        messages.error(request, 'Cannot delete the last superuser.')
        return redirect('user_management')

    username = target_user.username
    target_user.delete()
    messages.success(request, f'User "{username}" has been deleted.')
    return redirect('user_management')
