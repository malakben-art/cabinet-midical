"""Classes DAO (Data Access Object) : tout le SQL est ici."""

from datetime import date, datetime, timedelta

from models import (Client, Docteur, Service, Disponibilite, RendezVous,
                    JOURS, STATUTS)


class RendezVousError(Exception):
    """Erreur metier (creneau occupe, hors disponibilite, etc.)."""



class ClientDAO:
    def __init__(self, db):
        self.db = db

    def ajouter(self, client):
        sql = ("INSERT INTO client (nom, prenom, telephone, email, date_naissance) "
               "VALUES (%s, %s, %s, %s, %s)")
        client.id_client = self.db.execute(
            sql, (client.nom, client.prenom, client.telephone or None,
                  client.email or None, client.date_naissance))
        return client

    def lister(self):
        rows = self.db.fetch_all("SELECT * FROM client ORDER BY nom, prenom")
        return [Client(**r) for r in rows]

    def trouver(self, id_client):
        row = self.db.fetch_one("SELECT * FROM client WHERE id_client = %s", (id_client,))
        return Client(**row) if row else None

    def modifier(self, client):
        sql = ("UPDATE client SET nom=%s, prenom=%s, telephone=%s, email=%s, "
               "date_naissance=%s WHERE id_client=%s")
        self.db.execute(sql, (client.nom, client.prenom, client.telephone or None,
                              client.email or None, client.date_naissance,
                              client.id_client))

    def supprimer(self, id_client):
        self.db.execute("DELETE FROM client WHERE id_client = %s", (id_client,))



class DocteurDAO:
    def __init__(self, db):
        self.db = db

    def ajouter(self, d):
        sql = ("INSERT INTO docteur (nom, prenom, specialite, telephone) "
               "VALUES (%s, %s, %s, %s)")
        d.id_docteur = self.db.execute(sql, (d.nom, d.prenom, d.specialite,
                                             d.telephone or None))
        return d

    def lister(self):
        rows = self.db.fetch_all("SELECT * FROM docteur ORDER BY nom, prenom")
        return [Docteur(**r) for r in rows]

    def trouver(self, id_docteur):
        row = self.db.fetch_one("SELECT * FROM docteur WHERE id_docteur = %s",
                                (id_docteur,))
        return Docteur(**row) if row else None



class ServiceDAO:
    def __init__(self, db):
        self.db = db

    def ajouter(self, s):
        sql = ("INSERT INTO service (nom_service, duree_minutes, prix, id_docteur) "
               "VALUES (%s, %s, %s, %s)")
        s.id_service = self.db.execute(sql, (s.nom_service, s.duree_minutes,
                                             s.prix, s.id_docteur))
        return s

    def lister_details(self):
        """Services + nom du docteur qui les assure (jointure)."""
        return self.db.fetch_all(
            "SELECT s.id_service, s.nom_service, s.duree_minutes, s.prix, "
            "CONCAT('Dr ', d.nom, ' ', d.prenom) AS docteur "
            "FROM service s JOIN docteur d ON d.id_docteur = s.id_docteur "
            "ORDER BY s.id_service")

    def trouver(self, id_service):
        row = self.db.fetch_one("SELECT * FROM service WHERE id_service = %s",
                                (id_service,))
        if not row:
            return None
        row["prix"] = float(row["prix"])      
        return Service(**row)



class DisponibiliteDAO:
    def __init__(self, db):
        self.db = db

    def ajouter(self, d):
        sql = ("INSERT INTO disponibilite (jour_semaine, heure_debut, heure_fin, id_docteur) "
               "VALUES (%s, %s, %s, %s)")
        d.id_dispo = self.db.execute(sql, (d.jour_semaine, d.heure_debut,
                                           d.heure_fin, d.id_docteur))
        return d

    def lister_par_docteur(self, id_docteur):
        rows = self.db.fetch_all(
            "SELECT * FROM disponibilite WHERE id_docteur = %s", (id_docteur,))
        return [Disponibilite(**r) for r in rows]

    def est_disponible(self, id_docteur, date_rdv, debut, fin):
        """Le docteur travaille-t-il ce jour-la, entre 'debut' et 'fin' ?"""
        jour = JOURS[date_rdv.weekday()]
        row = self.db.fetch_one(
            "SELECT COUNT(*) AS n FROM disponibilite "
            "WHERE id_docteur = %s AND jour_semaine = %s "
            "AND heure_debut <= %s AND heure_fin >= %s",
            (id_docteur, jour, debut, fin))
        return row["n"] > 0



