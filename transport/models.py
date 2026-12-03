from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Location(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True, help_text="Station/City short code, e.g., MAS, MDU, CBE")
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100, default='Tamil Nadu')
    is_major = models.BooleanField(default=False, help_text="Flag for top transport hubs")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'

    def __str__(self):
        return f"{self.name} ({self.code})"


class Route(models.Model):
    origin = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='routes_as_origin')
    destination = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='routes_as_destination')
    distance_km = models.DecimalField(max_digits=6, decimal_places=1, help_text="Distance in kilometers")
    estimated_duration_hours = models.DecimalField(max_digits=4, decimal_places=2, help_text="Duration in decimal hours")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['origin__name', 'destination__name']
        unique_together = ('origin', 'destination')
        verbose_name = 'Route'
        verbose_name_plural = 'Routes'

    def __str__(self):
        return f"{self.origin.name} → {self.destination.name} ({self.distance_km} km)"


class Transport(models.Model):
    TRANSPORT_TYPES = [
        ('BUS', 'Bus'),
        ('TRAIN', 'Train'),
    ]

    transport_type = models.CharField(max_length=10, choices=TRANSPORT_TYPES, db_index=True)
    service_name = models.CharField(max_length=150, help_text="e.g. Pandian Superfast Express, TNSTC Ultra Deluxe")
    service_number = models.CharField(max_length=50, help_text="e.g. 12638, TN-58-N-9912")
    operator = models.CharField(max_length=120, help_text="e.g. Southern Railway, TNSTC, SETC, KPN Travels")
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='transports')
    
    # Class / Category
    vehicle_type = models.CharField(
        max_length=100,
        help_text="e.g. AC Sleeper (2+1), Non-AC Seater (2+2), 3rd AC (3A), Sleeper Class (SL)"
    )
    total_seats = models.PositiveIntegerField(default=40, validators=[MinValueValidator(10)])
    base_fare = models.DecimalField(max_digits=8, decimal_places=2, help_text="Base standard adult fare in INR")
    
    # Attributes for filtering
    has_ac = models.BooleanField(default=False)
    is_sleeper = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.4, validators=[MinValueValidator(1.0), MaxValueValidator(5.0)])
    amenities = models.CharField(max_length=255, blank=True, help_text="Comma-separated: Charging Point, Water Bottle, Blanket, Reading Light, WiFi")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['base_fare', 'service_name']
        verbose_name = 'Transport Service'
        verbose_name_plural = 'Transport Services'

    def __str__(self):
        return f"[{self.get_transport_type_display()}] {self.service_name} ({self.service_number}) - {self.route}"

    @property
    def amenities_list(self):
        if not self.amenities:
            return []
        return [item.strip() for item in self.amenities.split(',') if item.strip()]


class Schedule(models.Model):
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='schedules')
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    duration_text = models.CharField(max_length=30, help_text="Formatted duration, e.g. 07h 15m")
    boarding_point = models.CharField(max_length=150, help_text="e.g. Madurai Mattuthavani Bus Stand, MGR Central")
    dropping_point = models.CharField(max_length=150, help_text="e.g. Koyambedu CMBT, Egmore Railway Station")
    runs_daily = models.BooleanField(default=True)
    days_of_week = models.CharField(
        max_length=50, 
        default='Mon,Tue,Wed,Thu,Fri,Sat,Sun',
        help_text="Comma-separated abbreviations of operating days"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['departure_time']
        verbose_name = 'Schedule'
        verbose_name_plural = 'Schedules'

    def __str__(self):
        return f"{self.transport.service_name} | Dep: {self.departure_time.strftime('%H:%M')} | Arr: {self.arrival_time.strftime('%H:%M')}"

    def operates_on_weekday(self, weekday_name):
        # weekday_name: Mon, Tue, etc.
        days = [d.strip() for d in self.days_of_week.split(',')]
        return weekday_name in days or self.runs_daily


class Seat(models.Model):
    SEAT_TYPES = [
        ('WINDOW', 'Window'),
        ('AISLE', 'Aisle'),
        ('MIDDLE', 'Middle'),
        ('LOWER', 'Lower Berth'),
        ('MIDDLE_BERTH', 'Middle Berth'),
        ('UPPER', 'Upper Berth'),
        ('SIDE_LOWER', 'Side Lower'),
        ('SIDE_UPPER', 'Side Upper'),
    ]

    DECK_CHOICES = [
        ('LOWER', 'Lower Deck / Coach'),
        ('UPPER', 'Upper Deck'),
    ]

    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=15, help_text="e.g. A1, B2, 12, S1-24")
    seat_type = models.CharField(max_length=20, choices=SEAT_TYPES, default='WINDOW')
    deck = models.CharField(max_length=10, choices=DECK_CHOICES, default='LOWER')
    row_num = models.PositiveIntegerField(default=1)
    col_num = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['deck', 'row_num', 'col_num']
        unique_together = ('transport', 'seat_number')
        verbose_name = 'Seat'
        verbose_name_plural = 'Seats'

    def __str__(self):
        return f"{self.transport.service_number} - Seat {self.seat_number} ({self.get_seat_type_display()})"
