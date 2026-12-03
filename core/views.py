from datetime import date, datetime, timedelta, time
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from transport.models import Location, Route, Transport, Schedule, Seat
from booking.models import SeatReservation


def home_view(request):
    locations = Location.objects.all().order_by('name')
    major_locations = locations.filter(is_major=True)

    today_str = date.today().strftime('%Y-%m-%d')
    default_date_str = (date.today() + timedelta(days=1)).strftime('%Y-%m-%d')

    # Popular Tamil Nadu routes for quick search chips
    popular_routes = [
        {'from': 'Madurai', 'to': 'Chennai', 'dist': '460 km', 'bus_fare': '450', 'train_fare': '320', 'time': '7h 30m'},
        {'from': 'Chennai', 'to': 'Coimbatore', 'dist': '505 km', 'bus_fare': '475', 'train_fare': '310', 'time': '7h 45m'},
        {'from': 'Coimbatore', 'to': 'Madurai', 'dist': '215 km', 'bus_fare': '220', 'train_fare': '150', 'time': '4h 15m'},
        {'from': 'Tenkasi', 'to': 'Chennai', 'dist': '615 km', 'bus_fare': '580', 'train_fare': '380', 'time': '10h 30m'},
        {'from': 'Tirunelveli', 'to': 'Chennai', 'dist': '625 km', 'bus_fare': '600', 'train_fare': '390', 'time': '9h 30m'},
        {'from': 'Salem', 'to': 'Chennai', 'dist': '345 km', 'bus_fare': '380', 'train_fare': '220', 'time': '5h 30m'},
    ]

    context = {
        'locations': locations,
        'major_locations': major_locations,
        'today_str': today_str,
        'default_date_str': default_date_str,
        'popular_routes': popular_routes,
    }
    return render(request, 'core/home.html', context)


