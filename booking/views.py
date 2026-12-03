import uuid
from decimal import Decimal
from datetime import datetime, date
from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from transport.models import Schedule, Transport, Seat
from .models import Booking, SeatReservation, Passenger, Payment


def passenger_details_view(request, schedule_id):
    schedule = get_object_or_404(
        Schedule.objects.select_related('transport', 'transport__route', 'transport__route__origin', 'transport__route__destination'),
        id=schedule_id,
        is_active=True
    )
    transport = schedule.transport

    # Parse query or post data
    date_str = request.GET.get('date') or request.POST.get('date', '')
    try:
        journey_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else date.today()
    except ValueError:
        journey_date = date.today()

    if journey_date < date.today():
        messages.error(request, "Journey date cannot be in the past.")
        return redirect('core:home')

    adults = max(1, int(request.GET.get('adults') or request.POST.get('adults', 1)))
    teens = max(0, int(request.GET.get('teens') or request.POST.get('teens', 0)))
    children = max(0, int(request.GET.get('children') or request.POST.get('children', 0)))
    total_passengers = adults + teens + children

    # Seat identifiers passed from interactive seat map
    seat_ids_str = request.GET.get('seats') or request.POST.get('seats', '')
    if not seat_ids_str:
        messages.warning(request, "Please select your seats before proceeding.")
        return redirect(f"/transport/{schedule_id}/seats/?date={journey_date.strftime('%Y-%m-%d')}&adults={adults}&teens={teens}&children={children}")

    raw_seat_ids = [s.strip() for s in seat_ids_str.split(',') if s.strip()]
    selected_seats = list(Seat.objects.filter(transport=transport, id__in=raw_seat_ids, is_active=True))

    if len(selected_seats) != total_passengers:
        messages.warning(request, f"Please select exactly {total_passengers} seats (one per passenger).")
        return redirect(f"/transport/{schedule_id}/seats/?date={journey_date.strftime('%Y-%m-%d')}&adults={adults}&teens={teens}&children={children}")

    # Check for already booked seats
    conflicting_bookings = SeatReservation.objects.filter(
        seat__in=selected_seats,
        journey_date=journey_date,
        is_active=True
    )
    if conflicting_bookings.exists():
        taken_seats = ", ".join([sb.seat.seat_number for sb in conflicting_bookings])
        messages.error(request, f"Seat(s) {taken_seats} were just booked by another traveler. Please choose different seats.")
        return redirect(f"/transport/{schedule_id}/seats/?date={journey_date.strftime('%Y-%m-%d')}&adults={adults}&teens={teens}&children={children}")

    # Fare calculations
    base_fare = transport.base_fare
    adult_fare = base_fare
    teen_fare = Decimal(str(round(float(base_fare) * 0.85, 2)))
    child_fare = Decimal(str(round(float(base_fare) * 0.60, 2)))

    adults_total = adult_fare * adults
    teens_total = teen_fare * teens
    children_total = child_fare * children
    passenger_subtotal = adults_total + teens_total + children_total
    service_fee = Decimal('35.00')
    grand_total = passenger_subtotal + service_fee

    # Prepare passenger slot metadata
    passenger_slots = []
    seat_index = 0

    for i in range(adults):
        passenger_slots.append({
            'index': len(passenger_slots) + 1,
            'category': 'ADULT',
            'category_name': 'Adult (18+)',
            'seat': selected_seats[seat_index],
            'fare': adult_fare,
        })
        seat_index += 1

    for i in range(teens):
        passenger_slots.append({
            'index': len(passenger_slots) + 1,
            'category': 'TEENAGER',
            'category_name': 'Teenager (12-17)',
            'seat': selected_seats[seat_index],
            'fare': teen_fare,
        })
        seat_index += 1

    for i in range(children):
        passenger_slots.append({
            'index': len(passenger_slots) + 1,
            'category': 'CHILD',
            'category_name': 'Child (2-11)',
            'seat': selected_seats[seat_index],
            'fare': child_fare,
        })
        seat_index += 1

    if request.method == 'POST' and 'submit_booking' in request.POST:
        contact_name = request.POST.get('contact_name', '').strip()
        contact_email = request.POST.get('contact_email', '').strip()
        contact_phone = request.POST.get('contact_phone', '').strip()

        if not contact_name or not contact_email or not contact_phone:
            messages.error(request, "Please enter all primary contact information.")
        else:
            # Atomic booking transaction to guarantee concurrency safety
            with transaction.atomic():
                # Lock and check seats again inside transaction
                taken = SeatReservation.objects.select_for_update().filter(
                    seat__in=selected_seats,
                    journey_date=journey_date,
                    is_active=True
                )
                if taken.exists():
                    messages.error(request, "One or more of your chosen seats were already booked. Please choose another seat.")
                    return redirect(f"/transport/{schedule_id}/seats/?date={journey_date.strftime('%Y-%m-%d')}&adults={adults}&teens={teens}&children={children}")

                # Create Booking
                ref = Booking.generate_reference()
                booking = Booking.objects.create(
                    booking_reference=ref,
                    user=request.user if request.user.is_authenticated else None,
                    contact_name=contact_name,
                    contact_email=contact_email,
                    contact_phone=contact_phone,
                    transport=transport,
                    schedule=schedule,
                    journey_date=journey_date,
                    total_passengers=total_passengers,
                    adult_count=adults,
                    teen_count=teens,
                    child_count=children,
                    base_fare_per_seat=base_fare,
                    passenger_fare_subtotal=passenger_subtotal,
                    service_fee=service_fee,
                    total_amount=grand_total,
                    status='CONFIRMED',
                )

                # Reserve Seats
                for seat_obj in selected_seats:
                    SeatReservation.objects.create(
                        seat=seat_obj,
                        booking=booking,
                        journey_date=journey_date,
                        is_active=True
                    )

                # Save individual passengers
                for slot in passenger_slots:
                    idx = slot['index']
                    p_name = request.POST.get(f"passenger_{idx}_name", f"Passenger {idx}").strip()
                    p_age = int(request.POST.get(f"passenger_{idx}_age", 25))
                    p_gender = request.POST.get(f"passenger_{idx}_gender", 'M')
                    p_phone = request.POST.get(f"passenger_{idx}_phone", contact_phone).strip()

                    Passenger.objects.create(
                        booking=booking,
                        seat=slot['seat'],
                        full_name=p_name or f"Passenger {idx}",
                        age=p_age,
                        gender=p_gender,
                        category=slot['category'],
                        phone_number=p_phone,
                        fare=slot['fare'],
                    )

                # Redirect to payment step
                return redirect('booking:payment_gateway', booking_reference=booking.booking_reference)

    # Prefill contact if user is authenticated
    initial_name = request.user.get_full_name() if request.user.is_authenticated else ''
    initial_email = request.user.email if request.user.is_authenticated else ''
    initial_phone = request.user.profile.phone_number if (request.user.is_authenticated and hasattr(request.user, 'profile')) else ''

    context = {
        'schedule': schedule,
        'transport': transport,
        'journey_date': journey_date,
        'journey_date_str': journey_date.strftime('%Y-%m-%d'),
        'adults': adults,
        'teens': teens,
        'children': children,
        'total_passengers': total_passengers,
        'seat_ids_str': seat_ids_str,
        'selected_seats': selected_seats,
        'passenger_slots': passenger_slots,
        'adult_fare': adult_fare,
        'teen_fare': teen_fare,
        'child_fare': child_fare,
        'adults_total': adults_total,
        'teens_total': teens_total,
        'children_total': children_total,
        'passenger_subtotal': passenger_subtotal,
        'service_fee': service_fee,
        'grand_total': grand_total,
        'initial_name': initial_name,
        'initial_email': initial_email,
        'initial_phone': initial_phone,
    }
    return render(request, 'booking/passenger_details.html', context)


