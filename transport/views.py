from datetime import date, datetime
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from .models import Location, Route, Transport, Schedule, Seat
from booking.models import SeatReservation


def seat_selection_view(request, schedule_id):
    schedule = get_object_or_404(
        Schedule.objects.select_related('transport', 'transport__route', 'transport__route__origin', 'transport__route__destination'),
        id=schedule_id,
        is_active=True
    )
    transport = schedule.transport

    # Parse and validate journey date
    date_str = request.GET.get('date', '')
    try:
        if date_str:
            journey_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            journey_date = date.today()
    except ValueError:
        journey_date = date.today()

    # Past date validation
    if journey_date < date.today():
        messages.error(request, "Selected journey date cannot be in the past.")
        return redirect('core:results')

    # Passenger breakdown
    try:
        adults = max(1, int(request.GET.get('adults', 1)))
        teens = max(0, int(request.GET.get('teens', 0)))
        children = max(0, int(request.GET.get('children', 0)))
    except ValueError:
        adults, teens, children = 1, 0, 0

    total_passengers = adults + teens + children

    # Get all active booked seats for this date
    booked_seat_ids = set(
        SeatReservation.objects.filter(
            seat__transport=transport,
            journey_date=journey_date,
            is_active=True
        ).values_list('seat_id', flat=True)
    )

    # Fetch all seats for the vehicle
    seats_qs = transport.seats.filter(is_active=True).order_by('deck', 'row_num', 'col_num')

    # Categorize seats by deck
    lower_deck_seats = []
    upper_deck_seats = []

    available_seats_count = 0
    for s in seats_qs:
        is_booked = s.id in booked_seat_ids
        if not is_booked:
            available_seats_count += 1
            
        seat_data = {
            'id': s.id,
            'seat_number': s.seat_number,
            'seat_type': s.seat_type,
            'seat_type_display': s.get_seat_type_display(),
            'deck': s.deck,
            'row_num': s.row_num,
            'col_num': s.col_num,
            'is_booked': is_booked,
        }
        if s.deck == 'UPPER':
            upper_deck_seats.append(seat_data)
        else:
            lower_deck_seats.append(seat_data)

    if available_seats_count < total_passengers:
        messages.warning(
            request,
            f"Only {available_seats_count} seats are available for this service on {journey_date.strftime('%d-%m-%Y')}."
        )

    # Fares calculation
    base_fare = float(transport.base_fare)
    adult_fare = base_fare
    teen_fare = round(base_fare * 0.85, 2)
    child_fare = round(base_fare * 0.60, 2)
    service_fee = 35.00

    context = {
        'schedule': schedule,
        'transport': transport,
        'route': transport.route,
        'journey_date': journey_date,
        'journey_date_str': journey_date.strftime('%Y-%m-%d'),
        'adults': adults,
        'teens': teens,
        'children': children,
        'total_passengers': total_passengers,
        'lower_deck_seats': lower_deck_seats,
        'upper_deck_seats': upper_deck_seats,
        'available_seats_count': available_seats_count,
        'base_fare': base_fare,
        'adult_fare': adult_fare,
        'teen_fare': teen_fare,
        'child_fare': child_fare,
        'service_fee': service_fee,
    }
    return render(request, 'transport/seat_selection.html', context)


def cities_search_api(request):
    """API endpoint for fast autocomplete of Tamil Nadu locations"""
    query = request.GET.get('q', '').strip()
    if query:
        locations = Location.objects.filter(name__icontains=query)[:10]
    else:
        locations = Location.objects.all()[:15]

    data = [
        {'id': loc.id, 'name': loc.name, 'code': loc.code, 'district': loc.district}
        for loc in locations
    ]
    return JsonResponse({'locations': data})
