from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('<int:schedule_id>/passengers/', views.passenger_details_view, name='passenger_details'),
    path('<str:booking_reference>/pay/', views.payment_gateway_view, name='payment_gateway'),
    path('ticket/<str:booking_reference>/', views.ticket_view, name='ticket'),
    path('my-bookings/', views.my_bookings_view, name='my_bookings'),
    path('details/<str:booking_reference>/', views.booking_detail_view, name='booking_detail'),
    path('cancel/<str:booking_reference>/', views.cancel_booking_view, name='cancel_booking'),
]
