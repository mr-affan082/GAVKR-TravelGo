from datetime import date, timedelta, time
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from transport.models import Location, Route, Transport, Schedule


class SearchAndCoreTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.mdu = Location.objects.create(name='Madurai', code='MDU', district='Madurai', is_major=True)
        self.mas = Location.objects.create(name='Chennai', code='MAS', district='Chennai', is_major=True)
        self.cbe = Location.objects.create(name='Coimbatore', code='CBE', district='Coimbatore', is_major=True)

        self.route_mdu_mas = Route.objects.create(
            origin=self.mdu, destination=self.mas, distance_km=460, estimated_duration_hours=7.5
        )
        self.route_mas_cbe = Route.objects.create(
            origin=self.mas, destination=self.cbe, distance_km=505, estimated_duration_hours=8.0
        )

        # Bus service
        self.bus = Transport.objects.create(
            route=self.route_mdu_mas,
            transport_type='BUS',
            service_name='SETC Ultra Deluxe AC',
            service_number='TN-58-1234',
            operator='SETC',
            vehicle_type='AC Seater',
            total_seats=40,
            base_fare=Decimal('450.00'),
            has_ac=True,
            is_sleeper=False,
            rating=4.6
        )
        self.bus_sched = Schedule.objects.create(
            transport=self.bus,
            departure_time=time(21, 30),
            arrival_time=time(5, 0),
            duration_text='07h 30m',
            boarding_point='Mattuthavani',
            dropping_point='Koyambedu'
        )

        # Train service
        self.train = Transport.objects.create(
            route=self.route_mdu_mas,
            transport_type='TRAIN',
            service_name='Pandian Superfast Express',
            service_number='12638',
            operator='Southern Railway',
            vehicle_type='Superfast Express',
            total_seats=60,
            base_fare=Decimal('320.00'),
            has_ac=True,
            is_sleeper=True,
            rating=4.8
        )
        self.train_sched = Schedule.objects.create(
            transport=self.train,
            departure_time=time(21, 20),
            arrival_time=time(5, 15),
            duration_text='07h 55m',
            boarding_point='Madurai Junction PF 1',
            dropping_point='Chennai Egmore PF 4'
        )

    def test_home_page_renders_successfully(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TRAVELGO')
        self.assertContains(response, 'Travel anywhere across Tamil Nadu')

    def test_search_origin_and_destination_returns_services(self):
        tomorrow = (date.today() + timedelta(days=1)).strftime('%Y-%m-%d')
        response = self.client.get(reverse('core:results'), {
            'origin': 'Madurai',
            'destination': 'Chennai',
            'date': tomorrow,
            'transport_type': 'ALL',
            'adults': '2',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SETC Ultra Deluxe AC')
        self.assertContains(response, 'Pandian Superfast Express')
        self.assertEqual(len(response.context['results']), 2)

    def test_search_filters_by_transport_type(self):
        tomorrow = (date.today() + timedelta(days=1)).strftime('%Y-%m-%d')
        # Bus only
        res_bus = self.client.get(reverse('core:results'), {
            'origin': 'Madurai',
            'destination': 'Chennai',
            'date': tomorrow,
            'transport_type': 'BUS',
        })
        self.assertEqual(res_bus.status_code, 200)
        self.assertEqual(len(res_bus.context['results']), 1)
        self.assertEqual(res_bus.context['results'][0]['transport'].transport_type, 'BUS')

        # Train only
        res_train = self.client.get(reverse('core:results'), {
            'origin': 'Madurai',
            'destination': 'Chennai',
            'date': tomorrow,
            'transport_type': 'TRAIN',
        })
        self.assertEqual(res_train.status_code, 200)
        self.assertEqual(len(res_train.context['results']), 1)
        self.assertEqual(res_train.context['results'][0]['transport'].transport_type, 'TRAIN')

    def test_same_origin_and_destination_error(self):
        response = self.client.get(reverse('core:results'), {
            'origin': 'Madurai',
            'destination': 'Madurai',
            'date': date.today().strftime('%Y-%m-%d'),
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Origin and destination cities cannot be the same')

    def test_no_unrelated_services_returned(self):
        # Searching Coimbatore -> Chennai should return 0 since we only have Madurai -> Chennai seeded
        response = self.client.get(reverse('core:results'), {
            'origin': 'Coimbatore',
            'destination': 'Chennai',
            'date': (date.today() + timedelta(days=1)).strftime('%Y-%m-%d'),
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['results']), 0)
