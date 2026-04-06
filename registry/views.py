from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.models import User

from .models import Vehicle, VehicleLog
from .forms import VehicleForm


def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


def home(request):
    recent_vehicles = Vehicle.objects.filter(status='Active').order_by('-created_at')[:4]

    query = request.GET.get('q')
    if query:
        recent_vehicles = Vehicle.objects.filter(
            Q(brand__icontains=query) |
            Q(model_name__icontains=query)
        ).order_by('-created_at')[:8]

    stats = {
        'total_vehicles': Vehicle.objects.count(),
        'total_users': User.objects.count()
    }

    return render(request, 'registry/home.html', {
        'recent_vehicles': recent_vehicles,
        'stats': stats
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('dashboard')

    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):

    if is_admin(request.user):
        vehicles_qs = Vehicle.objects.all().order_by('-created_at')

        stats = {
            'total_vehicles': vehicles_qs.count(),
            'active_vehicles': vehicles_qs.filter(status='Active').count(),
            'total_users': User.objects.count()
        }

    else:
        vehicles_qs = Vehicle.objects.filter(owner=request.user).order_by('-created_at')

        stats = {
            'total_vehicles': vehicles_qs.count(),
            'active_vehicles': vehicles_qs.filter(status='Active').count(),
            'total_users': None
        }

    query = request.GET.get('q')
    filter_brand = request.GET.get('brand')
    filter_type = request.GET.get('type')

    if query:
        vehicles_qs = vehicles_qs.filter(
            Q(brand__icontains=query) |
            Q(model_name__icontains=query) |
            Q(registration_number__icontains=query)
        )

    if filter_brand:
        vehicles_qs = vehicles_qs.filter(brand__iexact=filter_brand)

    if filter_type:
        vehicles_qs = vehicles_qs.filter(vehicle_type__iexact=filter_type)

    paginator = Paginator(vehicles_qs, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    form = VehicleForm(user=request.user)

    brands_available = Vehicle.objects.values_list('brand', flat=True).distinct()
    types_available = Vehicle.objects.values_list('vehicle_type', flat=True).distinct()

    context = {
        'vehicles': page_obj,
        'stats': stats,
        'form': form,
        'is_admin': is_admin(request.user),
        'brands_available': brands_available,
        'types_available': types_available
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
                performed_by=request.user
            )

            messages.success(request, 'Vehicle added successfully.')
            return redirect('dashboard')

    else:
        form = VehicleForm(user=request.user)

    return render(request, 'registry/vehicle_form.html', {
        'form': form,
        'title': 'Add Vehicle'
    })


@login_required
def edit_vehicle(request, pk):

    if is_admin(request.user):
        vehicle = get_object_or_404(Vehicle, pk=pk)
    else:
        vehicle = get_object_or_404(Vehicle, pk=pk, owner=request.user)

    form = VehicleForm(
        request.POST or None,
        request.FILES or None,
        instance=vehicle,
        user=request.user
    )

    if request.method == 'POST' and form.is_valid():

        vehicle = form.save(commit=False)

        if not is_admin(request.user):
            vehicle.owner = request.user

        vehicle.save()

        VehicleLog.objects.create(
            vehicle=vehicle,
            action='Updated',
            performed_by=request.user
        )

        messages.success(request, 'Vehicle updated successfully.')
        return redirect('dashboard')

    return render(request, 'registry/vehicle_form.html', {
        'form': form,
        'title': 'Edit Vehicle',
        'vehicle': vehicle
    })


@login_required
def delete_vehicle(request, pk):

    if is_admin(request.user):
        vehicle = get_object_or_404(Vehicle, pk=pk)
    else:
        vehicle = get_object_or_404(Vehicle, pk=pk, owner=request.user)

    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, 'Vehicle deleted successfully.')
        return redirect('dashboard')

    return render(request, 'registry/vehicle_confirm_delete.html', {
        'vehicle': vehicle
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
        'logs': logs
    })


@user_passes_test(is_admin)
def user_management(request):

    users = User.objects.all()

    return render(request, 'registry/user_management.html', {
        'users': users
    })