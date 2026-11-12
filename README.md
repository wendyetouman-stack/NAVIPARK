# NAVIPARK -Smart Parking 

Plateforme intelligente de gestion de parking à Douala : plan en temps réel,
réservation, paiement et tableau de bord administrateur.

## Technologies
Python (Flask), MySQL, HTML/CSS/JavaScript, Arduino (capteurs)

## Installation
1. Installer XAMPP et démarrer MySQL
2. Créer la base `parking_intelligent` dans phpMyAdmin, puis importer `database/parking_intelligent.sql`
3. `python -m venv venv` puis `venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `python app.py`, puis ouvrir http://127.0.0.1:5000

## Fonctionnalités
- Plan du parking tracé, avec l'état des places en direct
- Réservation avec saisie du numéro de place et paiement
- Espace client (« Ma réservation ») et tableau de bord admin