def payment_gateway_view(request, booking_reference):
    booking = get_object_or_404(
        Booking.objects.select_related('transport', 'schedule', 'transport__route', 'transport__route__origin', 'transport__route__destination'),
        booking_reference=booking_reference
    )

    if hasattr(booking, 'payment') and booking.payment.status == 'SUCCESS':
        return redirect('booking:ticket', booking_reference=booking.booking_reference)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'UPI')
        txn_id = f"PAY-{uuid.uuid4().hex[:10].upper()}"

        Payment.objects.update_or_create(
            booking=booking,
            defaults={
                'transaction_id': txn_id,
                'payment_method': payment_method,
                'amount': booking.total_amount,
                'status': 'SUCCESS',
                'payment_gateway_response': 'AUTHORIZED_200_SUCCESS'
            }
        )

        booking.status = 'CONFIRMED'
        booking.save()

        messages.success(request, f"Payment of ₹{booking.total_amount} successful! Your booking is confirmed.")
        return redirect('booking:ticket', booking_reference=booking.booking_reference)

    return render(request, 'booking/payment_gateway.html', {'booking': booking})


def ticket_view(request, booking_reference):
    booking = get_object_or_404(
        Booking.objects.select_related(
            'transport', 'schedule',
            'transport__route', 'transport__route__origin', 'transport__route__destination'
        ).prefetch_related('passengers', 'passengers__seat'),
        booking_reference=booking_reference
    )

    passengers = booking.passengers.all()
    seat_numbers = [p.seat.seat_number for p in passengers if p.seat]
    seat_display = ", ".join(seat_numbers) if seat_numbers else "General"

    context = {
        'booking': booking,
        'passengers': passengers,
        'seat_display': seat_display,
        'payment': getattr(booking, 'payment', None),
    }
    return render(request, 'booking/ticket.html', context)


