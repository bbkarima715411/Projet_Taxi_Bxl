from django.db import models

class Reservation(models.Model):
    TYPE_VEHICULE_CHOICES = [
        ('auto', 'Automatique'),
        ('taxi', 'Taxi'),
        ('van', 'Van 8 places'),
    ]

    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('annulee', 'Annulée'),
    ]

    trajet = models.CharField(max_length=255)
    lieu_depart = models.CharField(max_length=255)
    lieu_arrivee = models.CharField(max_length=255)
    date_depart = models.DateTimeField()
    nom_client = models.CharField(max_length=100)
    prenom_client = models.CharField(max_length=100)
    email_client = models.EmailField()
    telephone_client = models.CharField(max_length=30, blank=True, default='')
    nb_passagers = models.PositiveSmallIntegerField(default=1)
    type_vehicule = models.CharField(max_length=10, choices=TYPE_VEHICULE_CHOICES, default='auto')
    bagages = models.CharField(max_length=100, blank=True)
    remarques = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')

    def type_vehicule_effectif(self):
        if self.type_vehicule == 'auto':
            return 'van' if (self.nb_passagers or 1) > 4 else 'taxi'
        return self.type_vehicule

    def __str__(self):
        return f"Réservation de {self.nom_client} {self.prenom_client} - {self.trajet} ({self.get_statut_display()})"

class Avis(models.Model):
    nom = models.CharField(max_length=100)
    note = models.IntegerField()
    commentaire = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} - {self.note}/5"


class Location(models.Model):
    LOCATION_TYPE_CHOICES = [
        ('airport', 'Aéroport'),
        ('station', 'Gare'),
    ]

    name = models.CharField(max_length=255)
    city = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=120, blank=True)
    iata_code = models.CharField(max_length=10, unique=True)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPE_CHOICES, default='airport')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        if self.city and self.country:
            return f"{self.name} ({self.iata_code}) - {self.city}, {self.country}"
        return f"{self.name} ({self.iata_code})"


class VehicleType(models.Model):
    code = models.CharField(max_length=20, unique=True)
    label = models.CharField(max_length=80)
    capacity = models.PositiveSmallIntegerField(default=4)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.label} ({self.capacity} places)"


class RouteFare(models.Model):
    TRIP_TYPE_CHOICES = [
        ('one_way', 'Aller'),
        ('round_trip', 'Aller-retour'),
    ]

    origin = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='fares_origin')
    destination = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='fares_destination')
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.CASCADE)
    trip_type = models.CharField(max_length=20, choices=TRIP_TYPE_CHOICES, default='one_way')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('origin', 'destination', 'vehicle_type', 'trip_type')

    def __str__(self):
        return f"{self.origin.iata_code} -> {self.destination.iata_code} ({self.get_trip_type_display()}) - {self.vehicle_type.label}: {self.price} {self.currency}"
