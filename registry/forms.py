from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Vehicle


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Last name'}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm your password'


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
        'Truck': [
            'Tata Motors',
            'Ashok Leyland',
            'Eicher',
            'BharatBenz',
            'Mahindra Truck',
        ],
    }

    class Meta:
        model = Vehicle
        fields = [
            'registered_owner_name',
            'owner_email',
            'owner_contact_number',
            'owner_address',
            'vehicle_type',
            'brand',
            'model_name',
            'registration_number',
            'engine_capacity',
            'fuel_type',
            'year_of_manufacture',
            'color',
            'registration_date',
            'insurance_expiry_date',
            'status',
        ]
        widgets = {
            'registered_owner_name': forms.TextInput(attrs={'placeholder': 'Full name of registered owner'}),
            'owner_email': forms.EmailInput(attrs={'placeholder': 'owner@example.com'}),
            'owner_contact_number': forms.TextInput(attrs={'placeholder': '+91 98765 43210'}),
            'owner_address': forms.Textarea(attrs={'placeholder': 'Street, city, state, postal code', 'rows': 2}),
            'model_name': forms.TextInput(attrs={'placeholder': 'e.g. Creta, Swift, Classic 350'}),
            'registration_number': forms.TextInput(attrs={'placeholder': 'e.g. MH12AB1234'}),
            'engine_capacity': forms.NumberInput(attrs={'placeholder': 'e.g. 1498'}),
            'year_of_manufacture': forms.NumberInput(attrs={'placeholder': 'e.g. 2024', 'min': 1900}),
            'color': forms.TextInput(attrs={'placeholder': 'e.g. Pearl White'}),
            'registration_date': forms.DateInput(attrs={'type': 'date'}),
            'insurance_expiry_date': forms.DateInput(attrs={'type': 'date'}),
            'brand': forms.Select(attrs={'id': 'id_brand_selector', 'class': 'form-select'}),
            'vehicle_type': forms.Select(attrs={'id': 'id_vehicle_type_selector', 'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        self.fields['vehicle_type'].choices = [
            ('', 'Select vehicle type'),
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
