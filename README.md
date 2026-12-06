# Saisie Tracker hors ligne

Application web progressive (PWA) de saisie hors ligne pour les programmes DHIS2 Tracker du SNIS RDC (ZS Watsa) :

- Fiche d'enregistrement de naissance couplée à la vaccination de routine
- MVE : identification et suivi des contacts
- MVE : visite à domicile
- MVE : notification d'alerte et investigation de cas
- MVE : investigation d'accident de travail et maladie professionnelle (fiche simple)

La fiche de listage des contacts et le suivi journalier de plusieurs contacts se saisissent en tableau. Le suivi du jour propose une recherche (loupe) pour les longues listes et l'ajout d'une personne non listée, reliée au cas. La fiche d'identification et suivi individuel des contacts est présentée en deux parties reliées au même dossier : identification, puis grille de suivi J1 à J21. L'onglet « Aide » contient le mode d'emploi complet, consultable hors ligne, et des boutons « i » expliquent les champs et options délicats. L'écran « Quelle fiche ? » indique pour chaque fiche papier où la saisir, ou pourquoi elle n'est pas dans l'outil.

Fonctions : application des règles de programme DHIS2 (champs masqués, obligatoires, calculés, contrôles de cohérence), saisie sans réseau (données stockées sur l'appareil), export Excel par période, export JSON Tracker DHIS2, import Excel entre appareils, scan des fiches papier avec OCR local (français) renforcé pour l'écriture manuscrite (préparation de l'image, relecture par zone, réseau de caractères manuscrits réentraîné sur l'appareil avec les fiches validées, lexique régional des noms et lieux, cases cochées : voir `OCR_MANUSCRIT.md`) et reconnaissance du modèle de fiche, traitement en masse des fiches scannées, contrôle qualité des données (anomalies listées et colorées dans l'export Excel), liens parent → enfants entre formulaires, brouillons automatiques, verrouillage par code PIN obligatoire (code par défaut 0000 à changer au premier lancement).

Fichiers de configuration : `config.json` (programmes, champs, listes), `ou.json` (unités de la ZS Watsa), `dhis2-logic.json` (règles et variables de programme exportées de DHIS2). Les anomalies de paramétrage relevées dans DHIS2 sont décrites dans `ANALYSE_REGLES.md`.

Synchronisation Google Drive (facultative) : chaque agent de saisie connecte son compte Google à l'espace partagé de la zone. Ses fiches alimentent une feuille de consolidation Google Sheets (une ligne par fiche, identifiée par `_uid`), ses scans sont archivés dans le Drive, classés par type de fiche puis par mois, avec un bandeau d'identification. Les exports Excel, bruts et nettoyés, contiennent le lien vers la fiche scannée. Le bouton « Charger des données Excel nettoyées » ajoute ou fusionne les corrections en traçant chaque modification. Mise en place : `GOOGLE_DRIVE.md`.

Aucune donnée de patient n'est stockée dans ce dépôt : les saisies restent dans le navigateur de chaque appareil, et dans le Drive de l'espace partagé si la synchronisation est activée.

Installation : ouvrir l'adresse GitHub Pages une première fois avec du réseau, puis « Ajouter à l'écran d'accueil ».

Développé par CATIGED SARL.
