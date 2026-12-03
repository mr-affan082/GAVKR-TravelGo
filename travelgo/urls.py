"""
URL configuration for travelgo project.
"""
from django.contrib import admin
from django.urls import path, include
import accounts.views as account_views
import booking.views as booking_views
import core.views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Core travel booking URLs
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('transport/', include('transport.urls')),
    path('booking/', include('booking.urls')),

    # User-requested top-level URL shortcuts
    path('login/', account_views.login_view, name='login_shortcut'),
    path('register/', account_views.register_view, name='register_shortcut'),
    path('logout/', account_views.logout_view, name='logout_shortcut'),
    path('profile/', account_views.profile_view, name='profile_shortcut'),
    path('my-bookings/', booking_views.my_bookings_view, name='my_bookings_shortcut'),
    path('ticket/<str:booking_reference>/', booking_views.ticket_view, name='ticket_shortcut'),
]

handler404 = 'core.views.custom_404'
handler500 = 'core.views.custom_500'
