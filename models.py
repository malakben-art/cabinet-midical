"""Les classes 'modeles' : une classe = une table de la base."""

from dataclasses import dataclass
from datetime import date, time, timedelta
from typing import Optional

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
STATUTS = ("en_attente", "confirme", "annule", "termine")


def fmt_time(t):
    """Affiche une heure en HH:MM.
    (MySQL renvoie les colonnes TIME sous forme de timedelta.)"""
    if isinstance(t, timedelta):
        minutes = int(t.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return t.strftime("%H:%M")


@dataclass
class Client:
    nom: str
    prenom: str
    telephone: str = ""
    email: str = ""
    date_naissance: Optional[date] = None
    id_client: Optional[int] = None

    def __str__(self):
        return (f"[{self.id_client}] {self.nom} {self.prenom} | "
                f"{self.telephone or '-'} | {self.email or '-'}")


@dataclass
class Docteur:
    nom: str
    prenom: str
    specialite: str
    telephone: str = ""
    id_docteur: Optional[int] = None

    def __str__(self):
        return f"[{self.id_docteur}] Dr {self.nom} {self.prenom} ({self.specialite})"


@dataclass
class Service:
    nom_service: str
    duree_minutes: int
    prix: float
    id_docteur: int
    id_service: Optional[int] = None

    def __str__(self):
        return (f"[{self.id_service}] {self.nom_service} | "
                f"{self.duree_minutes} min | {self.prix} DH")


@dataclass
class Disponibilite:
    jour_semaine: str
    heure_debut: object      
    heure_fin: object
    id_docteur: int
    id_dispo: Optional[int] = None

    def __str__(self):
        return (f"{self.jour_semaine}: {fmt_time(self.heure_debut)} "
                f"-> {fmt_time(self.heure_fin)}")
@dataclass
class RendezVous:
    date_rdv: date
    heure_debut: time
    id_client: int
    id_service: int
    motif: str = ""
    statut: str = "en_attente"
    heure_fin: Optional[time] = None     
    id_rdv: Optional[int] = None