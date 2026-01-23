from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from .forms import ReservationForm, AvisClientForm
from .models import Avis, Location, Reservation, RouteFare, VehicleType
from django.contrib.auth.decorators import login_required

def home(request):
    avis_list = Avis.objects.all().order_by('-date_creation')
    return render(request, 'home.html', {'avis_list': avis_list})

def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        message = request.POST.get('message')

        try:
            # Envoi d'un e-mail de confirmation au client
            send_mail(
                'Confirmation de votre demande - Taxi Booking',
                f"Bonjour,\n\nNous avons bien reçu votre message :\n\n\"{message}\"\n\n"
                "Nous vous répondrons dans les plus brefs délais.\n\n"
                "Merci de nous faire confiance.\n\nCordialement,\nL'équipe Taxi Booking",
                'karimabelabbas701@gmail.com',  # Expéditeur
                [email],  # Destinataire (client)
                fail_silently=False,
            )
            
            # Envoi d'une notification interne (pour vous informer)
            send_mail(
                'Nouveau message de contact - Taxi Booking',
                f"Nouveau message reçu :\n\n"
                f"Email : {email}\n"
                f"Téléphone : {phone or 'Non renseigné'}\n"
                f"Message : {message}\n\n"
                f"Répondez rapidement au client !",
                'karimabelabbas701@gmail.com',  # Expéditeur
                ['karimabelabbas701@gmail.com'],  # Votre email pour recevoir la notification
                fail_silently=False,
            )
            
            messages.success(request, 'Votre message a bien été envoyé. Vous recevrez un e-mail de confirmation.')
            print("✅ Emails de contact envoyés avec succès !")
            
        except Exception as e:
            messages.error(request, 'Erreur lors de l\'envoi du message. Veuillez réessayer.')
            print(f"❌ Erreur lors de l'envoi des emails de contact : {e}")
            
        return redirect('contact')

    return render(request, 'contact.html')

