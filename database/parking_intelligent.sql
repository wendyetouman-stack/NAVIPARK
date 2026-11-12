-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Hôte : 127.0.0.1
-- Généré le : jeu. 12 nov. 2026 à 14:33
-- Version du serveur : 10.4.32-MariaDB
-- Version de PHP : 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de données : `parking_intelligent`
--

-- --------------------------------------------------------

--
-- Structure de la table `capteur`
--

CREATE TABLE `capteur` (
  `id_capteur` int(11) NOT NULL,
  `id_place` int(11) NOT NULL,
  `reference` varchar(50) NOT NULL,
  `date_installation` date NOT NULL,
  `etat_marche` enum('actif','inactif','en_panne') NOT NULL DEFAULT 'actif'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `client`
--

CREATE TABLE `client` (
  `id_client` int(11) NOT NULL,
  `nom` varchar(50) NOT NULL,
  `prenom` varchar(50) NOT NULL,
  `telephone` varchar(20) DEFAULT NULL,
  `email` varchar(100) NOT NULL,
  `mot_de_passe` varchar(255) NOT NULL,
  `date_inscription` datetime NOT NULL DEFAULT current_timestamp(),
  `role` enum('client','admin') NOT NULL DEFAULT 'client'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `client`
--

INSERT INTO `client` (`id_client`, `nom`, `prenom`, `telephone`, `email`, `mot_de_passe`, `date_inscription`, `role`) VALUES
(1, 'Mballa', 'Jean', '670006640', 'jean.mballa@mail.com', 'hash_test_1', '2026-10-18 01:24:46', 'client'),
(2, 'Nkeng', 'Sandra', '678004534', 'sandra.nkeng@mail.com', 'hash_test_2', '2026-10-18 01:24:46', 'client'),
(3, 'Fotso', 'Patrick', '655341211', 'patrick.fotso@gmail.com', 'hash_test_3', '2026-10-18 01:24:46', 'client'),
(48, 'MBAPAN', 'Wendy', '695807019', 'wendyetouman@gmail.com', 'scrypt:32768:8:1$78mQzuv6jar4Tr4s$7e0fe3a8070524cf8ec95f6a1dae3c7514de80e16498dba20c30f17c6adba871eef7b02ca4198764214d5d2c0d2f415f809a9f5c2ecf6968b158fe406b9b1df9', '2026-11-03 19:52:52', 'admin'),
(49, 'wendy', 'flore', '657884535', 'wendyingrid@gmail.com', 'scrypt:32768:8:1$AaPksnjTKRrXn2OE$0057c2cf6312d58fa491dd6674a28160e6664ad6229ede9788b4edbe29aecbbde9ff8bed9438135289d592f120ef56b7b775520d4a3e622c58ea76679e660fe8', '2026-11-11 13:21:24', 'client');

-- --------------------------------------------------------

--
-- Structure de la table `paiement`
--

CREATE TABLE `paiement` (
  `id_paiement` int(11) NOT NULL,
  `id_session` int(11) DEFAULT NULL,
  `id_reservation` int(11) DEFAULT NULL,
  `montant` decimal(10,2) NOT NULL,
  `mode_paiement` enum('especes','mobile_money','carte') NOT NULL,
  `date_paiement` datetime NOT NULL DEFAULT current_timestamp(),
  `statut` enum('en_attente','paye','echoue') NOT NULL DEFAULT 'en_attente'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `paiement`
--

INSERT INTO `paiement` (`id_paiement`, `id_session`, `id_reservation`, `montant`, `mode_paiement`, `date_paiement`, `statut`) VALUES
(1, NULL, 2, 500.00, 'mobile_money', '2026-11-04 06:59:40', 'paye'),
(2, NULL, 4, 500.00, 'mobile_money', '2026-11-04 07:54:21', 'paye'),
(3, NULL, 5, 500.00, 'mobile_money', '2026-11-04 08:08:33', 'paye'),
(4, NULL, 6, 500.00, 'mobile_money', '2026-11-04 08:28:02', 'paye');

-- --------------------------------------------------------

--
-- Structure de la table `parking`
--

CREATE TABLE `parking` (
  `id_parking` int(11) NOT NULL,
  `nom` varchar(100) NOT NULL,
  `adresse` varchar(150) NOT NULL,
  `ville` varchar(50) NOT NULL,
  `capacite_totale` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `parking`
--

INSERT INTO `parking` (`id_parking`, `nom`, `adresse`, `ville`, `capacite_totale`) VALUES
(1, 'Parking Akwa Centre', '', 'Douala', 10);

-- --------------------------------------------------------

--
-- Structure de la table `place`
--

CREATE TABLE `place` (
  `id_place` int(11) NOT NULL,
  `id_parking` int(11) NOT NULL,
  `numero` varchar(10) NOT NULL,
  `niveau` int(11) NOT NULL DEFAULT 0,
  `statut` enum('libre','occupee','reservee') NOT NULL DEFAULT 'libre'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `place`
--

INSERT INTO `place` (`id_place`, `id_parking`, `numero`, `niveau`, `statut`) VALUES
(1, 1, 'A01', 0, 'reservee'),
(2, 1, 'A02', 0, 'libre'),
(3, 1, 'A03', 0, 'occupee'),
(4, 1, 'A04', 0, 'libre'),
(5, 1, 'A05', 0, 'libre'),
(6, 1, 'A06', 0, 'libre'),
(7, 1, 'A07', 0, 'occupee'),
(8, 1, 'A08', 0, 'libre'),
(9, 1, 'A09', 0, 'occupee'),
(10, 1, 'A10', 0, 'reservee');

-- --------------------------------------------------------

--
-- Structure de la table `releve_capteur`
--

CREATE TABLE `releve_capteur` (
  `id_releve` int(11) NOT NULL,
  `id_capteur` int(11) NOT NULL,
  `date_heure` datetime NOT NULL DEFAULT current_timestamp(),
  `etat` enum('libre','occupee') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `reservation`
--

CREATE TABLE `reservation` (
  `id_reservation` int(11) NOT NULL,
  `id_client` int(11) NOT NULL,
  `id_vehicule` int(11) NOT NULL,
  `id_place` int(11) NOT NULL,
  `date_debut` datetime NOT NULL,
  `date_fin` datetime NOT NULL,
  `statut` enum('en_attente','confirmee','annulee') NOT NULL DEFAULT 'en_attente',
  `date_creation` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `reservation`
--

INSERT INTO `reservation` (`id_reservation`, `id_client`, `id_vehicule`, `id_place`, `date_debut`, `date_fin`, `statut`, `date_creation`) VALUES
(1, 48, 1, 1, '2026-11-03 21:41:00', '2026-11-03 22:41:00', 'annulee', '2026-11-03 21:43:28'),
(2, 48, 1, 1, '2026-11-04 06:59:00', '2026-11-04 07:59:00', 'annulee', '2026-11-04 06:59:35'),
(3, 48, 1, 3, '2026-11-04 07:01:00', '2026-11-04 08:01:00', 'annulee', '2026-11-04 07:01:44'),
(4, 48, 1, 3, '2026-11-04 07:54:00', '2026-11-04 08:54:00', 'annulee', '2026-11-04 07:54:14'),
(5, 48, 1, 5, '2026-11-04 08:08:00', '2026-11-04 09:08:00', 'annulee', '2026-11-04 08:08:30'),
(6, 48, 1, 1, '2026-11-04 08:27:00', '2026-11-04 09:27:00', 'confirmee', '2026-11-04 08:27:59'),
(7, 48, 1, 2, '2026-11-04 09:18:00', '2026-11-04 10:18:00', 'annulee', '2026-11-04 09:18:07'),
(8, 48, 1, 4, '2026-11-05 10:28:00', '2026-11-05 11:28:00', 'annulee', '2026-11-05 10:29:13'),
(9, 49, 2, 2, '2026-11-11 13:21:00', '2026-11-11 14:21:00', 'annulee', '2026-11-11 13:22:59');

-- --------------------------------------------------------

--
-- Structure de la table `session_parking`
--

CREATE TABLE `session_parking` (
  `id_session` int(11) NOT NULL,
  `id_vehicule` int(11) NOT NULL,
  `id_place` int(11) NOT NULL,
  `id_reservation` int(11) DEFAULT NULL,
  `id_tarif` int(11) NOT NULL,
  `heure_entree` datetime NOT NULL DEFAULT current_timestamp(),
  `heure_sortie` datetime DEFAULT NULL,
  `montant_total` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Structure de la table `tarif`
--

CREATE TABLE `tarif` (
  `id_tarif` int(11) NOT NULL,
  `id_parking` int(11) NOT NULL,
  `libelle` varchar(50) NOT NULL,
  `prix_heure` decimal(10,2) NOT NULL,
  `prix_jour` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `tarif`
--

INSERT INTO `tarif` (`id_tarif`, `id_parking`, `libelle`, `prix_heure`, `prix_jour`) VALUES
(1, 1, 'Standard', 500.00, 3000.00);

-- --------------------------------------------------------

--
-- Structure de la table `vehicule`
--

CREATE TABLE `vehicule` (
  `id_vehicule` int(11) NOT NULL,
  `id_client` int(11) NOT NULL,
  `plaque` varchar(15) NOT NULL,
  `marque` varchar(50) DEFAULT NULL,
  `modele` varchar(50) DEFAULT NULL,
  `couleur` varchar(30) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Déchargement des données de la table `vehicule`
--

INSERT INTO `vehicule` (`id_vehicule`, `id_client`, `plaque`, `marque`, `modele`, `couleur`) VALUES
(1, 48, 'LT-123 AB', 'Toyota', 'v12', 'noir'),
(2, 49, 'LT -2AB', 'TOYOTA', 'V12', 'bleu');

--
-- Index pour les tables déchargées
--

--
-- Index pour la table `capteur`
--
ALTER TABLE `capteur`
  ADD PRIMARY KEY (`id_capteur`),
  ADD UNIQUE KEY `reference` (`reference`),
  ADD KEY `id_place` (`id_place`);

--
-- Index pour la table `client`
--
ALTER TABLE `client`
  ADD PRIMARY KEY (`id_client`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Index pour la table `paiement`
--
ALTER TABLE `paiement`
  ADD PRIMARY KEY (`id_paiement`),
  ADD KEY `id_session` (`id_session`);

--
-- Index pour la table `parking`
--
ALTER TABLE `parking`
  ADD PRIMARY KEY (`id_parking`);

--
-- Index pour la table `place`
--
ALTER TABLE `place`
  ADD PRIMARY KEY (`id_place`),
  ADD UNIQUE KEY `id_parking` (`id_parking`,`numero`);

--
-- Index pour la table `releve_capteur`
--
ALTER TABLE `releve_capteur`
  ADD PRIMARY KEY (`id_releve`),
  ADD KEY `id_capteur` (`id_capteur`);

--
-- Index pour la table `reservation`
--
ALTER TABLE `reservation`
  ADD PRIMARY KEY (`id_reservation`),
  ADD KEY `id_client` (`id_client`),
  ADD KEY `id_vehicule` (`id_vehicule`),
  ADD KEY `id_place` (`id_place`);

--
-- Index pour la table `session_parking`
--
ALTER TABLE `session_parking`
  ADD PRIMARY KEY (`id_session`),
  ADD KEY `id_vehicule` (`id_vehicule`),
  ADD KEY `id_place` (`id_place`),
  ADD KEY `id_reservation` (`id_reservation`),
  ADD KEY `id_tarif` (`id_tarif`);

--
-- Index pour la table `tarif`
--
ALTER TABLE `tarif`
  ADD PRIMARY KEY (`id_tarif`),
  ADD KEY `id_parking` (`id_parking`);

--
-- Index pour la table `vehicule`
--
ALTER TABLE `vehicule`
  ADD PRIMARY KEY (`id_vehicule`),
  ADD UNIQUE KEY `plaque` (`plaque`),
  ADD KEY `id_client` (`id_client`);

--
-- AUTO_INCREMENT pour les tables déchargées
--

--
-- AUTO_INCREMENT pour la table `capteur`
--
ALTER TABLE `capteur`
  MODIFY `id_capteur` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `client`
--
ALTER TABLE `client`
  MODIFY `id_client` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=50;

--
-- AUTO_INCREMENT pour la table `paiement`
--
ALTER TABLE `paiement`
  MODIFY `id_paiement` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT pour la table `parking`
--
ALTER TABLE `parking`
  MODIFY `id_parking` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT pour la table `place`
--
ALTER TABLE `place`
  MODIFY `id_place` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT pour la table `releve_capteur`
--
ALTER TABLE `releve_capteur`
  MODIFY `id_releve` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `reservation`
--
ALTER TABLE `reservation`
  MODIFY `id_reservation` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT pour la table `session_parking`
--
ALTER TABLE `session_parking`
  MODIFY `id_session` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT pour la table `tarif`
--
ALTER TABLE `tarif`
  MODIFY `id_tarif` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT pour la table `vehicule`
--
ALTER TABLE `vehicule`
  MODIFY `id_vehicule` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Contraintes pour les tables déchargées
--

--
-- Contraintes pour la table `capteur`
--
ALTER TABLE `capteur`
  ADD CONSTRAINT `capteur_ibfk_1` FOREIGN KEY (`id_place`) REFERENCES `place` (`id_place`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `paiement`
--
ALTER TABLE `paiement`
  ADD CONSTRAINT `paiement_ibfk_1` FOREIGN KEY (`id_session`) REFERENCES `session_parking` (`id_session`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `place`
--
ALTER TABLE `place`
  ADD CONSTRAINT `place_ibfk_1` FOREIGN KEY (`id_parking`) REFERENCES `parking` (`id_parking`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `releve_capteur`
--
ALTER TABLE `releve_capteur`
  ADD CONSTRAINT `releve_capteur_ibfk_1` FOREIGN KEY (`id_capteur`) REFERENCES `capteur` (`id_capteur`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `reservation`
--
ALTER TABLE `reservation`
  ADD CONSTRAINT `reservation_ibfk_1` FOREIGN KEY (`id_client`) REFERENCES `client` (`id_client`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `reservation_ibfk_2` FOREIGN KEY (`id_vehicule`) REFERENCES `vehicule` (`id_vehicule`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `reservation_ibfk_3` FOREIGN KEY (`id_place`) REFERENCES `place` (`id_place`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `session_parking`
--
ALTER TABLE `session_parking`
  ADD CONSTRAINT `session_parking_ibfk_1` FOREIGN KEY (`id_vehicule`) REFERENCES `vehicule` (`id_vehicule`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `session_parking_ibfk_2` FOREIGN KEY (`id_place`) REFERENCES `place` (`id_place`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `session_parking_ibfk_3` FOREIGN KEY (`id_reservation`) REFERENCES `reservation` (`id_reservation`) ON DELETE SET NULL ON UPDATE CASCADE,
  ADD CONSTRAINT `session_parking_ibfk_4` FOREIGN KEY (`id_tarif`) REFERENCES `tarif` (`id_tarif`) ON UPDATE CASCADE;

--
-- Contraintes pour la table `tarif`
--
ALTER TABLE `tarif`
  ADD CONSTRAINT `tarif_ibfk_1` FOREIGN KEY (`id_parking`) REFERENCES `parking` (`id_parking`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Contraintes pour la table `vehicule`
--
ALTER TABLE `vehicule`
  ADD CONSTRAINT `vehicule_ibfk_1` FOREIGN KEY (`id_client`) REFERENCES `client` (`id_client`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
