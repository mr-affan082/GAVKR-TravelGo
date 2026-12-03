from datetime import date, timedelta, time
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from transport.models import Location, Route, Transport, Schedule, Seat
from booking.models import Booking, SeatReservation, Passenger, Payment


class BookingAndSeatSelectionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='booker', email='booker@example.com', password='password123')
        
        self.mdu = Location.objects.create(name='Madurai', code='MDU', district='Madurai')
        self.mas = Location.objects.create(name='Chennai', code='MAS', district='Chennai')
        self.route = Route.objects.create(origin=self.mdu, destination=self.mas, distance_km=460, estimated_duration_hours=7.5)
        
        self.transport = Transport.objects.create(
            route=self.route,
            transport_type='BUS',
            service_name='KPN AC Sleeper',
            service_number='KPN-101',
            operator='KPN Travels',
            vehicle_type='AC Sleeper (2+1)',
            total_seats=6,
            base_fare=Decimal('500.00'),
            has_ac=True,
            is_sleeper=True,
            rating=4.7
        )
        self.schedule = Schedule.objects.create(
            transport=self.transport,
            departure_time=time(22, 0),
            arrival_time=time(6, 0),
            duration_text='08h 00m',
            boarding_point='Periyar Bus Stand',
            dropping_point='Koyambedu Omni Bus Stand'
        )

        # Create 6 seats: A1, A2, A3, B1, B2, B3
        self.seats = []
        for i, num in enumerate(['A1', 'A2', 'A3', 'B1', 'B2', 'B3']):
            s = Seat.objects.create(
                transport=self.transport,
                seat_number=num,
                seat_type='SLEEPER',
                deck='LOWER',
                row_num=1 if i < 3 else 2,
                col_num=(i % 3) + 1
            )
            self.seats.append(s)

        self.journey_date = date.today() + timedelta(days=2)
        self.journey_date_str = self.journey_date.strftime('%Y-%m-%d')

    def test_seat_selection_page_loads_with_available_seats(self):
        url = reverse('transport:seat_selection', args=[self.schedule.id])
        response = self.client.get(f"{url}?date={self.journey_date_str}&adults=2")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'KPN AC Sleeper')
        self.assertContains(response, 'A1')
        self.assertContains(response, 'A2')
        self.assertEqual(response.context['available_seats_count'], 6)

    def test_booked_seats_reflected_as_unavailable(self):
        # Pre-reserve seat A1 for this date
        dummy_booking = Booking.objects.create(
            booking_reference='TEST-123456',
            contact_name='Existing Booker',
            contact_email='existing@example.com',
            contact_phone='9840100000',
            transport=self.transport,
            schedule=self.schedule,
            journey_date=self.journey_date,
            total_passengers=1,
            adult_count=1,
            teen_count=0,
            child_count=0,
            base_fare_per_seat=Decimal('500.00'),
            passenger_fare_subtotal=Decimal('500.00'),
            service_fee=Decimal('35.00'),
            total_amount=Decimal('535.00'),
            status='CONFIRMED'
        )
        SeatReservation.objects.create(
            seat=self.seats[0], # A1
            booking=dummy_booking,
            journey_date=self.journey_date,
            is_active=True
        )

        url = reverse('transport:seat_selection', args=[self.schedule.id])
        response = self.client.get(f"{url}?date={self.journey_date_str}&adults=1")
        self.assertEqual(response.status_code, 200)
        # Should now have 5 available seats
        self.assertEqual(response.context['available_seats_count'], 5)

    def test_passenger_details_submission_creates_booking_and_payment(self):
        self.client.login(username='booker', password='password123')
        seat1 = self.seats[1] # A2
        seat2 = self.seats[2] # A3

        post_url = reverse('booking:passenger_details', args=[self.schedule.id])
        post_data = {
            'date': self.journey_date_str,
            'adults': '1',
            'teens': '1',
            'children': '0',
            'seats': f"{seat1.id},{seat2.id}",
            'submit_booking': '1',
            'contact_name': 'Ramesh Kannan',
            'contact_email': 'ramesh@example.com',
            'contact_phone': '9840112345',
            'passenger_1_name': 'Ramesh Kannan',
            'passenger_1_age': '34',
            'passenger_1_gender': 'M',
            'passenger_1_phone': '9840112345',
            'passenger_2_name': 'Suresh Kannan',
            'passenger_2_age': '14',
            'passenger_2_gender': 'M',
            'passenger_2_phone': '9840112345',
        }

        response = self.client.post(post_url, post_data)
        self.assertEqual(response.status_code, 302)
        
        # Check booking created
        booking = Booking.objects.get(contact_email='ramesh@example.com')
        self.assertEqual(booking.status, 'CONFIRMED')
        self.assertEqual(booking.total_passengers, 2)
        self.assertEqual(booking.passengers.count(), 2)

        # Check seats reserved
        self.assertTrue(SeatReservation.objects.filter(seat=seat1, journey_date=self.journey_date, is_active=True).exists())
        self.assertTrue(SeatReservation.objects.filter(seat=seat2, journey_date=self.journey_date, is_active=True).exists())

        # Complete payment simulation
        pay_url = reverse('booking:payment_gateway', args=[booking.booking_reference])
        pay_response = self.client.post(pay_url, {'payment_method': 'UPI'})
        self.assertEqual(pay_response.status_code, 302)

        payment = Payment.objects.get(booking=booking)
        self.assertEqual(payment.status, 'SUCCESS')
        self.assertEqual(payment.payment_method, 'UPI')

        # Check ticket renders
        ticket_url = reverse('booking:ticket', args=[booking.booking_reference])
        ticket_res = self.client.get(ticket_url)
        self.assertEqual(ticket_res.status_code, 200)
        self.assertContains(ticket_res, booking.booking_reference)
        self.assertContains(ticket_res, 'Ramesh Kannan')
        self.assertContains(ticket_res, 'Suresh Kannan')

    def test_cancel_booking_releases_seats(self):
        # Create a booking
        booking = Booking.objects.create(
            booking_reference='CANCEL-999',
            contact_name='Test Cancel',
            contact_email='cancel@example.com',
            contact_phone='9840100000',
            transport=self.transport,
            schedule=self.schedule,
            journey_date=self.journey_date,
            total_passengers=1,
            adult_count=1,
            teen_count=0,
            child_count=0,
            base_fare_per_seat=Decimal('500.00'),
            passenger_fare_subtotal=Decimal('500.00'),
            service_fee=Decimal('35.00'),
            total_amount=Decimal('535.00'),
            status='CONFIRMED'
        )
        SeatReservation.objects.create(
            seat=self.seats[3], # B1
            booking=booking,
            journey_date=self.journey_date,
            is_active=True
        )

        cancel_url = reverse('booking:cancel_booking', args=[booking.booking_reference])
        response = self.client.post(cancel_url, {'reason': 'Change in plans'})
        self.assertEqual(response.status_code, 302)

        booking.refresh_from_db()
        self.assertEqual(booking.status, 'CANCELLED')
        
        # Seat reservation should now be inactive (released)
        res = SeatReservation.objects.get(seat=self.seats[3], booking=booking)
        self.assertFalse(res.is_active)
