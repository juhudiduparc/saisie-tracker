# Synchronisation Google Drive : mise en place

La synchronisation fonctionne uniquement depuis l'adresse GitHub Pages (https://juhudiduparc.github.io/saisie-tracker/). Elle demande un identifiant client OAuth Google, créé une seule fois par le coordinateur.

## 1. Créer l'identifiant client (coordinateur, une fois)

1. Ouvrir https://console.cloud.google.com avec le compte Google qui possédera l'espace partagé, puis créer un projet (par exemple « Saisie Tracker Watsa »).
2. Menu « API et services » > « Bibliothèque » : activer **Google Drive API** et **Google Sheets API**.
3. « Google Auth Platform » (écran de consentement OAuth) : type d'utilisateur **Externe**, nom de l'application, adresse d'assistance.
4. Rubrique « Audience » : laisser l'application en mode **Test** et ajouter comme utilisateurs test l'adresse Gmail de chaque agent de saisie (100 au maximum).
5. Rubrique « Accès aux données » : ajouter les champs d'application `https://www.googleapis.com/auth/drive` et `https://www.googleapis.com/auth/spreadsheets`.
6. Rubrique « Clients » : créer un client de type **Application Web**. Dans « Origines JavaScript autorisées », saisir `https://juhudiduparc.github.io` (sans chemin). Aucun URI de redirection n'est nécessaire.
7. Copier l'identifiant client (il se termine par `.apps.googleusercontent.com`) et le coller dans `google-config.json` de ce dépôt (champ `clientId`). À défaut, chaque appareil peut le saisir dans Paramètres > Synchronisation Google Drive > Réglage technique.

En mode Test, Google affiche un avertissement « application non validée » à la connexion et peut redemander l'autorisation périodiquement. Pour un déploiement large, il faudra faire valider l'application par Google (le champ `drive` est classé « restreint »).

## 2. Créer l'espace partagé (coordinateur)

Paramètres > Synchronisation Google Drive > « Connecter mon compte Google », puis « Créer l'espace partagé ». L'application crée dans le Drive du coordinateur :

```
Saisie Tracker - ZS Watsa/
├── Consolidation - Saisie Tracker - ZS Watsa   (Google Sheets)
├── Scans/<type de fiche>/<AAAA-MM>/            (fiches scannées, avec bandeau d'identification)
├── Exports - bruts/                            (copie de chaque export Excel)
├── Exports - nettoyés/                         (fichiers nettoyés rechargés, avec la feuille « Traces d'import »)
└── Sauvegardes/                                (sauvegardes JSON)
```

Puis « Inviter des agents de saisie » : chaque adresse reçoit un accès en écriture au dossier et un e-mail contenant le lien d'invitation.

## 3. Relier chaque appareil (agent de saisie)

Ouvrir le lien d'invitation sur le téléphone, accepter « Relier », puis « Connecter mon compte Google » avec l'adresse invitée. Un raccourci vers le dossier est ajouté dans « Mon Drive ». La synchronisation se fait ensuite automatiquement après chaque enregistrement et toutes les 15 minutes quand le réseau est disponible ; le bouton « Drive » en haut de l'écran indique l'état et relance la synchronisation.

## Feuille de consolidation

- Un onglet par formulaire (inscriptions et étapes), une ligne par fiche, mise à jour par `_uid` : une fiche corrigée remplace sa ligne, elle n'est pas dupliquée.
- Colonnes « Fiche scannée » (lien Drive), « Qualité des données », « Synchronisé par » et « Synchronisé le ».
- Onglet « Journal » : synchronisations, imports de fichiers nettoyés, récupérations, invitations.
- Une fiche supprimée sur un appareil n'est jamais effacée de la feuille : son statut passe à « Supprimé ».

« Récupérer les données consolidées » rapatrie sur l'appareil les fiches des autres agents. En cas de conflit (fiche modifiée des deux côtés), l'agent choisit la version à garder.

## Données Excel nettoyées

« Charger des données Excel nettoyées » (accueil et écran Exporter / importer) accepte un export de l'application ou de la feuille de consolidation corrigé dans Excel. L'aperçu distingue nouvelles fiches, corrections, conflits et lignes inchangées ; le mode « Consolider » ajoute et fusionne, le mode « Ajouter seulement » n'ajoute que les nouvelles fiches. Chaque ajout ou correction est tracé dans l'historique du dossier, dans le journal, et dans une feuille « Traces d'import » ajoutée au fichier nettoyé, archivé dans « Exports - nettoyés ».