class RendezVousDAO:
    def __init__(self, db, service_dao, dispo_dao):
        self.db = db
        self.service_dao = service_dao
        self.dispo_dao = dispo_dao

    def _chevauche(self, id_docteur, date_rdv, debut, fin):
        """Y a-t-il deja un rendez-vous (non annule) de ce docteur qui se chevauche ?"""
        row = self.db.fetch_one(
            "SELECT COUNT(*) AS n FROM rendez_vous r "
            "JOIN service s ON s.id_service = r.id_service "
            "WHERE s.id_docteur = %s AND r.date_rdv = %s AND r.statut <> 'annule' "
            "AND %s < r.heure_fin AND %s > r.heure_debut",
            (id_docteur, date_rdv, debut, fin))
        return row["n"] > 0

    def creer(self, rdv):
        
        if self.db.fetch_one("SELECT 1 AS ok FROM client WHERE id_client = %s",
                             (rdv.id_client,)) is None:
            raise RendezVousError("Client introuvable.")
        service = self.service_dao.trouver(rdv.id_service)
        if service is None:
            raise RendezVousError("Service introuvable.")
        if datetime.combine(rdv.date_rdv, rdv.heure_debut) < datetime.now():
            raise RendezVousError("La date est dans le passe.")

        
        debut_dt = datetime.combine(rdv.date_rdv, rdv.heure_debut)
        fin_dt = debut_dt + timedelta(minutes=service.duree_minutes)
        if fin_dt.date() != rdv.date_rdv:
            raise RendezVousError("Le rendez-vous depasse minuit.")
        rdv.heure_fin = fin_dt.time()

        
        if not self.dispo_dao.est_disponible(service.id_docteur, rdv.date_rdv,
                                             rdv.heure_debut, rdv.heure_fin):
            raise RendezVousError("Le docteur n'est pas disponible a ce moment-la.")
        if self._chevauche(service.id_docteur, rdv.date_rdv,
                           rdv.heure_debut, rdv.heure_fin):
            raise RendezVousError("Ce creneau est deja pris.")

        
        sql = ("INSERT INTO rendez_vous (date_rdv, heure_debut, heure_fin, statut, "
               "motif, id_client, id_service) VALUES (%s, %s, %s, %s, %s, %s, %s)")
        rdv.id_rdv = self.db.execute(
            sql, (rdv.date_rdv, rdv.heure_debut, rdv.heure_fin, rdv.statut,
                  rdv.motif or None, rdv.id_client, rdv.id_service))
        return rdv

    def lister_details(self):
        return self.db.fetch_all(
            "SELECT r.id_rdv, r.date_rdv, r.heure_debut, r.heure_fin, r.statut, "
            "r.motif, CONCAT(c.nom, ' ', c.prenom) AS client, "
            "CONCAT('Dr ', d.nom, ' ', d.prenom) AS docteur, "
            "s.nom_service, s.prix "
            "FROM rendez_vous r "
            "JOIN client c  ON c.id_client  = r.id_client "
            "JOIN service s ON s.id_service = r.id_service "
            "JOIN docteur d ON d.id_docteur = s.id_docteur "
            "ORDER BY r.date_rdv, r.heure_debut")

    def changer_statut(self, id_rdv, statut):
        if statut not in STATUTS:
            raise RendezVousError(f"Statut invalide. Choix : {', '.join(STATUTS)}")
        if self.db.fetch_one("SELECT 1 AS ok FROM rendez_vous WHERE id_rdv = %s",
                             (id_rdv,)) is None:
            raise RendezVousError("Rendez-vous introuvable.")
        self.db.execute("UPDATE rendez_vous SET statut = %s WHERE id_rdv = %s",
                        (statut, id_rdv))

    def stats_par_docteur(self):
        return self.db.fetch_all(
            "SELECT CONCAT('Dr ', d.nom, ' ', d.prenom) AS docteur, "
            "COUNT(r.id_rdv) AS nb_rdv, "
            "COALESCE(SUM(CASE WHEN r.statut = 'termine' THEN s.prix END), 0) AS chiffre_affaires "
            "FROM docteur d "
            "LEFT JOIN service s ON s.id_docteur = d.id_docteur "
            "LEFT JOIN rendez_vous r ON r.id_service = s.id_service "
            "GROUP BY d.id_docteur, docteur")
    