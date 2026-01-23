from django.contrib import admin
from .models import Avis, Location, Reservation, RouteFare, VehicleType

@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ('nom', 'note', 'commentaire', 'date_creation')
    search_fields = ('nom', 'commentaire')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('nom_client', 'trajet', 'date_depart', 'statut')
    list_filter = ('statut', 'date_depart')
    search_fields = ('nom_client', 'prenom_client', 'trajet', 'email_client')
    actions = ['confirmer_reservation', 'annuler_reservation']

    def confirmer_reservation(self, request, queryset):
        queryset.update(statut='confirmee')
    confirmer_reservation.short_description = "Confirmer les réservations sélectionnées"

    def annuler_reservation(self, request, queryset):
        queryset.update(statut='annulee')
    annuler_reservation.short_description = "Annuler les réservations sélectionnées"


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('iata_code', 'name', 'location_type', 'city', 'country', 'is_active')
    list_filter = ('is_active', 'location_type', 'country')
    search_fields = ('iata_code', 'name', 'location_type', 'city', 'country')
    ordering = ('location_type', 'iata_code')


@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'label', 'capacity', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'label')
    ordering = ('capacity', 'label')


@admin.register(RouteFare)
class RouteFareAdmin(admin.ModelAdmin):
    list_display = ('origin', 'destination', 'trip_type', 'vehicle_type', 'price', 'currency', 'is_active')
    list_filter = ('is_active', 'trip_type', 'vehicle_type', 'currency')
    search_fields = (
        'origin__iata_code',
        'origin__name',
        'destination__iata_code',
        'destination__name',
    )
    ordering = ('origin__iata_code', 'destination__iata_code', 'vehicle_type__capacity', 'trip_type')
