from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('results/', views.results_view, name='results'),
    path('search/', views.results_view, name='search'),
]
