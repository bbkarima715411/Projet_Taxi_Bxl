from django import forms
from .models import Reservation, Avis

class ReservationForm(forms.ModelForm):
    def clean_nb_passagers(self):
        nb_passagers = self.cleaned_data.get('nb_passagers')
        if nb_passagers is None:
            raise forms.ValidationError("Veuillez indiquer le nombre de passagers.")
        if nb_passagers < 1 or nb_passagers > 8:
            raise forms.ValidationError("Le nombre de passagers doit être compris entre 1 et 8.")
        return nb_passagers

    class Meta:
        model = Reservation
        fields = [
            'lieu_depart',
            'lieu_arrivee',
            'date_depart',
            'nom_client',
            'prenom_client',
            'email_client',
            'telephone_client',
            'nb_passagers',
            'type_vehicule',
            'bagages',
            'remarques',
            'trajet',
        ]
        widgets = {
            'date_depart': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'lieu_depart': forms.TextInput(attrs={'placeholder': 'Adresse de départ'}),
            'lieu_arrivee': forms.TextInput(attrs={'placeholder': "Adresse d'arrivée"}),
            'nom_client': forms.TextInput(attrs={'placeholder': 'Votre nom'}),
            'prenom_client': forms.TextInput(attrs={'placeholder': 'Votre prénom'}),
            'email_client': forms.EmailInput(attrs={'placeholder': 'votre@email.com'}),
            'telephone_client': forms.TextInput(attrs={'placeholder': '+32...', 'inputmode': 'tel'}),
            'nb_passagers': forms.NumberInput(attrs={'min': 1, 'max': 8}),
            'bagages': forms.TextInput(attrs={'placeholder': 'Optionnel (ex: 2 valises, 1 poussette)'}),
            'remarques': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optionnel (code porte, enfant, besoin particulier...)'}),
            'trajet': forms.TextInput(attrs={'placeholder': 'Optionnel (ex: Aéroport -> Centre-ville)'}),
        }

class AvisClientForm(forms.ModelForm):
    class Meta:
        model = Avis
        fields = ['nom', 'commentaire', 'note']
        widgets = {
            'commentaire': forms.Textarea(attrs={'rows': 4}),
            'note': forms.Select(choices=[(i, str(i)) for i in range(1, 6)]),
        }