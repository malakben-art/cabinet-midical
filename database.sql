-- ============================================================
--  Cabinet medical - Appointment Management System
--  Script de creation de la base de donnees (MySQL / MariaDB)
--  Contenu : creation de la base, des 5 tables, puis insertion des donnees
-- ============================================================

DROP DATABASE IF EXISTS appointment_db;
CREATE DATABASE appointment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE appointment_db;

-- ------------------------------------------------------------
--  1) Creation des tables
-- ------------------------------------------------------------

CREATE TABLE client (
    id_client      INT AUTO_INCREMENT PRIMARY KEY,
    nom            VARCHAR(50)  NOT NULL,
    prenom         VARCHAR(50)  NOT NULL,
    telephone      VARCHAR(20),
    email          VARCHAR(100),
    date_naissance DATE
);

CREATE TABLE docteur (
    id_docteur INT AUTO_INCREMENT PRIMARY KEY,
    nom        VARCHAR(50) NOT NULL,
    prenom     VARCHAR(50) NOT NULL,
    specialite VARCHAR(80) NOT NULL,
    telephone  VARCHAR(20)
);

CREATE TABLE service (
    id_service    INT AUTO_INCREMENT PRIMARY KEY,
    nom_service   VARCHAR(100)  NOT NULL,
    duree_minutes INT           NOT NULL,
    prix          DECIMAL(8,2)  NOT NULL,
    id_docteur    INT           NOT NULL,
    FOREIGN KEY (id_docteur) REFERENCES docteur(id_docteur)
);

CREATE TABLE disponibilite (
    id_dispo     INT AUTO_INCREMENT PRIMARY KEY,
    jour_semaine VARCHAR(10) NOT NULL,
    heure_debut  TIME        NOT NULL,
    heure_fin    TIME        NOT NULL,
    id_docteur   INT         NOT NULL,
    FOREIGN KEY (id_docteur) REFERENCES docteur(id_docteur)
);

CREATE TABLE rendez_vous (
    id_rdv      INT AUTO_INCREMENT PRIMARY KEY,
    date_rdv    DATE NOT NULL,
    heure_debut TIME NOT NULL,
    heure_fin   TIME NOT NULL,
    statut      ENUM('en_attente','confirme','annule','termine') NOT NULL DEFAULT 'en_attente',
    motif       VARCHAR(255),
    id_client   INT NOT NULL,
    id_service  INT NOT NULL,
    FOREIGN KEY (id_client)  REFERENCES client(id_client) ON DELETE CASCADE,
    FOREIGN KEY (id_service) REFERENCES service(id_service)
);

-- ------------------------------------------------------------
--  2) Insertion des donnees
--     (ordre impose par les cles etrangeres)
-- ------------------------------------------------------------

INSERT INTO `client` (`id_client`, `nom`, `prenom`, `telephone`, `email`, `date_naissance`) VALUES
(1, 'milod', 'lhaj', '0611111111', 'amine@example.com', NULL),
(2, 'abdrhman', 'guaz', '0613141516', 'abdogaz@email.com', '2006-06-19');

INSERT INTO `docteur` (`id_docteur`, `nom`, `prenom`, `specialite`, `telephone`) VALUES
(1, 'Alami', 'Youssef', 'Generaliste', '0600000001'),
(2, 'Benani', 'Sara', 'Dentiste', '0600000002'),
(3, 'mouad benachour', 'abdo', 'Dentiste', '0612131415');

INSERT INTO `service` (`id_service`, `nom_service`, `duree_minutes`, `prix`, `id_docteur`) VALUES
(1, 'Consultation generale', 30, 150.00, 1),
(2, 'Detartrage', 45, 300.00, 2),
(3, 'Certificat medical', 20, 100.00, 1),
(4, 'Consultation dentaire', 30, 200.00, 3),
(5, 'Consultation generale', 30, 200.00, 2),
(6, 'controle', 20, 150.00, 2);

INSERT INTO `disponibilite` (`id_dispo`, `jour_semaine`, `heure_debut`, `heure_fin`, `id_docteur`) VALUES
(1, 'Lundi', '09:00:00', '17:00:00', 1),
(2, 'Mardi', '09:00:00', '17:00:00', 1),
(3, 'Mercredi', '09:00:00', '17:00:00', 1),
(4, 'Jeudi', '09:00:00', '17:00:00', 1),
(5, 'Vendredi', '09:00:00', '17:00:00', 1),
(6, 'Lundi', '10:00:00', '18:00:00', 2),
(7, 'Mercredi', '10:00:00', '18:00:00', 2),
(8, 'Vendredi', '10:00:00', '18:00:00', 2),
(9, 'Lundi', '09:00:00', '17:00:00', 3),
(10, 'Lundi', '09:00:00', '17:00:00', 2),
(11, 'Lundi', '09:00:00', '17:00:00', 1);

INSERT INTO `rendez_vous` (`id_rdv`, `date_rdv`, `heure_debut`, `heure_fin`, `statut`, `motif`, `id_client`, `id_service`) VALUES
(1, '2026-12-14', '10:00:00', '10:30:00', 'en_attente', 'mal f drs', 1, 4),
(2, '2026-12-14', '10:00:00', '10:20:00', 'en_attente', 'doleur de dos', 2, 3),
(3, '2026-12-14', '10:20:00', '10:50:00', 'en_attente', 'test creneau libre', 1, 1);

-- ------------------------------------------------------------
--  3) Verification
-- ------------------------------------------------------------
SHOW TABLES;
SELECT 'client' AS table_name, COUNT(*) AS lignes FROM client
UNION ALL SELECT 'docteur', COUNT(*) FROM docteur
UNION ALL SELECT 'service', COUNT(*) FROM service
UNION ALL SELECT 'disponibilite', COUNT(*) FROM disponibilite
UNION ALL SELECT 'rendez_vous', COUNT(*) FROM rendez_vous;