def my_bookings_view(request):
    query_pnr = request.GET.get('pnr', '').strip().upper()
    filter_status = request.GET.get('status', 'ALL')

    if request.user.is_authenticated:
        bookings_qs = Booking.objects.filter(user=request.user).select_related(
            'transport', 'schedule', 'transport__route', 'transport__route__origin', 'transport__route__destination'
        ).prefetch_related('passengers', 'passengers__seat')
    else:
        if query_pnr:
            bookings_qs = Booking.objects.filter(booking_reference=query_pnr).select_related(
                'transport', 'schedule', 'transport__route', 'transport__route__origin', 'transport__route__destination'
            ).prefetch_related('passengers', 'passengers__seat')
        else:
            bookings_qs = Booking.objects.none()

    if filter_status and filter_status != 'ALL':
        bookings_qs = bookings_qs.filter(status=filter_status)

    if query_pnr and request.user.is_authenticated:
        bookings_qs = bookings_qs.filter(booking_reference__icontains=query_pnr)

    return render(request, 'booking/my_bookings.html', {
        'bookings': bookings_qs,
        'query_pnr': query_pnr,
        'filter_status': filter_status,
    })


def booking_detail_view(request, booking_reference):
    booking = get_object_or_404(
        Booking.objects.select_related(
            'transport', 'schedule', 'transport__route', 'transport__route__origin', 'transport__route__destination'
        ).prefetch_related('passengers', 'passengers__seat'),
        booking_reference=booking_reference
    )
    return render(request, 'booking/booking_detail.html', {'booking': booking})


def cancel_booking_view(request, booking_reference):
    booking = get_object_or_404(Booking, booking_reference=booking_reference)

    if request.method == 'POST':
        reason = request.POST.get('reason', 'Cancelled by traveler')
        with transaction.atomic():
            booking.status = 'CANCELLED'
            booking.cancellation_reason = reason
            booking.save()

            # Release seat reservations immediately so others can book
            SeatReservation.objects.filter(booking=booking).update(is_active=False)

            if hasattr(booking, 'payment'):
                booking.payment.status = 'REFUNDED'
                booking.payment.save()

            messages.success(request, f"Booking {booking.booking_reference} has been cancelled and seats released.")
            return redirect('booking:my_bookings')

    return render(request, 'booking/cancel_confirm.html', {'booking': booking})
