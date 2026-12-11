CREATE DATABASE IF NOT EXISTS appointment_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE appointment_db;

CREATE TABLE client (
  id_client INT AUTO_INCREMENT PRIMARY KEY,
  nom VARCHAR(50) NOT NULL,
  prenom VARCHAR(50) NOT NULL,
  telephone VARCHAR(20),
  email VARCHAR(100),
  date_naissance DATE
);

CREATE TABLE docteur (
  id_docteur INT AUTO_INCREMENT PRIMARY KEY,
  nom VARCHAR(50) NOT NULL,
  prenom VARCHAR(50) NOT NULL,
  specialite VARCHAR(80) NOT NULL,
  telephone VARCHAR(20)
);

CREATE TABLE service (
  id_service INT AUTO_INCREMENT PRIMARY KEY,
  nom_service VARCHAR(100) NOT NULL,
  duree_minutes INT NOT NULL,
  prix DECIMAL(8,2) NOT NULL,
  id_docteur INT NOT NULL,
  FOREIGN KEY (id_docteur) REFERENCES docteur(id_docteur)
);

CREATE TABLE disponibilite (
  id_dispo INT AUTO_INCREMENT PRIMARY KEY,
  jour_semaine VARCHAR(10) NOT NULL,
  heure_debut TIME NOT NULL,
  heure_fin TIME NOT NULL,
  id_docteur INT NOT NULL,
  FOREIGN KEY (id_docteur) REFERENCES docteur(id_docteur)
);

CREATE TABLE rendez_vous (
  id_rdv INT AUTO_INCREMENT PRIMARY KEY,
  date_rdv DATE NOT NULL,
  heure_debut TIME NOT NULL,
  heure_fin TIME NOT NULL,
  statut ENUM('en_attente','confirme','annule','termine') NOT NULL DEFAULT 'en_attente',
  motif VARCHAR(255),
  id_client INT NOT NULL,
  id_service INT NOT NULL,
  FOREIGN KEY (id_client) REFERENCES client(id_client) ON DELETE CASCADE,
  FOREIGN KEY (id_service) REFERENCES service(id_service)
);

-- Donnees de test
INSERT INTO docteur (nom, prenom, specialite, telephone) VALUES
 ('Alami', 'Youssef', 'Generaliste', '0600000001'),
 ('Benani', 'Sara', 'Dentiste', '0600000002');

INSERT INTO service (nom_service, duree_minutes, prix, id_docteur) VALUES
 ('Consultation generale', 30, 150.00, 1),
 ('Detartrage', 45, 300.00, 2);

INSERT INTO disponibilite (jour_semaine, heure_debut, heure_fin, id_docteur) VALUES
 ('Lundi', '09:00:00', '17:00:00', 1),
 ('Mardi', '09:00:00', '17:00:00', 1),
 ('Mercredi', '09:00:00', '17:00:00', 1),
 ('Jeudi', '09:00:00', '17:00:00', 1),
 ('Vendredi', '09:00:00', '17:00:00', 1),
 ('Lundi', '10:00:00', '18:00:00', 2),
 ('Mercredi', '10:00:00', '18:00:00', 2),
 ('Vendredi', '10:00:00', '18:00:00', 2);

INSERT INTO client (nom, prenom, telephone, email) VALUES
 ('Idrissi', 'Amine', '0611111111', 'amine@example.com');