from django.contrib import admin
from .models import Location, Route, Transport, Schedule, Seat


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'district', 'state', 'is_major']
    search_fields = ['name', 'code', 'district']
    list_filter = ['is_major', 'district']


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['origin', 'destination', 'distance_km', 'estimated_duration_hours', 'is_active']
    search_fields = ['origin__name', 'destination__name']
    list_filter = ['is_active', 'origin', 'destination']


class ScheduleInline(admin.TabularInline):
    model = Schedule
    extra = 1


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0
    fields = ['seat_number', 'seat_type', 'deck', 'row_num', 'col_num', 'is_active']
    readonly_fields = ['seat_number']
    can_delete = False


@admin.register(Transport)
class TransportAdmin(admin.ModelAdmin):
    list_display = ['service_name', 'service_number', 'transport_type', 'operator', 'route', 'vehicle_type', 'base_fare', 'rating', 'is_active']
    search_fields = ['service_name', 'service_number', 'operator', 'route__origin__name', 'route__destination__name']
    list_filter = ['transport_type', 'operator', 'has_ac', 'is_sleeper', 'is_active']
    inlines = [ScheduleInline]


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['transport', 'departure_time', 'arrival_time', 'duration_text', 'boarding_point', 'dropping_point', 'runs_daily', 'is_active']
    search_fields = ['transport__service_name', 'transport__service_number', 'boarding_point', 'dropping_point']
    list_filter = ['runs_daily', 'is_active']


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ['transport', 'seat_number', 'seat_type', 'deck', 'row_num', 'col_num', 'is_active']
    search_fields = ['transport__service_name', 'transport__service_number', 'seat_number']
    list_filter = ['deck', 'seat_type', 'is_active']
