from django.urls import path
from . import views

app_name = 'transport'

urlpatterns = [
    path('<int:schedule_id>/seats/', views.seat_selection_view, name='seat_selection'),
    path('api/cities/', views.cities_search_api, name='cities_api'),
]
