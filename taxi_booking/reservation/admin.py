from django.contrib import admin
from .models import Reservation
from django.contrib import admin
from .models import Avis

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