def create_reservation(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save()  # ⬅️ ICI on définit `reservation`
            
            print("Tentative d'envoi d'emails de réservation...")

            try:
                type_vehicule_effectif = reservation.type_vehicule_effectif()

                # Email de confirmation au client
                send_mail(
                    'Confirmation de votre réservation - Taxi Booking',
                    f"Bonjour {reservation.prenom_client} {reservation.nom_client},\n\n"
                    f"Votre réservation a été reçue avec succès !\n\n"
                    f"Détails de votre réservation :\n"
                    f"• Départ : {reservation.lieu_depart}\n"
                    f"• Arrivée : {reservation.lieu_arrivee}\n"
                    f"• Date et heure : {reservation.date_depart.strftime('%d/%m/%Y à %H:%M')}\n\n"
                    f"• Téléphone : {reservation.telephone_client}\n"
                    f"• Passagers : {reservation.nb_passagers}\n"
                    f"• Véhicule : {type_vehicule_effectif.upper()}\n"
                    f"• Bagages : {reservation.bagages or 'Non précisé'}\n"
                    f"• Remarques : {reservation.remarques or 'Aucune'}\n\n"
                    f"Votre réservation est en attente de confirmation par notre équipe.\n"
                    f"Nous vous contacterons rapidement pour finaliser les détails.\n\n"
                    f"Merci de nous faire confiance !\n\n"
                    f"Cordialement,\nL'équipe Taxi Booking\n"
                    f"📞 +32 2 123 45 67",
                    'karimabelabbas701@gmail.com',
                    [reservation.email_client],
                    fail_silently=False,
                )
                
                # Email de notification interne
                send_mail(
                    'Nouvelle réservation reçue - Taxi Booking',
                    f"Nouvelle réservation à traiter :\n\n"
                    f"Client : {reservation.prenom_client} {reservation.nom_client}\n"
                    f"Email : {reservation.email_client}\n"
                    f"Téléphone : {reservation.telephone_client}\n"
                    f"Passagers : {reservation.nb_passagers}\n"
                    f"Véhicule : {type_vehicule_effectif.upper()}\n"
                    f"Bagages : {reservation.bagages or 'Non précisé'}\n"
                    f"Remarques : {reservation.remarques or 'Aucune'}\n"
                    f"Trajet : {reservation.trajet or 'Non renseigné'}\n"
                    f"Départ : {reservation.lieu_depart}\n"
                    f"Arrivée : {reservation.lieu_arrivee}\n"
                    f"Date et heure : {reservation.date_depart.strftime('%d/%m/%Y à %H:%M')}\n"
                    f"Statut : {reservation.statut}\n\n"
                    f"Contactez rapidement le client pour confirmer !",
                    'karimabelabbas701@gmail.com',
                    ['karimabelabbas701@gmail.com'],
                    fail_silently=False,
                )
                
                print("✅ Emails de réservation envoyés avec succès !")
            except Exception as e:
                print(f"❌ Erreur lors de l'envoi des emails de réservation : {e}")

            return redirect('reservation_success')  # Redirection après succès
    else:
        form = ReservationForm()
    return render(request, 'create_reservation.html', {'form': form})

def reservation_success(request):
    return render(request, 'reservation_success.html')

def tarifs(request):
    locations = Location.objects.filter(is_active=True).order_by('iata_code')
    vehicle_types = VehicleType.objects.filter(is_active=True).order_by('capacity', 'label')

    origin_id = request.GET.get('depart')
    destination_id = request.GET.get('arrivee')
    return_origin_id = request.GET.get('depart_retour')
    return_destination_id = request.GET.get('arrivee_retour')
    vehicle_type_id = request.GET.get('vehicule')
    trip_type = request.GET.get('type_trajet') or 'one_way'

    fare = None
    fare_outbound = None
    fare_return = None
    total_price = None
    fare_not_found = False
    submitted = any([origin_id, destination_id, vehicle_type_id, return_origin_id, return_destination_id])

    if trip_type == 'one_way':
        if origin_id and destination_id and vehicle_type_id:
            fare = RouteFare.objects.filter(
                is_active=True,
                origin_id=origin_id,
                destination_id=destination_id,
                vehicle_type_id=vehicle_type_id,
                trip_type='one_way',
            ).first()
            if fare is None:
                fare_not_found = True
    else:
        if origin_id and destination_id and return_origin_id and return_destination_id and vehicle_type_id:
            fare_outbound = RouteFare.objects.filter(
                is_active=True,
                origin_id=origin_id,
                destination_id=destination_id,
                vehicle_type_id=vehicle_type_id,
                trip_type='one_way',
            ).first()
            fare_return = RouteFare.objects.filter(
                is_active=True,
                origin_id=return_origin_id,
                destination_id=return_destination_id,
                vehicle_type_id=vehicle_type_id,
                trip_type='one_way',
            ).first()

            if fare_outbound and fare_return:
                total_price = fare_outbound.price + fare_return.price
            else:
                fare_not_found = True

    return render(
        request,
        'tarifs.html',
        {
            'locations': locations,
            'vehicle_types': vehicle_types,
            'trip_type': trip_type,
            'fare': fare,
            'fare_outbound': fare_outbound,
            'fare_return': fare_return,
            'total_price': total_price,
            'fare_not_found': fare_not_found,
            'submitted': submitted,
            'selected_origin_id': origin_id,
            'selected_destination_id': destination_id,
            'selected_return_origin_id': return_origin_id,
            'selected_return_destination_id': return_destination_id,
            'selected_vehicle_type_id': vehicle_type_id,
        },
    )


def avis(request):
    if request.method == 'POST':
        form = AvisClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('avis')  # Recharger la page après soumission
    else:
        form = AvisClientForm()

    avis_list = Avis.objects.all().order_by('-date_creation')  # Trier du plus récent au plus ancien
    return render(request, 'avis.html', {'form': form, 'avis_list': avis_list})

@login_required
def supprimer_avis(request, avis_id):
    if request.user.is_superuser:  # Vérifie si l'utilisateur est admin
        avis = get_object_or_404(Avis, id=avis_id)
        avis.delete()
    return redirect('avis')  # Redirige vers la page des avis après suppression

FORBIDDEN_WORDS = ['insulte1', 'insulte2', 'mot_inapproprié']

def filtrer_commentaire(commentaire):
    """ Remplace les mots interdits par des étoiles """
    for word in FORBIDDEN_WORDS:
        commentaire = commentaire.replace(word, '*' * len(word))
    return commentaire

def ajouter_avis(request):
    if request.method == "POST":
        nom = request.POST.get('nom')
        note = request.POST.get('note')
        commentaire = request.POST.get('commentaire')

        # Filtrage du commentaire
        commentaire_filtré = filtrer_commentaire(commentaire)

        avis = Avis.objects.create(nom=nom, note=note, commentaire=commentaire_filtré)
        return redirect('avis')

    return render(request, 'ajouter_avis.html')


def liste_reservations(request):
    reservations = Reservation.objects.all().order_by('-date_depart')
    return render(request, 'liste_reservations.html', {'reservations': reservations})
