from django.contrib import admin
from .models import Vehicle, VehicleLog

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'brand', 'model_name', 'owner', 'status')
    search_fields = ('registration_number', 'brand', 'owner__username')
    list_filter = ('vehicle_type', 'status', 'fuel_type')

@admin.register(VehicleLog)
class VehicleLogAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'action', 'action_date', 'performed_by')
    list_filter = ('action',)
