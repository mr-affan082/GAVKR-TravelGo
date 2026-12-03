import uuid
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from transport.models import Transport, Schedule, Seat


class Booking(models.Model):
    STATUS_CHOICES = [
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]

    booking_reference = models.CharField(max_length=24, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    
    # Contact info (supports guest booking or logged in profile)
    contact_name = models.CharField(max_length=120)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=15)
    
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='bookings')
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='bookings')
    journey_date = models.DateField(db_index=True)
    
    # Passenger Counts
    total_passengers = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    adult_count = models.PositiveIntegerField(default=1)
    teen_count = models.PositiveIntegerField(default=0)
    child_count = models.PositiveIntegerField(default=0)
    
    # Fare breakdown
    base_fare_per_seat = models.DecimalField(max_digits=8, decimal_places=2)
    passenger_fare_subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    service_fee = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('35.00'))
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='CONFIRMED', db_index=True)
    special_requests = models.TextField(blank=True)
    cancellation_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'

    def __str__(self):
        return f"{self.booking_reference} - {self.transport.service_name} ({self.journey_date})"

    @classmethod
    def generate_reference(cls):
        # Generates clean commercial booking reference like TRV-948271
        code = uuid.uuid4().hex[:6].upper()
        return f"TRV-{code}"

    @property
    def seat_numbers_display(self):
        seats = [p.seat.seat_number for p in self.passengers.all() if p.seat]
        return ", ".join(seats) if seats else "Unassigned"

    @property
    def can_cancel(self):
        return self.status == 'CONFIRMED'


class SeatReservation(models.Model):
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='reservations')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='seat_reservations')
    journey_date = models.DateField(db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Crucial for preventing duplicate bookings of the same seat on the same travel date
        unique_together = ('seat', 'journey_date')
        verbose_name = 'Seat Reservation'
        verbose_name_plural = 'Seat Reservations'

    def __str__(self):
        return f"Seat {self.seat.seat_number} on {self.journey_date} ({'Active' if self.is_active else 'Released'})"


class Passenger(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    CATEGORY_CHOICES = [
        ('ADULT', 'Adult (18+)'),
        ('TEENAGER', 'Teenager (12-17)'),
        ('CHILD', 'Child (2-11)'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passengers')
    seat = models.ForeignKey(Seat, on_delete=models.SET_NULL, null=True, blank=True, related_name='passengers')
    full_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=5, choices=GENDER_CHOICES)
    category = models.CharField(max_length=15, choices=CATEGORY_CHOICES, default='ADULT')
    phone_number = models.CharField(max_length=15, blank=True)
    fare = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ['id']
        verbose_name = 'Passenger'
        verbose_name_plural = 'Passengers'

    def __str__(self):
        return f"{self.full_name} ({self.get_category_display()}) - Seat {self.seat.seat_number if self.seat else 'N/A'}"


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('UPI', 'UPI (Google Pay, PhonePe, Paytm)'),
        ('CARD', 'Debit / Credit Card'),
        ('NETBANKING', 'Internet Banking'),
        ('WALLET', 'TravelGo Wallet'),
    ]

    STATUS_CHOICES = [
        ('SUCCESS', 'Payment Successful'),
        ('FAILED', 'Payment Failed'),
        ('REFUNDED', 'Refunded'),
    ]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    transaction_id = models.CharField(max_length=64, unique=True)
    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES, default='UPI')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SUCCESS')
    payment_gateway_response = models.CharField(max_length=255, default='SUCCESS_AUTH_200')
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'

    def __str__(self):
        return f"Payment {self.transaction_id} for {self.booking.booking_reference} - ₹{self.amount}"
