from django.contrib import admin
from .models import Booking, SeatReservation, Passenger, Payment


class PassengerInline(admin.TabularInline):
    model = Passenger
    extra = 0
    fields = ['full_name', 'age', 'gender', 'category', 'seat', 'fare']


class SeatReservationInline(admin.TabularInline):
    model = SeatReservation
    extra = 0
    fields = ['seat', 'journey_date', 'is_active']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'booking_reference', 'user', 'contact_name', 'contact_phone',
        'transport', 'journey_date', 'total_passengers', 'total_amount', 'status', 'created_at'
    ]
    search_fields = ['booking_reference', 'contact_name', 'contact_email', 'contact_phone', 'transport__service_name']
    list_filter = ['status', 'journey_date', 'transport__transport_type', 'created_at']
    inlines = [PassengerInline, SeatReservationInline]


@admin.register(Passenger)
class PassengerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'booking', 'category', 'seat', 'age', 'gender', 'fare']
    search_fields = ['full_name', 'booking__booking_reference']
    list_filter = ['category', 'gender']


@admin.register(SeatReservation)
class SeatReservationAdmin(admin.ModelAdmin):
    list_display = ['seat', 'booking', 'journey_date', 'is_active', 'created_at']
    search_fields = ['seat__seat_number', 'booking__booking_reference']
    list_filter = ['is_active', 'journey_date']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'booking', 'payment_method', 'amount', 'status', 'paid_at']
    search_fields = ['transaction_id', 'booking__booking_reference']
    list_filter = ['status', 'payment_method']
