import random
from datetime import time, date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile
from transport.models import Location, Route, Transport, Schedule, Seat
from booking.models import Booking, SeatReservation, Passenger, Payment


class Command(BaseCommand):
    help = 'Seeds Tamil Nadu travel data: 30+ locations, 50+ routes, 100+ bus and train services, schedules, and seats'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Starting TRAVELGO Tamil Nadu data seeding..."))

        # 1. Create Default Users (Admin & Traveler)
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@travelgo.in',
                'first_name': 'TravelGo',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created superuser 'admin' with password 'admin123'"))

        demo_user, created = User.objects.get_or_create(
            username='traveler',
            defaults={
                'email': 'mohamedaffan082@gmail.com',
                'first_name': 'Mohamed',
                'last_name': 'Affan',
            }
        )
        if created:
            demo_user.set_password('traveler123')
            demo_user.save()
            profile = demo_user.profile
            profile.phone_number = '+91 98401 23456'
            profile.city = 'Chennai'
            profile.save()
            self.stdout.write(self.style.SUCCESS("Created demo user 'traveler' with password 'traveler123'"))

        # 2. Seed 30+ Tamil Nadu Locations
        locations_data = [
            {'name': 'Chennai', 'code': 'MAS', 'district': 'Chennai', 'is_major': True},
            {'name': 'Coimbatore', 'code': 'CBE', 'district': 'Coimbatore', 'is_major': True},
            {'name': 'Madurai', 'code': 'MDU', 'district': 'Madurai', 'is_major': True},
            {'name': 'Tiruchirappalli', 'code': 'TPJ', 'district': 'Tiruchirappalli', 'is_major': True},
            {'name': 'Salem', 'code': 'SA', 'district': 'Salem', 'is_major': True},
            {'name': 'Tirunelveli', 'code': 'TEN', 'district': 'Tirunelveli', 'is_major': True},
            {'name': 'Tenkasi', 'code': 'TSI', 'district': 'Tenkasi', 'is_major': False},
            {'name': 'Thoothukudi', 'code': 'TN', 'district': 'Thoothukudi', 'is_major': False},
            {'name': 'Erode', 'code': 'ED', 'district': 'Erode', 'is_major': True},
            {'name': 'Vellore', 'code': 'KPD', 'district': 'Vellore', 'is_major': True},
            {'name': 'Dindigul', 'code': 'DG', 'district': 'Dindigul', 'is_major': False},
            {'name': 'Thanjavur', 'code': 'TJ', 'district': 'Thanjavur', 'is_major': False},
            {'name': 'Kanyakumari', 'code': 'CAPE', 'district': 'Kanyakumari', 'is_major': False},
            {'name': 'Nagercoil', 'code': 'NCJ', 'district': 'Kanyakumari', 'is_major': True},
            {'name': 'Karaikudi', 'code': 'KKDI', 'district': 'Sivaganga', 'is_major': False},
            {'name': 'Kumbakonam', 'code': 'KMU', 'district': 'Thanjavur', 'is_major': False},
            {'name': 'Hosur', 'code': 'HSRA', 'district': 'Krishnagiri', 'is_major': False},
            {'name': 'Dharmapuri', 'code': 'DPJ', 'district': 'Dharmapuri', 'is_major': False},
            {'name': 'Krishnagiri', 'code': 'KGI', 'district': 'Krishnagiri', 'is_major': False},
            {'name': 'Namakkal', 'code': 'NMKL', 'district': 'Namakkal', 'is_major': False},
            {'name': 'Karur', 'code': 'KRR', 'district': 'Karur', 'is_major': False},
            {'name': 'Cuddalore', 'code': 'CUPJ', 'district': 'Cuddalore', 'is_major': False},
            {'name': 'Villupuram', 'code': 'VM', 'district': 'Villupuram', 'is_major': True},
            {'name': 'Pudukkottai', 'code': 'PDKT', 'district': 'Pudukkottai', 'is_major': False},
            {'name': 'Ramanathapuram', 'code': 'RMD', 'district': 'Ramanathapuram', 'is_major': False},
            {'name': 'Virudhunagar', 'code': 'VPT', 'district': 'Virudhunagar', 'is_major': False},
            {'name': 'Sivakasi', 'code': 'SVKS', 'district': 'Virudhunagar', 'is_major': False},
            {'name': 'Pollachi', 'code': 'POY', 'district': 'Coimbatore', 'is_major': False},
            {'name': 'Ooty', 'code': 'UAM', 'district': 'Nilgiris', 'is_major': False},
            {'name': 'Rameswaram', 'code': 'RMM', 'district': 'Ramanathapuram', 'is_major': False},
            {'name': 'Tiruppur', 'code': 'TUP', 'district': 'Tiruppur', 'is_major': True},
            {'name': 'Kanchipuram', 'code': 'CJ', 'district': 'Kanchipuram', 'is_major': False},
        ]

        location_objs = {}
        for loc in locations_data:
            obj, _ = Location.objects.update_or_create(
                code=loc['code'],
                defaults={
                    'name': loc['name'],
                    'district': loc['district'],
                    'is_major': loc['is_major'],
                }
            )
            location_objs[loc['name']] = obj

        self.stdout.write(self.style.SUCCESS(f"Loaded {len(location_objs)} locations across Tamil Nadu."))

        # 3. Seed 50+ Routes (bidirectional pairs for key travel corridors)
        route_pairs = [
            ('Madurai', 'Chennai', 460, 7.5),
            ('Chennai', 'Madurai', 460, 7.5),
            ('Chennai', 'Coimbatore', 505, 7.8),
            ('Coimbatore', 'Chennai', 505, 7.8),
            ('Coimbatore', 'Madurai', 215, 4.2),
            ('Madurai', 'Coimbatore', 215, 4.2),
            ('Tenkasi', 'Chennai', 615, 10.5),
            ('Chennai', 'Tenkasi', 615, 10.5),
            ('Tirunelveli', 'Chennai', 625, 9.5),
            ('Chennai', 'Tirunelveli', 625, 9.5),
            ('Salem', 'Chennai', 345, 5.5),
            ('Chennai', 'Salem', 345, 5.5),
            ('Tiruchirappalli', 'Chennai', 330, 5.2),
            ('Chennai', 'Tiruchirappalli', 330, 5.2),
            ('Erode', 'Chennai', 420, 6.5),
            ('Chennai', 'Erode', 420, 6.5),
            ('Thoothukudi', 'Chennai', 590, 9.0),
            ('Chennai', 'Thoothukudi', 590, 9.0),
            ('Kanyakumari', 'Chennai', 700, 11.5),
            ('Chennai', 'Kanyakumari', 700, 11.5),
            ('Vellore', 'Chennai', 140, 2.8),
            ('Chennai', 'Vellore', 140, 2.8),
            ('Madurai', 'Rameswaram', 170, 3.2),
            ('Rameswaram', 'Madurai', 170, 3.2),
            ('Coimbatore', 'Ooty', 85, 2.5),
            ('Ooty', 'Coimbatore', 85, 2.5),
            ('Hosur', 'Chennai', 310, 5.5),
            ('Chennai', 'Hosur', 310, 5.5),
            ('Hosur', 'Coimbatore', 320, 5.0),
            ('Coimbatore', 'Hosur', 320, 5.0),
            ('Dindigul', 'Chennai', 420, 6.8),
            ('Chennai', 'Dindigul', 420, 6.8),
            ('Thanjavur', 'Chennai', 340, 6.0),
            ('Chennai', 'Thanjavur', 340, 6.0),
            ('Nagercoil', 'Chennai', 685, 11.0),
            ('Chennai', 'Nagercoil', 685, 11.0),
            ('Karaikudi', 'Chennai', 415, 7.0),
            ('Chennai', 'Karaikudi', 415, 7.0),
            ('Kumbakonam', 'Chennai', 295, 5.5),
            ('Chennai', 'Kumbakonam', 295, 5.5),
            ('Villupuram', 'Madurai', 300, 4.8),
            ('Madurai', 'Villupuram', 300, 4.8),
            ('Salem', 'Coimbatore', 165, 3.0),
            ('Coimbatore', 'Salem', 165, 3.0),
            ('Tiruchirappalli', 'Madurai', 130, 2.2),
            ('Madurai', 'Tiruchirappalli', 130, 2.2),
            ('Virudhunagar', 'Chennai', 510, 8.2),
            ('Chennai', 'Virudhunagar', 510, 8.2),
            ('Sivakasi', 'Chennai', 535, 8.8),
            ('Chennai', 'Sivakasi', 535, 8.8),
            ('Pollachi', 'Chennai', 545, 8.5),
            ('Chennai', 'Pollachi', 545, 8.5),
            ('Ramanathapuram', 'Chennai', 500, 8.0),
            ('Chennai', 'Ramanathapuram', 500, 8.0),
        ]

        route_objs = {}
        for orig, dest, dist, dur in route_pairs:
            if orig in location_objs and dest in location_objs:
                r_obj, _ = Route.objects.update_or_create(
                    origin=location_objs[orig],
                    destination=location_objs[dest],
                    defaults={
                        'distance_km': Decimal(str(dist)),
                        'estimated_duration_hours': Decimal(str(dur)),
                        'is_active': True,
                    }
                )
                route_objs[f"{orig}->{dest}"] = r_obj

        self.stdout.write(self.style.SUCCESS(f"Created {len(route_objs)} active routes."))

        # 4. Bus & Train Services Data
        # We will create multi-bus and multi-train configurations per route
        # First: Madurai -> Chennai (Bus & Train)
        mdu_mas_route = route_objs.get('Madurai->Chennai')
        mas_mdu_route = route_objs.get('Chennai->Madurai')
        cbe_mas_route = route_objs.get('Coimbatore->Chennai')
        mas_cbe_route = route_objs.get('Chennai->Coimbatore')
        cbe_mdu_route = route_objs.get('Coimbatore->Madurai')
        mdu_cbe_route = route_objs.get('Madurai->Coimbatore')
        tsi_mas_route = route_objs.get('Tenkasi->Chennai')
        mas_tsi_route = route_objs.get('Chennai->Tenkasi')

        # Catalog of detailed transport blueprints
        services_blueprint = [
            # --- Madurai -> Chennai (BUSES) ---
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'TNSTC Madurai–Chennai Express',
                'number': 'TNSTC-MDU-101', 'operator': 'TNSTC Madurai', 'vehicle_type': 'Non-AC Ultra Deluxe (2+2)',
                'seats': 36, 'fare': 450, 'ac': False, 'sleeper': False, 'rating': 4.2,
                'dep': time(6, 30), 'arr': time(14, 0), 'dur': '07h 30m',
                'board': 'Madurai Mattuthavani Bus Stand (Bay 12)', 'drop': 'Chennai Koyambedu CMBT',
                'amenities': 'Water Bottle, Emergency Exit, Pushback Seats',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'TNSTC Madurai–Chennai Super Fast',
                'number': 'TNSTC-MDU-104', 'operator': 'TNSTC Madurai', 'vehicle_type': 'Express Seater (2+2)',
                'seats': 40, 'fare': 410, 'ac': False, 'sleeper': False, 'rating': 4.1,
                'dep': time(9, 15), 'arr': time(16, 45), 'dur': '07h 30m',
                'board': 'Madurai Arappalayam / Mattuthavani', 'drop': 'Chennai Kilambakkam KCBT',
                'amenities': 'Reading Light, Pushback Seats',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'TNSTC Madurai–Chennai Deluxe',
                'number': 'TNSTC-MDU-208', 'operator': 'TNSTC Madurai', 'vehicle_type': 'Deluxe Pushback (2+2)',
                'seats': 36, 'fare': 480, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(14, 0), 'arr': time(21, 30), 'dur': '07h 30m',
                'board': 'Madurai Mattuthavani Central Bay', 'drop': 'Chennai Koyambedu CMBT',
                'amenities': 'Charging Point, Pushback Seats, Water Bottle',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'TNSTC Madurai–Chennai AC Sleeper',
                'number': 'TNSTC-MDU-AC9', 'operator': 'SETC Tamil Nadu', 'vehicle_type': 'AC Sleeper (2+1)',
                'seats': 30, 'fare': 750, 'ac': True, 'sleeper': True, 'rating': 4.6,
                'dep': time(21, 0), 'arr': time(5, 0), 'dur': '08h 00m',
                'board': 'Madurai Mattuthavani Omni Bus Stand', 'drop': 'Chennai Koyambedu CMBT',
                'amenities': 'Blanket, Pillow, AC, Charging Point, Reading Lamp',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'TNSTC Madurai–Chennai Night Service',
                'number': 'TNSTC-MDU-N22', 'operator': 'TNSTC Madurai', 'vehicle_type': 'Ultra Deluxe Night (2+2)',
                'seats': 36, 'fare': 490, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(22, 30), 'arr': time(5, 45), 'dur': '07h 15m',
                'board': 'Madurai Mattuthavani Omni Stand', 'drop': 'Chennai Koyambedu & Guindy',
                'amenities': 'Emergency Exit, Charging Point, Water Bottle',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'KPN Travels Multi-Axle Volvo AC',
                'number': 'KPN-7721', 'operator': 'KPN Travels', 'vehicle_type': 'Multi-Axle Semi-Sleeper AC (2+2)',
                'seats': 36, 'fare': 850, 'ac': True, 'sleeper': False, 'rating': 4.7,
                'dep': time(22, 45), 'arr': time(6, 0), 'dur': '07h 15m',
                'board': 'Madurai Periyar Bus Stand / Mattuthavani', 'drop': 'Chennai Koyambedu & Tambaram',
                'amenities': 'WiFi, Water Bottle, Blanket, USB Charging, Live Tracking',
            },
            {
                'route': mdu_mas_route, 'type': 'BUS', 'name': 'Parveen Travels Sleeper Class',
                'number': 'PRV-3301', 'operator': 'Parveen Travels', 'vehicle_type': 'Luxury AC Sleeper (2+1)',
                'seats': 30, 'fare': 920, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(23, 15), 'arr': time(6, 30), 'dur': '07h 15m',
                'board': 'Madurai Mattuthavani Omni Bus Stand', 'drop': 'Chennai Koyambedu, Ashok Nagar, Guindy',
                'amenities': 'AC, Blanket, Pillow, Water Bottle, Snacks, GPS Tracking',
            },

            # --- Madurai -> Chennai (TRAINS) ---
            {
                'route': mdu_mas_route, 'type': 'TRAIN', 'name': 'Pandian Superfast Express',
                'number': '12638', 'operator': 'Southern Railway', 'vehicle_type': 'Sleeper & AC Coaches (SL/3A/2A)',
                'seats': 60, 'fare': 320, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(21, 20), 'arr': time(5, 10), 'dur': '07h 50m',
                'board': 'Madurai Junction (PF 1)', 'drop': 'Chennai Egmore (MS) (PF 4)',
                'amenities': 'Pantry Car, Charging Point, Clean Toilets, Bedrolls (AC)',
            },
            {
                'route': mdu_mas_route, 'type': 'TRAIN', 'name': 'Vaigai Superfast Express',
                'number': '12636', 'operator': 'Southern Railway', 'vehicle_type': 'Intercity AC Chair Car & 2S (CC/2S)',
                'seats': 60, 'fare': 230, 'ac': True, 'sleeper': False, 'rating': 4.7,
                'dep': time(7, 10), 'arr': time(14, 30), 'dur': '07h 20m',
                'board': 'Madurai Junction (PF 2)', 'drop': 'Chennai Egmore (MS) (PF 5)',
                'amenities': 'Pantry Meals, On-board Housekeeping, Charging Sockets',
            },
            {
                'route': mdu_mas_route, 'type': 'TRAIN', 'name': 'Tejas Superfast Express',
                'number': '22672', 'operator': 'Southern Railway', 'vehicle_type': 'Executive Chair Car & Chair Car (EC/CC)',
                'seats': 56, 'fare': 875, 'ac': True, 'sleeper': False, 'rating': 4.9,
                'dep': time(15, 0), 'arr': time(21, 30), 'dur': '06h 30m',
                'board': 'Madurai Junction (PF 1)', 'drop': 'Chennai Egmore (MS) (PF 3)',
                'amenities': 'Automated Doors, Gourmet Catering, Infotainment, CCTV, Bio-vacuum Toilets',
            },
            {
                'route': mdu_mas_route, 'type': 'TRAIN', 'name': 'Madurai–Chennai Central Express',
                'number': '20602', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A)',
                'seats': 60, 'fare': 340, 'ac': True, 'sleeper': True, 'rating': 4.5,
                'dep': time(22, 50), 'arr': time(6, 45), 'dur': '07h 55m',
                'board': 'Madurai Junction (PF 3)', 'drop': 'MGR Chennai Central (MAS) (PF 9)',
                'amenities': 'Pantry Services, Night Lamps, Charging Ports',
            },
            {
                'route': mdu_mas_route, 'type': 'TRAIN', 'name': 'Ananthapuri Superfast Express',
                'number': '20636', 'operator': 'Southern Railway', 'vehicle_type': 'Express (SL/3A/2A)',
                'seats': 60, 'fare': 330, 'ac': True, 'sleeper': True, 'rating': 4.6,
                'dep': time(23, 20), 'arr': time(6, 10), 'dur': '06h 50m',
                'board': 'Madurai Junction (PF 1)', 'drop': 'Chennai Egmore (MS) (PF 6)',
                'amenities': 'Bedrolls, Security Escort, Mobile Charging',
            },

            # --- Chennai -> Madurai (BUSES) ---
            {
                'route': mas_mdu_route, 'type': 'BUS', 'name': 'TNSTC Chennai–Madurai Express',
                'number': 'TNSTC-CHE-101', 'operator': 'TNSTC Madurai', 'vehicle_type': 'Ultra Deluxe Seater (2+2)',
                'seats': 36, 'fare': 450, 'ac': False, 'sleeper': False, 'rating': 4.2,
                'dep': time(7, 0), 'arr': time(14, 30), 'dur': '07h 30m',
                'board': 'Chennai Koyambedu CMBT', 'drop': 'Madurai Mattuthavani Bus Stand',
                'amenities': 'Water Bottle, Pushback Seats',
            },
            {
                'route': mas_mdu_route, 'type': 'BUS', 'name': 'SETC AC Sleeper Chennai–Madurai',
                'number': 'SETC-CHE-AC5', 'operator': 'SETC Tamil Nadu', 'vehicle_type': 'AC Sleeper (2+1)',
                'seats': 30, 'fare': 760, 'ac': True, 'sleeper': True, 'rating': 4.6,
                'dep': time(21, 30), 'arr': time(5, 30), 'dur': '08h 00m',
                'board': 'Chennai Koyambedu CMBT / Kilambakkam', 'drop': 'Madurai Mattuthavani Bus Stand',
                'amenities': 'Blanket, Pillow, AC, USB Ports',
            },
            {
                'route': mas_mdu_route, 'type': 'BUS', 'name': 'KPN Luxury Multi-Axle',
                'number': 'KPN-7722', 'operator': 'KPN Travels', 'vehicle_type': 'Volvo Semi-Sleeper AC (2+2)',
                'seats': 36, 'fare': 860, 'ac': True, 'sleeper': False, 'rating': 4.7,
                'dep': time(22, 15), 'arr': time(5, 45), 'dur': '07h 30m',
                'board': 'Chennai Koyambedu CMBT', 'drop': 'Madurai Mattuthavani Omni Stand',
                'amenities': 'WiFi, Blanket, Water Bottle, USB Charging',
            },

            # --- Chennai -> Madurai (TRAINS) ---
            {
                'route': mas_mdu_route, 'type': 'TRAIN', 'name': 'Pandian Superfast Express',
                'number': '12637', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Sleeper & AC (SL/3A/2A)',
                'seats': 60, 'fare': 320, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(21, 40), 'arr': time(5, 35), 'dur': '07h 55m',
                'board': 'Chennai Egmore (MS) (PF 4)', 'drop': 'Madurai Junction (PF 1)',
                'amenities': 'Pantry Car, Charging Point, Bedrolls',
            },
            {
                'route': mas_mdu_route, 'type': 'TRAIN', 'name': 'Vaigai Superfast Express',
                'number': '12635', 'operator': 'Southern Railway', 'vehicle_type': 'Intercity AC Chair Car & 2S (CC/2S)',
                'seats': 60, 'fare': 230, 'ac': True, 'sleeper': False, 'rating': 4.7,
                'dep': time(13, 50), 'arr': time(21, 15), 'dur': '07h 25m',
                'board': 'Chennai Egmore (MS) (PF 5)', 'drop': 'Madurai Junction (PF 2)',
                'amenities': 'Pantry Meals, Pushback Seats, Sockets',
            },
            {
                'route': mas_mdu_route, 'type': 'TRAIN', 'name': 'Tejas Superfast Express',
                'number': '22671', 'operator': 'Southern Railway', 'vehicle_type': 'Executive Chair Car & Chair Car (EC/CC)',
                'seats': 56, 'fare': 875, 'ac': True, 'sleeper': False, 'rating': 4.9,
                'dep': time(6, 0), 'arr': time(12, 15), 'dur': '06h 15m',
                'board': 'Chennai Egmore (MS) (PF 3)', 'drop': 'Madurai Junction (PF 1)',
                'amenities': 'Automated Doors, Gourmet Catering, Infotainment',
            },

            # --- Chennai -> Coimbatore (BUSES & TRAINS) ---
            {
                'route': mas_cbe_route, 'type': 'BUS', 'name': 'TNSTC Coimbatore Superfast',
                'number': 'TNSTC-CBE-301', 'operator': 'TNSTC Coimbatore', 'vehicle_type': 'Ultra Deluxe (2+2)',
                'seats': 36, 'fare': 475, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(8, 0), 'arr': time(15, 45), 'dur': '07h 45m',
                'board': 'Chennai Koyambedu CMBT', 'drop': 'Coimbatore Gandhipuram Bus Stand',
                'amenities': 'Water Bottle, Pushback Seats',
            },
            {
                'route': mas_cbe_route, 'type': 'BUS', 'name': 'SRS Travels AC Sleeper',
                'number': 'SRS-5510', 'operator': 'SRS Travels', 'vehicle_type': 'Multi-Axle AC Sleeper (2+1)',
                'seats': 30, 'fare': 890, 'ac': True, 'sleeper': True, 'rating': 4.7,
                'dep': time(21, 45), 'arr': time(5, 30), 'dur': '07h 45m',
                'board': 'Chennai Koyambedu / Tambaram', 'drop': 'Coimbatore Omni Bus Stand',
                'amenities': 'AC, Blanket, Pillow, Mobile Charging, GPS',
            },
            {
                'route': mas_cbe_route, 'type': 'TRAIN', 'name': 'Cheran Superfast Express',
                'number': '12673', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A/2A/1A)',
                'seats': 60, 'fare': 310, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(22, 0), 'arr': time(6, 0), 'dur': '08h 00m',
                'board': 'MGR Chennai Central (MAS) (PF 10)', 'drop': 'Coimbatore Main Junction (CBE) (PF 1)',
                'amenities': 'Bedrolls, Pantry Services, Mobile Charging',
            },
            {
                'route': mas_cbe_route, 'type': 'TRAIN', 'name': 'Kovai Superfast Express',
                'number': '12675', 'operator': 'Southern Railway', 'vehicle_type': 'Day Intercity AC Chair Car & 2S',
                'seats': 60, 'fare': 225, 'ac': True, 'sleeper': False, 'rating': 4.7,
                'dep': time(6, 10), 'arr': time(14, 5), 'dur': '07h 55m',
                'board': 'MGR Chennai Central (MAS) (PF 8)', 'drop': 'Coimbatore Main Junction (CBE) (PF 2)',
                'amenities': 'Pantry Breakfast & Lunch, Spacious Seating',
            },
            {
                'route': mas_cbe_route, 'type': 'TRAIN', 'name': 'Vande Bharat Superfast Express',
                'number': '20643', 'operator': 'Southern Railway', 'vehicle_type': 'Vande Bharat AC Chair Car (CC/EC)',
                'seats': 56, 'fare': 990, 'ac': True, 'sleeper': False, 'rating': 4.9,
                'dep': time(14, 25), 'arr': time(20, 15), 'dur': '05h 50m',
                'board': 'MGR Chennai Central (MAS) (PF 2)', 'drop': 'Coimbatore Main Junction (CBE) (PF 1)',
                'amenities': '360 Swivel Seats, WiFi, High Speed, Gourmet Meals, Touchless Washrooms',
            },

            # --- Coimbatore -> Chennai (BUSES & TRAINS) ---
            {
                'route': cbe_mas_route, 'type': 'BUS', 'name': 'TNSTC CBE–MAS Deluxe',
                'number': 'TNSTC-CBE-302', 'operator': 'TNSTC Coimbatore', 'vehicle_type': 'Ultra Deluxe (2+2)',
                'seats': 36, 'fare': 475, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(9, 30), 'arr': time(17, 15), 'dur': '07h 45m',
                'board': 'Coimbatore Gandhipuram Central', 'drop': 'Chennai Koyambedu CMBT',
                'amenities': 'Water Bottle, Pushback Seats',
            },
            {
                'route': cbe_mas_route, 'type': 'BUS', 'name': 'Parveen Luxury AC Sleeper',
                'number': 'PRV-8802', 'operator': 'Parveen Travels', 'vehicle_type': 'Multi-Axle AC Sleeper (2+1)',
                'seats': 30, 'fare': 910, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(22, 30), 'arr': time(6, 15), 'dur': '07h 45m',
                'board': 'Coimbatore Omni Bus Stand / Hopes', 'drop': 'Chennai Koyambedu & Guindy',
                'amenities': 'Blanket, Pillow, Water, Reading Lamp, Charging Sockets',
            },
            {
                'route': cbe_mas_route, 'type': 'TRAIN', 'name': 'Cheran Superfast Express',
                'number': '12674', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A/2A)',
                'seats': 60, 'fare': 310, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(22, 50), 'arr': time(7, 0), 'dur': '08h 10m',
                'board': 'Coimbatore Main Junction (CBE) (PF 2)', 'drop': 'MGR Chennai Central (MAS) (PF 10)',
                'amenities': 'Bedrolls, Charging Sockets, Housekeeping',
            },
            {
                'route': cbe_mas_route, 'type': 'TRAIN', 'name': 'Vande Bharat Superfast Express',
                'number': '20644', 'operator': 'Southern Railway', 'vehicle_type': 'Vande Bharat AC Chair Car (CC/EC)',
                'seats': 56, 'fare': 990, 'ac': True, 'sleeper': False, 'rating': 4.9,
                'dep': time(6, 0), 'arr': time(11, 50), 'dur': '05h 50m',
                'board': 'Coimbatore Main Junction (CBE) (PF 1)', 'drop': 'MGR Chennai Central (MAS) (PF 2)',
                'amenities': 'High Speed, Hot Breakfast, Ergonomic Seats',
            },

            # --- Coimbatore -> Madurai (BUSES & TRAINS) ---
            {
                'route': cbe_mdu_route, 'type': 'BUS', 'name': 'TNSTC Coimbatore–Madurai Express',
                'number': 'TNSTC-CBE-MDU1', 'operator': 'TNSTC Coimbatore', 'vehicle_type': 'Super Fast (2+2)',
                'seats': 40, 'fare': 220, 'ac': False, 'sleeper': False, 'rating': 4.2,
                'dep': time(7, 15), 'arr': time(11, 30), 'dur': '04h 15m',
                'board': 'Coimbatore Singanallur Bus Stand', 'drop': 'Madurai Arappalayam Bus Stand',
                'amenities': 'Pushback Seats, Direct Highway Service',
            },
            {
                'route': cbe_mdu_route, 'type': 'BUS', 'name': 'TNSTC AC Deluxe Service',
                'number': 'TNSTC-CBE-MDU2', 'operator': 'TNSTC Coimbatore', 'vehicle_type': 'Air Conditioned (2+2)',
                'seats': 36, 'fare': 340, 'ac': True, 'sleeper': False, 'rating': 4.5,
                'dep': time(14, 0), 'arr': time(18, 0), 'dur': '04h 00m',
                'board': 'Coimbatore Singanallur', 'drop': 'Madurai Mattuthavani Bus Stand',
                'amenities': 'AC, Charging Ports, Water Bottle',
            },
            {
                'route': cbe_mdu_route, 'type': 'TRAIN', 'name': 'Coimbatore–Rameswaram Express',
                'number': '16618', 'operator': 'Southern Railway', 'vehicle_type': 'Express (SL/3A/2S)',
                'seats': 60, 'fare': 150, 'ac': True, 'sleeper': True, 'rating': 4.4,
                'dep': time(19, 45), 'arr': time(23, 40), 'dur': '03h 55m',
                'board': 'Coimbatore Main Junction (CBE) (PF 3)', 'drop': 'Madurai Junction (PF 2)',
                'amenities': 'Charging Ports, Pantry Refreshments',
            },

            # --- Tenkasi -> Chennai (BUSES & TRAINS) ---
            {
                'route': tsi_mas_route, 'type': 'BUS', 'name': 'SETC Tenkasi–Chennai Ultra Deluxe',
                'number': 'SETC-TSI-401', 'operator': 'SETC Tamil Nadu', 'vehicle_type': 'Ultra Deluxe (2+2)',
                'seats': 36, 'fare': 580, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(18, 30), 'arr': time(5, 0), 'dur': '10h 30m',
                'board': 'Tenkasi New Bus Stand', 'drop': 'Chennai Koyambedu CMBT',
                'amenities': 'Pushback Seats, Water Bottle, Direct Highway',
            },
            {
                'route': tsi_mas_route, 'type': 'BUS', 'name': 'YBM Travels AC Sleeper',
                'number': 'YBM-6112', 'operator': 'YBM Travels', 'vehicle_type': 'Luxury AC Sleeper (2+1)',
                'seats': 30, 'fare': 980, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(20, 0), 'arr': time(6, 15), 'dur': '10h 15m',
                'board': 'Tenkasi Bus Stand / Railway Station Road', 'drop': 'Chennai Koyambedu & Tambaram',
                'amenities': 'AC, Blanket, Pillow, Water Bottle, USB Charging',
            },
            {
                'route': tsi_mas_route, 'type': 'TRAIN', 'name': 'Pothigai Superfast Express',
                'number': '12662', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A/2A)',
                'seats': 60, 'fare': 380, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(18, 20), 'arr': time(5, 40), 'dur': '11h 20m',
                'board': 'Tenkasi Junction (TSI) (PF 1)', 'drop': 'Chennai Egmore (MS) (PF 4)',
                'amenities': 'Bedrolls, Pantry Services, Mobile Charging, Clean Berths',
            },
            {
                'route': tsi_mas_route, 'type': 'TRAIN', 'name': 'Silambu Express',
                'number': '20682', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A)',
                'seats': 60, 'fare': 370, 'ac': True, 'sleeper': True, 'rating': 4.6,
                'dep': time(19, 50), 'arr': time(7, 10), 'dur': '11h 20m',
                'board': 'Tenkasi Junction (TSI) (PF 2)', 'drop': 'Chennai Egmore (MS) (PF 5)',
                'amenities': 'Pantry Services, Night Lamps',
            },

            # --- Chennai -> Tenkasi (BUSES & TRAINS) ---
            {
                'route': mas_tsi_route, 'type': 'BUS', 'name': 'SETC Chennai–Tenkasi Ultra Deluxe',
                'number': 'SETC-CHE-TSI1', 'operator': 'SETC Tamil Nadu', 'vehicle_type': 'Ultra Deluxe (2+2)',
                'seats': 36, 'fare': 580, 'ac': False, 'sleeper': False, 'rating': 4.3,
                'dep': time(19, 0), 'arr': time(5, 30), 'dur': '10h 30m',
                'board': 'Chennai Koyambedu CMBT', 'drop': 'Tenkasi New Bus Stand',
                'amenities': 'Pushback Seats, Direct Service',
            },
            {
                'route': mas_tsi_route, 'type': 'TRAIN', 'name': 'Pothigai Superfast Express',
                'number': '12661', 'operator': 'Southern Railway', 'vehicle_type': 'Superfast Express (SL/3A/2A)',
                'seats': 60, 'fare': 380, 'ac': True, 'sleeper': True, 'rating': 4.8,
                'dep': time(20, 40), 'arr': time(8, 0), 'dur': '11h 20m',
                'board': 'Chennai Egmore (MS) (PF 4)', 'drop': 'Tenkasi Junction (TSI) (PF 1)',
                'amenities': 'Bedrolls, Pantry Services, Mobile Sockets',
            },
        ]

        # Dynamically add realistic services across the remaining routes to exceed 100+ services
        other_routes = [r for r in route_objs.values() if r not in [
            mdu_mas_route, mas_mdu_route, cbe_mas_route, mas_cbe_route,
            cbe_mdu_route, mdu_cbe_route, tsi_mas_route, mas_tsi_route
        ]]

        generic_bus_types = [
            ('TNSTC Super Express', 'Express Seater (2+2)', False, False, 36, 1.0, 4.2),
            ('SETC Ultra Deluxe', 'Deluxe Pushback (2+2)', False, False, 36, 1.15, 4.3),
            ('TNSTC AC Air-Bus', 'Air Conditioned Seater (2+2)', True, False, 36, 1.5, 4.5),
            ('KPN AC Sleeper', 'Multi-Axle AC Sleeper (2+1)', True, True, 30, 2.0, 4.7),
            ('Parveen Luxury Liner', 'Semi-Sleeper AC (2+2)', True, False, 36, 1.8, 4.6),
        ]

        generic_train_types = [
            ('Intercity Express', 'Intercity 2S & CC', True, False, 60, 0.75, 4.5),
            ('Superfast Express', 'Sleeper & AC (SL/3A)', True, True, 60, 0.9, 4.7),
            ('Vande Bharat Express', 'Vande Bharat AC Chair Car (CC)', True, False, 56, 2.2, 4.9),
        ]

        counter = 100
        for route in other_routes:
            dist = float(route.distance_km)
            est_dur = float(route.estimated_duration_hours)
            
            # Add at least 1-2 buses
            for b_idx in range(2):
                name_prefix, v_type, is_ac, is_slp, cap, mult, rat = generic_bus_types[b_idx % len(generic_bus_types)]
                base_f = max(180, int(dist * 1.05 * mult))
                dep_hour = (6 + (b_idx * 6) + counter % 4) % 24
                dep_min = (counter * 15) % 60
                arr_hour = int((dep_hour + est_dur) % 24)
                arr_min = (dep_min + int((est_dur % 1) * 60)) % 60
                dur_str = f"{int(est_dur):02d}h {int((est_dur % 1)*60):02d}m"
                
                services_blueprint.append({
                    'route': route, 'type': 'BUS',
                    'name': f"{name_prefix} {route.origin.name}–{route.destination.name}",
                    'number': f"TN-{counter}",
                    'operator': 'TNSTC' if not is_slp else 'SETC Tamil Nadu',
                    'vehicle_type': v_type, 'seats': cap, 'fare': base_f,
                    'ac': is_ac, 'sleeper': is_slp, 'rating': rat,
                    'dep': time(dep_hour, dep_min), 'arr': time(arr_hour, arr_min), 'dur': dur_str,
                    'board': f"{route.origin.name} Central Bus Terminal",
                    'drop': f"{route.destination.name} Main Bus Stand",
                    'amenities': 'Water Bottle, Pushback Seats, Charging Point' if not is_slp else 'AC, Blanket, Pillow, USB Charging',
                })
                counter += 1

            # Add at least 1 train for long routes (> 150km)
            if dist > 150:
                t_idx = counter % len(generic_train_types)
                t_name, t_type, t_ac, t_slp, cap, mult, rat = generic_train_types[t_idx]
                train_f = max(120, int(dist * 0.7 * mult))
                dep_hour = (7 + (counter % 12)) % 24
                dep_min = (counter * 10) % 60
                arr_hour = int((dep_hour + est_dur * 0.85) % 24)
                arr_min = (dep_min + int(((est_dur * 0.85) % 1) * 60)) % 60
                dur_str = f"{int(est_dur * 0.85):02d}h {int(((est_dur * 0.85) % 1)*60):02d}m"

                services_blueprint.append({
                    'route': route, 'type': 'TRAIN',
                    'name': f"{route.origin.name}–{route.destination.name} {t_name}",
                    'number': f"{12000 + counter}",
                    'operator': 'Southern Railway',
                    'vehicle_type': t_type, 'seats': cap, 'fare': train_f,
                    'ac': t_ac, 'sleeper': t_slp, 'rating': rat,
                    'dep': time(dep_hour, dep_min), 'arr': time(arr_hour, arr_min), 'dur': dur_str,
                    'board': f"{route.origin.name} Railway Station (PF 1)",
                    'drop': f"{route.destination.name} Railway Station (PF 2)",
                    'amenities': 'Pantry Services, Clean Toilets, Mobile Charging',
                })
                counter += 1

        self.stdout.write(self.style.NOTICE(f"Populating {len(services_blueprint)} transport services with schedules and seat layouts..."))

        transports_created = 0
        total_seats_created = 0

        for s_data in services_blueprint:
            route = s_data['route']
            if not route:
                continue

            transport, _ = Transport.objects.update_or_create(
                service_number=s_data['number'],
                defaults={
                    'transport_type': s_data['type'],
                    'service_name': s_data['name'],
                    'operator': s_data['operator'],
                    'route': route,
                    'vehicle_type': s_data['vehicle_type'],
                    'total_seats': s_data['seats'],
                    'base_fare': Decimal(str(s_data['fare'])),
                    'has_ac': s_data['ac'],
                    'is_sleeper': s_data['sleeper'],
                    'rating': Decimal(str(s_data['rating'])),
                    'amenities': s_data['amenities'],
                    'is_active': True,
                }
            )
            transports_created += 1

            # Schedule
            Schedule.objects.update_or_create(
                transport=transport,
                defaults={
                    'departure_time': s_data['dep'],
                    'arrival_time': s_data['arr'],
                    'duration_text': s_data['dur'],
                    'boarding_point': s_data['board'],
                    'dropping_point': s_data['drop'],
                    'runs_daily': True,
                    'days_of_week': 'Mon,Tue,Wed,Thu,Fri,Sat,Sun',
                    'is_active': True,
                }
            )

            # Generate realistic seat layout if not already created
            if transport.seats.count() < transport.total_seats:
                transport.seats.all().delete()
                new_seats = []
                
                if transport.transport_type == 'BUS':
                    if transport.is_sleeper:
                        # 2+1 Sleeper Layout (Lower & Upper deck)
                        rows = transport.total_seats // 3
                        for r in range(1, rows + 1):
                            # Lower deck: L1 (single window), L2, L3 (double window/aisle)
                            new_seats.append(Seat(transport=transport, seat_number=f"L{r}A", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=1))
                            new_seats.append(Seat(transport=transport, seat_number=f"L{r}B", seat_type='AISLE', deck='LOWER', row_num=r, col_num=2))
                            new_seats.append(Seat(transport=transport, seat_number=f"L{r}C", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=3))
                            # Upper deck
                            new_seats.append(Seat(transport=transport, seat_number=f"U{r}A", seat_type='WINDOW', deck='UPPER', row_num=r, col_num=1))
                            new_seats.append(Seat(transport=transport, seat_number=f"U{r}B", seat_type='AISLE', deck='UPPER', row_num=r, col_num=2))
                            new_seats.append(Seat(transport=transport, seat_number=f"U{r}C", seat_type='WINDOW', deck='UPPER', row_num=r, col_num=3))
                    else:
                        # 2+2 Seater Layout
                        rows = transport.total_seats // 4
                        for r in range(1, rows + 1):
                            new_seats.append(Seat(transport=transport, seat_number=f"{chr(64+r)}1", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=1))
                            new_seats.append(Seat(transport=transport, seat_number=f"{chr(64+r)}2", seat_type='AISLE', deck='LOWER', row_num=r, col_num=2))
                            new_seats.append(Seat(transport=transport, seat_number=f"{chr(64+r)}3", seat_type='AISLE', deck='LOWER', row_num=r, col_num=3))
                            new_seats.append(Seat(transport=transport, seat_number=f"{chr(64+r)}4", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=4))
                else:
                    # TRAIN Layout (Coaches with berths / seats)
                    if transport.is_sleeper:
                        # Sleeper/AC 3-Tier Coach layout
                        berths = ['LOWER', 'MIDDLE_BERTH', 'UPPER', 'LOWER', 'MIDDLE_BERTH', 'UPPER', 'SIDE_LOWER', 'SIDE_UPPER']
                        num_compartments = (transport.total_seats + 7) // 8
                        seat_counter = 1
                        for comp in range(1, num_compartments + 1):
                            for b_type in berths:
                                if seat_counter > transport.total_seats:
                                    break
                                new_seats.append(Seat(
                                    transport=transport,
                                    seat_number=f"S1-{seat_counter}",
                                    seat_type=b_type,
                                    deck='LOWER',
                                    row_num=comp,
                                    col_num=(seat_counter % 8) or 8
                                ))
                                seat_counter += 1
                    else:
                        # Chair Car (3+2 or 2+2)
                        rows = transport.total_seats // 4
                        for r in range(1, rows + 1):
                            new_seats.append(Seat(transport=transport, seat_number=f"C1-{r}A", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=1))
                            new_seats.append(Seat(transport=transport, seat_number=f"C1-{r}B", seat_type='AISLE', deck='LOWER', row_num=r, col_num=2))
                            new_seats.append(Seat(transport=transport, seat_number=f"C1-{r}C", seat_type='AISLE', deck='LOWER', row_num=r, col_num=3))
                            new_seats.append(Seat(transport=transport, seat_number=f"C1-{r}D", seat_type='WINDOW', deck='LOWER', row_num=r, col_num=4))

                Seat.objects.bulk_create(new_seats[:transport.total_seats])
                total_seats_created += len(new_seats[:transport.total_seats])

        self.stdout.write(self.style.SUCCESS(
            f"Successfully seeded {transports_created} transport services and {total_seats_created} individual seats."
        ))

        # 5. Create realistic sample bookings for today & upcoming dates (e.g. 2026-09-20)
        # to ensure booked seats realistically show as unavailable in seat maps!
        target_dates = [
            date.today() + timedelta(days=1),
            date.today() + timedelta(days=3),
            date(2026, 9, 20),
        ]

        sample_services = Transport.objects.filter(route__origin__name='Madurai', route__destination__name='Chennai')[:4]
        for t_service in sample_services:
            schedule = t_service.schedules.first()
            if not schedule:
                continue

            for t_date in target_dates:
                # Book 3 to 6 seats randomly on that date
                available_seats = list(t_service.seats.all()[:8])
                booked_seats = available_seats[:4]

                if not Booking.objects.filter(transport=t_service, journey_date=t_date).exists():
                    ref = Booking.generate_reference()
                    booking = Booking.objects.create(
                        booking_reference=ref,
                        user=demo_user,
                        contact_name='Mohamed Affan',
                        contact_email='mohamedaffan082@gmail.com',
                        contact_phone='+91 98401 23456',
                        transport=t_service,
                        schedule=schedule,
                        journey_date=t_date,
                        total_passengers=len(booked_seats),
                        adult_count=len(booked_seats),
                        teen_count=0,
                        child_count=0,
                        base_fare_per_seat=t_service.base_fare,
                        passenger_fare_subtotal=t_service.base_fare * len(booked_seats),
                        service_fee=Decimal('35.00'),
                        total_amount=(t_service.base_fare * len(booked_seats)) + Decimal('35.00'),
                        status='CONFIRMED',
                    )

                    for idx, seat_obj in enumerate(booked_seats):
                        SeatReservation.objects.get_or_create(
                            seat=seat_obj,
                            journey_date=t_date,
                            defaults={'booking': booking, 'is_active': True}
                        )
                        Passenger.objects.create(
                            booking=booking,
                            seat=seat_obj,
                            full_name=f"Passenger {idx+1}",
                            age=28 + idx,
                            gender='M' if idx % 2 == 0 else 'F',
                            category='ADULT',
                            fare=t_service.base_fare,
                        )

                    Payment.objects.create(
                        booking=booking,
                        transaction_id=f"TXN-{random.randint(10000000, 99999999)}",
                        payment_method='UPI',
                        amount=booking.total_amount,
                        status='SUCCESS',
                    )

        self.stdout.write(self.style.SUCCESS("TRAVELGO sample bookings seeded successfully!"))