def results_view(request):
    origin_query = request.GET.get('origin', '').strip()
    destination_query = request.GET.get('destination', '').strip()
    date_str = request.GET.get('date', '').strip()
    transport_type = request.GET.get('transport_type', 'ALL').upper()

    # Passenger counts
    try:
        adults = max(1, int(request.GET.get('adults', 1)))
        teens = max(0, int(request.GET.get('teens', 0)))
        children = max(0, int(request.GET.get('children', 0)))
    except (ValueError, TypeError):
        adults, teens, children = 1, 0, 0

    total_passengers = adults + teens + children

    # Filter params
    time_slot = request.GET.get('time_slot', 'all')
    filter_ac = request.GET.get('ac', '')
    filter_sleeper = request.GET.get('sleeper', '')
    filter_operator = request.GET.get('operator', '').strip()
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    sort_by = request.GET.get('sort', 'cheapest')

    # Date validation
    today = date.today()
    if date_str:
        try:
            journey_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            journey_date = today + timedelta(days=1)
    else:
        journey_date = today + timedelta(days=1)

    if journey_date < today:
        messages.error(request, "Past journey dates are invalid. Please select a valid future date.")
        journey_date = today

    locations = Location.objects.all().order_by('name')
    origin_loc = None
    dest_loc = None

    # Resolve origin and destination
    if origin_query:
        if origin_query.isdigit():
            origin_loc = Location.objects.filter(id=int(origin_query)).first()
        else:
            origin_loc = Location.objects.filter(Q(name__iexact=origin_query) | Q(code__iexact=origin_query)).first()

    if destination_query:
        if destination_query.isdigit():
            dest_loc = Location.objects.filter(id=int(destination_query)).first()
        else:
            dest_loc = Location.objects.filter(Q(name__iexact=destination_query) | Q(code__iexact=destination_query)).first()

    # Friendly validations
    if not origin_loc or not dest_loc:
        messages.warning(request, "Please choose both an origin and destination location.")
        return render(request, 'core/results.html', {
            'locations': locations,
            'results': [],
            'origin_query': origin_query,
            'destination_query': destination_query,
            'journey_date_str': journey_date.strftime('%Y-%m-%d'),
            'adults': adults,
            'teens': teens,
            'children': children,
            'total_passengers': total_passengers,
            'transport_type': transport_type,
            'no_search_done': True,
        })

    if origin_loc == dest_loc:
        messages.error(request, "Origin and destination cities cannot be the same. Please choose different locations.")
        return render(request, 'core/results.html', {
            'locations': locations,
            'origin_loc': origin_loc,
            'dest_loc': dest_loc,
            'results': [],
            'journey_date_str': journey_date.strftime('%Y-%m-%d'),
            'adults': adults,
            'teens': teens,
            'children': children,
            'total_passengers': total_passengers,
            'transport_type': transport_type,
            'has_error': True,
        })

    # Query matching routes
    routes_qs = Route.objects.filter(origin=origin_loc, destination=dest_loc, is_active=True)
    if not routes_qs.exists():
        messages.info(request, f"No direct scheduled services found between {origin_loc.name} and {dest_loc.name}.")
        return render(request, 'core/results.html', {
            'locations': locations,
            'origin_loc': origin_loc,
            'dest_loc': dest_loc,
            'results': [],
            'journey_date_str': journey_date.strftime('%Y-%m-%d'),
            'adults': adults,
            'teens': teens,
            'children': children,
            'total_passengers': total_passengers,
            'transport_type': transport_type,
        })

    # Base schedule queryset
    schedules_qs = Schedule.objects.select_related(
        'transport', 'transport__route', 'transport__route__origin', 'transport__route__destination'
    ).filter(
        transport__route__in=routes_qs,
        transport__is_active=True,
        is_active=True
    )

    # Filter by Transport Type (BUS, TRAIN, or ALL)
    if transport_type in ['BUS', 'TRAIN']:
        schedules_qs = schedules_qs.filter(transport__transport_type=transport_type)

    # Attribute Filters
    if filter_ac == '1':
        schedules_qs = schedules_qs.filter(transport__has_ac=True)
    elif filter_ac == '0':
        schedules_qs = schedules_qs.filter(transport__has_ac=False)

    if filter_sleeper == '1':
        schedules_qs = schedules_qs.filter(transport__is_sleeper=True)
    elif filter_sleeper == '0':
        schedules_qs = schedules_qs.filter(transport__is_sleeper=False)

    if filter_operator:
        schedules_qs = schedules_qs.filter(transport__operator__icontains=filter_operator)

    if min_price:
        try:
            schedules_qs = schedules_qs.filter(transport__base_fare__gte=Decimal(min_price))
        except (ValueError, TypeError):
            pass

    if max_price:
        try:
            schedules_qs = schedules_qs.filter(transport__base_fare__lte=Decimal(max_price))
        except (ValueError, TypeError):
            pass

    # Departure time slot filtering
    if time_slot == 'early_morning':
        schedules_qs = schedules_qs.filter(departure_time__lt=time(6, 0))
    elif time_slot == 'morning':
        schedules_qs = schedules_qs.filter(departure_time__gte=time(6, 0), departure_time__lt=time(12, 0))
    elif time_slot == 'afternoon':
        schedules_qs = schedules_qs.filter(departure_time__gte=time(12, 0), departure_time__lt=time(18, 0))
    elif time_slot == 'evening':
        schedules_qs = schedules_qs.filter(departure_time__gte=time(18, 0))

    # Sorting
    if sort_by == 'cheapest':
        schedules_qs = schedules_qs.order_by('transport__base_fare', 'departure_time')
    elif sort_by == 'earliest':
        schedules_qs = schedules_qs.order_by('departure_time', 'transport__base_fare')
    elif sort_by == 'duration':
        schedules_qs = schedules_qs.order_by('transport__route__estimated_duration_hours', 'transport__base_fare')
    elif sort_by == 'rating':
        schedules_qs = schedules_qs.order_by('-transport__rating', 'transport__base_fare')
    else:
        schedules_qs = schedules_qs.order_by('transport__base_fare')

    # Calculate real-time available seats per service for the specified journey date
    all_schedules = list(schedules_qs)
    schedule_ids = [s.id for s in all_schedules]
    transport_ids = [s.transport_id for s in all_schedules]

    # Pre-fetch booked seats for this journey date
    booked_counts = dict(
        SeatReservation.objects.filter(
            seat__transport_id__in=transport_ids,
            journey_date=journey_date,
            is_active=True
        ).values('seat__transport_id').annotate(count=Count('id')).values_list('seat__transport_id', 'count')
    )

    results = []
    bus_count = 0
    train_count = 0
    operators_set = set()

    for sched in all_schedules:
        t = sched.transport
        booked = booked_counts.get(t.id, 0)
        available_seats = max(0, t.total_seats - booked)
        operators_set.add(t.operator)

        if t.transport_type == 'BUS':
            bus_count += 1
        else:
            train_count += 1

        results.append({
            'schedule': sched,
            'transport': t,
            'route': t.route,
            'available_seats': available_seats,
            'has_sufficient_seats': available_seats >= total_passengers,
            'total_passengers': total_passengers,
        })

    context = {
        'locations': locations,
        'origin_loc': origin_loc,
        'dest_loc': dest_loc,
        'journey_date': journey_date,
        'journey_date_str': journey_date.strftime('%Y-%m-%d'),
        'adults': adults,
        'teens': teens,
        'children': children,
        'total_passengers': total_passengers,
        'transport_type': transport_type,
        'results': results,
        'total_results_count': len(results),
        'bus_count': bus_count,
        'train_count': train_count,
        'available_operators': sorted(list(operators_set)),
        'current_time_slot': time_slot,
        'current_ac': filter_ac,
        'current_sleeper': filter_sleeper,
        'current_operator': filter_operator,
        'current_min_price': min_price,
        'current_max_price': max_price,
        'current_sort': sort_by,
    }
    return render(request, 'core/results.html', context)


def custom_404(request, exception=None):
    return render(request, 'core/404.html', status=404)


def custom_500(request):
    return render(request, 'core/500.html', status=500)
