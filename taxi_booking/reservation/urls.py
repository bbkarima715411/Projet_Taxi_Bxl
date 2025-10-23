from django.urls import path
from . import views
from .views import supprimer_avis

urlpatterns = [
    path('', views.home, name='home'),
    path('create/', views.create_reservation, name='create_reservation'),
    path('success/', views.reservation_success, name='reservation_success'),
    path('reservation/', views.reservation, name='reservation'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('tarifs/', views.tarifs, name='tarifs'),
    path('avis/', views.avis, name='avis'),
    path('mes-reservations/', views.liste_reservations, name='liste_reservations'),
    path('supprimer-avis/<int:avis_id>/', supprimer_avis, name='supprimer_avis'),
]
