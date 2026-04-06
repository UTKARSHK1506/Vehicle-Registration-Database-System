from django import forms
from .models import Vehicle

class VehicleForm(forms.ModelForm):
    BRAND_SUGGESTIONS = {
        'Car': [
            'Hyundai',
            'Maruti Suzuki',
            'Tata',
            'Mahindra',
            'Toyota',
            'Honda',
            'Kia',
            'Skoda',
            'Volkswagen',
        ],
        'Bike': [
            'Yamaha',
            'Honda',
            'Bajaj',
            'TVS',
            'Royal Enfield',
            'KTM',
            'Suzuki',
            'Hero',
        ],
        'Truck': [],
    }

    class Meta:
        model = Vehicle
        fields = ['registered_owner_name', 'owner_email', 'owner_contact_number', 'owner_address', 'vehicle_type', 'brand', 'model_name', 'registration_number', 'engine_capacity', 'fuel_type', 'year_of_manufacture', 'color', 'registration_date', 'insurance_expiry_date', 'status']
        widgets = {
            'registered_owner_name': forms.TextInput(attrs={'placeholder': 'Enter owner name'}),
            'owner_email': forms.EmailInput(attrs={'placeholder': 'Enter owner email'}),
            'owner_contact_number': forms.TextInput(attrs={'placeholder': 'Enter owner phone number'}),
            'owner_address': forms.Textarea(attrs={'placeholder': 'Enter owner address', 'rows': 2}),
            'model_name': forms.TextInput(attrs={'placeholder': 'Enter vehicle name'}),
            'registration_number': forms.TextInput(attrs={'placeholder': 'Enter registration number'}),
            'engine_capacity': forms.NumberInput(attrs={'placeholder': 'Enter engine capacity'}),
            'registration_date': forms.DateInput(attrs={'type': 'date'}),
            'insurance_expiry_date': forms.DateInput(attrs={'type': 'date'}),
            'brand': forms.Select(attrs={'id': 'id_brand_selector', 'class': 'form-select'}),
            'vehicle_type': forms.Select(attrs={'id': 'id_vehicle_type_selector'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super(VehicleForm, self).__init__(*args, **kwargs)

        self.fields['vehicle_type'].choices = [
            ('Car', 'Car'),
            ('Bike', 'Bike'),
            ('Truck', 'Truck'),
        ]

        selected_type = None
        if self.is_bound:
            selected_type = self.data.get('vehicle_type')
        elif self.instance and self.instance.pk:
            selected_type = self.instance.vehicle_type

        brand_choices = [('', 'Select brand')]
        for brand in self.BRAND_SUGGESTIONS.get(selected_type, []):
            brand_choices.append((brand, brand))

        current_brand = ''
        if self.is_bound:
            current_brand = self.data.get('brand', '')
        elif self.instance and self.instance.pk:
            current_brand = self.instance.brand

        if current_brand and all(choice[0] != current_brand for choice in brand_choices):
            brand_choices.append((current_brand, current_brand))

        self.fields['brand'].choices = brand_choices

