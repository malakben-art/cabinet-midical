"""Appointment Management System - application console.
Lancer :  python main.py
"""

from datetime import datetime

import mysql.connector

from database import Database
from dao import (ClientDAO, DocteurDAO, ServiceDAO, DisponibiliteDAO,
                 RendezVousDAO, RendezVousError)
from models import (Client, Docteur, Service, Disponibilite, RendezVous,
                    JOURS, STATUTS, fmt_time)


def lire_date(message):
    return datetime.strptime(input(message).strip(), "%Y-%m-%d").date()


def lire_heure(message):
    return datetime.strptime(input(message).strip(), "%H:%M").time()


class App:
    MENU = """
========== APPOINTMENT MANAGEMENT SYSTEM ==========
 1. Ajouter un client
 2. Lister les clients
 3. Supprimer un client
 4. Lister les docteurs
 5. Lister les services
 6. Voir les disponibilites d'un docteur
 7. Prendre un rendez-vous
 8. Lister les rendez-vous
 9. Changer le statut d'un rendez-vous (annuler, confirmer...)
10. Statistiques par docteur
11. Modifier un client
12. Ajouter un docteur
13. Ajouter un service
14. Ajouter une disponibilite
 0. Quitter
==================================================="""

    def __init__(self):
        self.db = Database()
        self.clients = ClientDAO(self.db)
        self.docteurs = DocteurDAO(self.db)
        self.services = ServiceDAO(self.db)
        self.dispos = DisponibiliteDAO(self.db)
        self.rdvs = RendezVousDAO(self.db, self.services, self.dispos)

    
    def ajouter_client(self):
        nom = input("Nom : ").strip()
        prenom = input("Prenom : ").strip()
        if not nom or not prenom:
            print("Le nom et le prenom sont obligatoires.")
            return
        tel = input("Telephone : ").strip()
        email = input("Email : ").strip()
        naiss = input("Date de naissance (AAAA-MM-JJ, vide = aucune) : ").strip()
        date_naiss = datetime.strptime(naiss, "%Y-%m-%d").date() if naiss else None
        c = self.clients.ajouter(Client(nom, prenom, tel, email, date_naiss))
        print(f"Client ajoute avec l'id {c.id_client}.")

    def lister_clients(self):
        liste = self.clients.lister()
        if not liste:
            print("Aucun client.")
        for c in liste:
            print(c)

    def supprimer_client(self):
        self.lister_clients()
        id_client = int(input("Id du client a supprimer : "))
        c = self.clients.trouver(id_client)
        if c is None:
            print("Client introuvable.")
            return
        rep = input(f"Supprimer {c.nom} {c.prenom} et tous ses rendez-vous ? (o/n) : ")
        if rep.strip().lower() != "o":
            print("Suppression annulee.")
            return
        self.clients.supprimer(id_client)
        print("Client supprime.")

    def modifier_client(self):
        self.lister_clients()
        id_client = int(input("Id du client a modifier : "))
        c = self.clients.trouver(id_client)
        if c is None:
            print("Client introuvable.")
            return
        print("Laisse vide pour garder la valeur actuelle.")
        nom = input(f"Nom [{c.nom}] : ").strip()
        prenom = input(f"Prenom [{c.prenom}] : ").strip()
        tel = input(f"Telephone [{c.telephone or '-'}] : ").strip()
        email = input(f"Email [{c.email or '-'}] : ").strip()
        naiss = input("Date de naissance (AAAA-MM-JJ) : ").strip()

        c.nom = nom or c.nom
        c.prenom = prenom or c.prenom
        c.telephone = tel or c.telephone
        c.email = email or c.email
        if naiss:
            c.date_naissance = datetime.strptime(naiss, "%Y-%m-%d").date()

        self.clients.modifier(c)
        print("Client modifie.")

    def lister_docteurs(self):
        for d in self.docteurs.lister():
            print(d)
               
    def ajouter_docteur(self):
        nom = input("Nom : ").strip()
        prenom = input("Prenom : ").strip()
        specialite = input("Specialite : ").strip()
        if not nom or not prenom or not specialite:
            print("Nom, prenom et specialite sont obligatoires.")
            return
        tel = input("Telephone : ").strip()
        d = self.docteurs.ajouter(Docteur(nom, prenom, specialite, tel))
        print(f"Docteur ajoute avec l'id {d.id_docteur}.")

    def ajouter_service(self):
        self.lister_docteurs()
        id_docteur = int(input("Id du docteur qui assure le service : "))
        if self.docteurs.trouver(id_docteur) is None:
            print("Docteur introuvable.")
            return
        nom = input("Nom du service : ").strip()
        if not nom:
            print("Le nom du service est obligatoire.")
            return
        duree = int(input("Duree (minutes) : "))
        prix = float(input("Prix (DH) : "))
        if duree <= 0 or prix < 0:
            print("La duree doit etre > 0 et le prix >= 0.")
            return
        s = self.services.ajouter(Service(nom, duree, prix, id_docteur))
        print(f"Service ajoute avec l'id {s.id_service}.")

    def lister_services(self):
        for s in self.services.lister_details():
            print(f"[{s['id_service']}] {s['nom_service']} | {s['duree_minutes']} min | "
                  f"{s['prix']} DH | {s['docteur']}")
            
    def ajouter_service(self):
        self.lister_docteurs()
        id_docteur = int(input("Id du docteur qui assure le service : "))
        if self.docteurs.trouver(id_docteur) is None:
            print("Docteur introuvable.")
            return
        nom = input("Nom du service : ").strip()
        if not nom:
            print("Le nom du service est obligatoire.")
            return
        duree = int(input("Duree (minutes) : "))
        prix = float(input("Prix (DH) : "))
        if duree <= 0 or prix < 0:
            print("La duree doit etre > 0 et le prix >= 0.")
            return
        s = self.services.ajouter(Service(nom, duree, prix, id_docteur))
        print(f"Service ajoute avec l'id {s.id_service}.")

    def ajouter_disponibilite(self):
        self.lister_docteurs()
        id_docteur = int(input("Id du docteur : "))
        if self.docteurs.trouver(id_docteur) is None:
            print("Docteur introuvable.")
            return
        for i, j in enumerate(JOURS, start=1):
            print(f" {i}. {j}")
        num = int(input("Numero du jour : "))
        if not 1 <= num <= 7:
            print("Jour invalide (1 a 7).")
            return
        debut = lire_heure("Heure de debut (HH:MM) : ")
        fin = lire_heure("Heure de fin (HH:MM) : ")
        if fin <= debut:
            print("L'heure de fin doit etre apres l'heure de debut.")
            return
        d = self.dispos.ajouter(Disponibilite(JOURS[num - 1], debut, fin, id_docteur))
        print(f"Disponibilite ajoutee avec l'id {d.id_dispo}.")

    def voir_disponibilites(self):
        self.lister_docteurs()
        id_docteur = int(input("Id du docteur : "))
        liste = self.dispos.lister_par_docteur(id_docteur)
        if not liste:
            print("Aucune disponibilite.")
        for d in liste:
            print(d)

    def prendre_rdv(self):
        self.lister_clients()
        id_client = int(input("Id du client : "))
        self.lister_services()
        id_service = int(input("Id du service : "))
        date_rdv = lire_date("Date (AAAA-MM-JJ) : ")
        heure = lire_heure("Heure de debut (HH:MM) : ")
        motif = input("Motif : ").strip()
        rdv = self.rdvs.creer(RendezVous(date_rdv, heure, id_client, id_service, motif))
        print(f"Rendez-vous #{rdv.id_rdv} cree : {rdv.date_rdv} "
              f"de {fmt_time(rdv.heure_debut)} a {fmt_time(rdv.heure_fin)}.")

    def lister_rdv(self):
        rows = self.rdvs.lister_details()
        if not rows:
            print("Aucun rendez-vous.")
        for r in rows:
            print(f"#{r['id_rdv']} | {r['date_rdv']} "
                  f"{fmt_time(r['heure_debut'])}-{fmt_time(r['heure_fin'])} | "
                  f"{r['statut']:<10} | {r['client']} | {r['docteur']} | "
                  f"{r['nom_service']} ({r['prix']} DH) | {r['motif'] or '-'}")
    def changer_statut(self):
        self.lister_rdv()
        id_rdv = int(input("Id du rendez-vous : "))
        print("Statuts possibles :", ", ".join(STATUTS))
        statut = input("Nouveau statut : ").strip()
        self.rdvs.changer_statut(id_rdv, statut)
        print("Statut modifie.")

    def statistiques(self):
        for s in self.rdvs.stats_par_docteur():
            print(f"{s['docteur']} : {s['nb_rdv']} rdv | "
                  f"chiffre d'affaires (termines) : {s['chiffre_affaires']} DH")

    
    def run(self):
        actions = {
            "1": self.ajouter_client, "2": self.lister_clients,
            "3": self.supprimer_client, "4": self.lister_docteurs,
            "5": self.lister_services, "6": self.voir_disponibilites,
            "7": self.prendre_rdv, "8": self.lister_rdv,
            "9": self.changer_statut, "10": self.statistiques,
            "11": self.modifier_client,"12": self.ajouter_docteur,
            "13": self.ajouter_service,"14": self.ajouter_disponibilite,
        }
        while True:
            print(self.MENU)
            choix = input("Votre choix : ").strip()
            if choix == "0":
                break
            action = actions.get(choix)
            if action is None:
                print("Choix invalide.")
                continue
            try:
                action()
            except RendezVousError as e:
                print("Impossible :", e)
            except ValueError:
                print("Valeur invalide (date = AAAA-MM-JJ, heure = HH:MM, id = nombre).")
            except mysql.connector.Error as e:
                print("Erreur base de donnees :", e)
        self.db.close()
        print("Au revoir !")


if __name__ == "__main__":
    try:
        App().run()
    except mysql.connector.Error as e:
        print("Connexion a MySQL impossible :", e)
        print("Verifiez config.py (user / password / database) et que MySQL est demarre.")