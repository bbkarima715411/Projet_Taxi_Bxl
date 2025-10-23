from django import forms
from .models import Reservation, Avis

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['trajet', 'lieu_depart', 'lieu_arrivee', 'date_depart', 'nom_client', 'prenom_client', 'email_client']
        widgets = {
            'date_depart': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class AvisClientForm(forms.ModelForm):
    class Meta:
        model = Avis
        fields = ['nom', 'commentaire', 'note']
        widgets = {
            'commentaire': forms.Textarea(attrs={'rows': 4}),
            'note': forms.Select(choices=[(i, str(i)) for i in range(1, 6)]),
        }