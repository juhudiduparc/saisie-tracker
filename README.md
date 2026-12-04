# Saisie Tracker hors ligne

Application web progressive (PWA) de saisie hors ligne pour les programmes DHIS2 Tracker du SNIS RDC (ZS Watsa) :

- Fiche d'enregistrement de naissance couplée à la vaccination de routine
- MVE : identification et suivi des contacts
- MVE : visite à domicile
- MVE : notification d'alerte et investigation de cas
- MVE : investigation d'accident de travail et maladie professionnelle (fiche simple)

La fiche de listage des contacts et le suivi journalier de plusieurs contacts se saisissent en tableau. L'écran « Quelle fiche ? » indique pour chaque fiche papier où la saisir, ou pourquoi elle n'est pas dans l'outil.

Fonctions : application des règles de programme DHIS2 (champs masqués, obligatoires, calculés, contrôles de cohérence), saisie sans réseau (données stockées sur l'appareil), export Excel par période, export JSON Tracker DHIS2, import Excel entre appareils, scan des fiches papier avec OCR local (français) et reconnaissance du modèle de fiche, traitement en masse des fiches scannées, contrôle qualité des données (anomalies listées et colorées dans l'export Excel), liens parent → enfants entre formulaires, brouillons automatiques, verrouillage par code PIN.

Fichiers de configuration : `config.json` (programmes, champs, listes), `ou.json` (unités de la ZS Watsa), `dhis2-logic.json` (règles et variables de programme exportées de DHIS2). Les anomalies de paramétrage relevées dans DHIS2 sont décrites dans `ANALYSE_REGLES.md`.

Aucune donnée de patient n'est stockée dans ce dépôt : les saisies restent dans le navigateur de chaque appareil jusqu'à l'export.

Installation : ouvrir l'adresse GitHub Pages une première fois avec du réseau, puis « Ajouter à l'écran d'accueil ».

Développé par CATIGED SARL.
