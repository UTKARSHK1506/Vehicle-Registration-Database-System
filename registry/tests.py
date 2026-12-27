from datetime import date, timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Vehicle, VehicleLog


class RideRegistryTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin@rideregistry.local',
            password='StrongPassword123!',
        )
        self.user_a = User.objects.create_user(
            username='alice',
            email='alice@rideregistry.local',
            password='StrongPassword123!',
            first_name='Alice',
            last_name='Smith',
        )
        self.user_b = User.objects.create_user(
            username='bob',
            email='bob@rideregistry.local',
            password='StrongPassword123!',
        )
        self.vehicle_a = Vehicle.objects.create(
            owner=self.user_a,
            vehicle_type='Car',
            brand='Hyundai',
            model_name='Creta',
            registration_number='MH12AB1234',
            engine_capacity=1498,
            fuel_type='Petrol',
            year_of_manufacture=2023,
            color='White',
            registration_date=date.today() - timedelta(days=30),
            insurance_expiry_date=date.today() + timedelta(days=335),
            status='Active',
            registered_owner_name='Alice Smith',
            owner_email='alice@rideregistry.local',
            owner_contact_number='9876543210',
            owner_address='Pune, MH',
        )
        self.vehicle_b = Vehicle.objects.create(
            owner=self.user_b,
            vehicle_type='Bike',
            brand='Yamaha',
            model_name='R15',
            registration_number='KA01XY9999',
            engine_capacity=155,
            fuel_type='Petrol',
            year_of_manufacture=2022,
            color='Blue',
            registration_date=date.today() - timedelta(days=60),
            insurance_expiry_date=date.today() + timedelta(days=300),
            status='Inactive',
            registered_owner_name='Bob Jones',
            owner_email='bob@rideregistry.local',
            owner_contact_number='9123456789',
            owner_address='Bengaluru, KA',
        )

    def test_public_pages_and_auth_redirects(self):
        home_resp = self.client.get(reverse('home'))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, 'Vehicle Registration. Simplified.')
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('register')).status_code, 200)
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}")

        self.client.force_login(self.user_a)
        auth_home = self.client.get(reverse('home'))
        self.assertRedirects(auth_home, reverse('dashboard'))

    def test_user_registration_creates_user_and_logs_in(self):
        resp = self.client.post(reverse('register'), {
            'username': 'charlie',
            'first_name': 'Charlie',
            'last_name': 'Brown',
            'email': 'charlie@rideregistry.local',
            'password1': 'ComplexPass987!',
            'password2': 'ComplexPass987!',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='charlie', email='charlie@rideregistry.local').exists())

    def test_dashboard_scoping_search_and_filters(self):
        self.client.force_login(self.user_a)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'MH12AB1234')
        self.assertNotContains(resp, 'KA01XY9999')

        self.client.force_login(self.admin_user)
        resp = self.client.get(reverse('dashboard'))
        self.assertContains(resp, 'MH12AB1234')
        self.assertContains(resp, 'KA01XY9999')

        resp_brand = self.client.get(reverse('dashboard'), {'brand': 'Hyundai'})
        self.assertContains(resp_brand, 'MH12AB1234')
        self.assertNotContains(resp_brand, 'KA01XY9999')

        resp_type = self.client.get(reverse('dashboard'), {'type': 'Bike'})
        self.assertContains(resp_type, 'KA01XY9999')
        self.assertNotContains(resp_type, 'MH12AB1234')

        resp_search = self.client.get(reverse('dashboard'), {'q': 'Creta', 'sort': 'brand'})
        self.assertContains(resp_search, 'MH12AB1234')
        self.assertNotContains(resp_search, 'KA01XY9999')

    def test_vehicle_crud_and_truck_brand_validation(self):
        self.client.force_login(self.user_a)
        resp = self.client.post(reverse('add_vehicle'), {
            'registered_owner_name': 'Alice Smith',
            'owner_email': 'alice@rideregistry.local',
            'owner_contact_number': '9876543210',
            'owner_address': 'Pune, MH',
            'vehicle_type': 'Truck',
            'brand': 'Tata Motors',
            'model_name': 'Prima',
            'registration_number': 'MH14TR5555',
            'engine_capacity': 5000,
            'fuel_type': 'Diesel',
            'year_of_manufacture': 2024,
            'color': 'Red',
            'registration_date': date.today().isoformat(),
            'insurance_expiry_date': (date.today() + timedelta(days=365)).isoformat(),
            'status': 'Active',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        created = Vehicle.objects.get(registration_number='MH14TR5555')
        self.assertEqual(created.brand, 'Tata Motors')
        self.assertTrue(VehicleLog.objects.filter(vehicle=created, action='Created').exists())

        # Detail & Edit
        self.assertEqual(self.client.get(reverse('vehicle_detail', args=[created.pk])).status_code, 200)
        edit_resp = self.client.post(reverse('edit_vehicle', args=[created.pk]), {
            'registered_owner_name': 'Alice Smith',
            'owner_email': 'alice@rideregistry.local',
            'owner_contact_number': '9876543210',
            'owner_address': 'Mumbai, MH',
            'vehicle_type': 'Truck',
            'brand': 'Tata Motors',
            'model_name': 'Prima LX',
            'registration_number': 'MH14TR5555',
            'engine_capacity': 5000,
            'fuel_type': 'Diesel',
            'year_of_manufacture': 2024,
            'color': 'Red',
            'registration_date': date.today().isoformat(),
            'insurance_expiry_date': (date.today() + timedelta(days=365)).isoformat(),
            'status': 'Inactive',
        })
        self.assertRedirects(edit_resp, reverse('dashboard'))
        created.refresh_from_db()
        self.assertEqual(created.model_name, 'Prima LX')
        self.assertEqual(created.status, 'Inactive')

        # Delete GET confirmation & POST delete
        self.assertEqual(self.client.get(reverse('delete_vehicle', args=[created.pk])).status_code, 200)
        del_resp = self.client.post(reverse('delete_vehicle', args=[created.pk]))
        self.assertRedirects(del_resp, reverse('dashboard'))
        self.assertFalse(Vehicle.objects.filter(pk=created.pk).exists())

    def test_ownership_isolation(self):
        self.client.force_login(self.user_a)
        self.assertEqual(self.client.get(reverse('vehicle_detail', args=[self.vehicle_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('edit_vehicle', args=[self.vehicle_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('delete_vehicle', args=[self.vehicle_b.pk])).status_code, 404)

    def test_user_management_permissions_and_actions(self):
        # Regular user forbidden
        self.client.force_login(self.user_a)
        self.assertEqual(self.client.get(reverse('user_management')).status_code, 403)
        self.assertEqual(self.client.post(reverse('toggle_user_active', args=[self.user_b.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('delete_user', args=[self.user_b.pk])).status_code, 403)

        # Admin can list, search, toggle, delete
        self.client.force_login(self.admin_user)
        resp = self.client.get(reverse('user_management'), {'q': 'alice'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'alice')
        self.assertNotContains(resp, 'bob')

        self.client.post(reverse('toggle_user_active', args=[self.user_b.pk]))
        self.user_b.refresh_from_db()
        self.assertFalse(self.user_b.is_active)

        # Admin cannot delete self
        self.client.post(reverse('delete_user', args=[self.admin_user.pk]))
        self.assertTrue(User.objects.filter(pk=self.admin_user.pk).exists())

        # Admin can delete user_b
        self.client.post(reverse('delete_user', args=[self.user_b.pk]))
        self.assertFalse(User.objects.filter(pk=self.user_b.pk).exists())
