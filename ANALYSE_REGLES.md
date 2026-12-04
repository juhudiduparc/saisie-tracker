# Analyse des règles de programme DHIS2

Source : https://ezd.snisrdc.com, export du 2026-12-04. Programmes analysés : Naissance-Vaccination, Contacts MVE, Visite à domicile, Alerte-Cas MVE.

Volume : 331 règles, 418 variables. Répartition : Alerte-Cas MVE 168, Naissance-Vaccination 100, Contacts MVE 23, Visite à domicile 40.

Ce document liste les anomalies de paramétrage relevées dans DHIS2. L'application de saisie hors ligne contourne une partie d'entre elles (option « Corriger les règles mal paramétrées », activée par défaut). Elles restent à corriger dans DHIS2 par l'administrateur, sinon le comportement diffère entre DHIS2 et l'application.

## 1. Assignation des unités d'organisation

- Naissance-Vaccination : 0 unité(s) de la ZS Watsa assignée(s). **Aucune : les données saisies à Watsa seront refusées à l'import.**
- Contacts MVE : 18 unité(s) de la ZS Watsa assignée(s). Les 18 aires de santé, aucune formation sanitaire.
- Visite à domicile : 0 unité(s) de la ZS Watsa assignée(s). **Aucune : les données saisies à Watsa seront refusées à l'import.**
- Alerte-Cas MVE : 18 unité(s) de la ZS Watsa assignée(s). Les 18 aires de santé, aucune formation sanitaire.

## 2. Comparaisons impossibles (la règle ne se déclenche jamais)

| Programme | Règle | Variable | Valeur testée | Valeurs possibles |
|---|---|---|---|---|
| Contacts MVE | Afficher  les raisons de contact non vu | CC_V (Oui/Non) | '0' | true, false |
| Naissance-Vaccination | Allergic reaction for Measles (mcv) | anaphylaxis_newest | 'Measles' | Non, Rougeole, Rotavirus, Autre |
| Naissance-Vaccination | HIV Positive and not on ART and allergic reaction for Measles (mcv) | anaphylaxis_newest | 'Measles' | Non, Rougeole, Rotavirus, Autre |
| Naissance-Vaccination | HIV Positive and not on ART for Measles (mcv) 2 dose | anaphylaxis_newest | 'Measles' | Non, Rougeole, Rotavirus, Autre |
| Naissance-Vaccination | Hide birth certificate delivered to parents if registration not done | birth_cert_newest | 'YES' | O, N, Inc |
| Naissance-Vaccination | Hide birth notification sent to CRVS | Birth_notif_prev | 'YES' | O, N, Inc |
| Naissance-Vaccination | Hide birth registration date | Birth_notif_prev | 'YES' | O, N, Inc |
| Naissance-Vaccination | Hide birth registration date | birth_notification | 'YES' | O, N, Inc |
| Contacts MVE | Masquer les sections si contact non vu | CC_V (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PCI - Masquer  nombre des Kits ESS si pas dotation Kits ESS | PCI_DOT (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PCI - Masquer date d'isolemsent et lieu d'isolement si pas d'isolement | PCI_ISO (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PCI - Masquer date de EDS si pas de EDS | PCI_EDS (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PCI - Masquer date de swab si pas de swab | PCI_SWB (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PCI - Masquer le milieu si pas de decontamination | PCI_DECO (Oui/Non) | '0' | true, false |
| Alerte-Cas MVE | PEC - Masquer autre type de sortie si admis DCD  | PEC_SAA | 'DCD' | V, D |
| Alerte-Cas MVE | PEC - Masquer la date de vaccination Ebola si pas de vaccination | PEC_VAC_EBO | '1' | O, N, Inc |
| Contacts MVE | Rendre obligatoire les sympromes et classification  si contact est vu | CC_V (Oui/Non) | '1' | true, false |
| Alerte-Cas MVE | S2 - Masquer femme si sexe n'est pas F | ENR_SEX | 'F' | Masculin, Feminin |
| Naissance-Vaccination | SMS: Send notification when birth notified to CRVS | birth_notification | 'YES' | O, N, Inc |
| Contacts MVE | SUIV - Empêcher l'ajout des evenement si le dernier suivi | DER_JR (Oui/Non) | '0' | true, false |
| Contacts MVE | SUIV - Masquer elements de suivi | SUIVI | 'CV' | NC, CS, CM, RC, DB, Autre |
| Contacts MVE | SUIV - Masquer elements de suivi | SUIVI | 'DD' | NC, CS, CM, RC, DB, Autre |
| Contacts MVE | SUIV - Masquer elements de suivi | SUIVI | 'CD' | NC, CS, CM, RC, DB, Autre |
| Naissance-Vaccination | System: Send notification when birth notified to CRVS | birth_notification | 'YES' | O, N, Inc |
| Naissance-Vaccination | Warning for High temperature_PCV | highTemp | 'Yes' | Oui, Non, Inconnu |
| Naissance-Vaccination | Warning for Rotarix (RV) Vaccine if the temperature is high | highTemp | 'Yes' | Oui, Non, Inconnu |
| Naissance-Vaccination | Warning for Rotarix (RV) Vaccine if the temperature is high | anaphylaxis_newest | 'ROTAVIRUS' | Non, Rougeole, Rotavirus, Autre |

27 comparaisons concernées. Les variables Oui/Non valent true ou false, jamais '0' ou '1'. Pour les listes, la variable compare le code si « utiliser le code » est coché, sinon le libellé.

## 3. Variables liées à des champs absents du programme

- Visite à domicile : `ABSENCE` pointe vers `DOCdrSNGREA`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `EPISystemID` pointe vers `KSr2yTdu1AI`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Contacts MVE : `FIE` pointe vers `uKf92YsQsTc`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Alerte-Cas MVE : `MVE_HOSP_AIL` pointe vers `SPFpBoCExM1`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Alerte-Cas MVE : `S2_ISOL` pointe vers `OzfoBb0je9Q`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `abc` pointe vers `KSr2yTdu1AI`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `child_last_name` pointe vers `ENRjVGxVL6l`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `child_middle_name` pointe vers `saFac1TKvwJ`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `father_contact_number` pointe vers `KnQryoomh60`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `mother_contact_number` pointe vers `pjexi5YaAPa`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `mother_first_name` pointe vers `ftFBu8mHZ4H`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `mother_last_name` pointe vers `EpbquVl5OD6`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `non-serious-adverse-event` pointe vers `WrnBsYluDf4`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `serious-adverse-event` pointe vers `oxa7COsVggZ`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `vaccine1` pointe vers `PbvYJpzsn0f`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `vaccine2` pointe vers `xq6memI5KHI`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.
- Naissance-Vaccination : `vaccine3` pointe vers `wwLBNaLV0gO`, qui n'appartient pas au programme. Toute condition qui l'utilise le voit vide.

## 4. Autres anomalies

- Naissance-Vaccination : la règle « Risk: Multiple detected » teste la variable inexistante `History_shock`.
- Naissance-Vaccination : la règle « Risk: Multiple detected » teste la variable inexistante `HIV_HighRisk`.
- Alerte-Cas MVE : la règle « 000ENR - Masquer les autres étapes si alerte n'est pas validée » masque l'étape `oDljXpltxoo`, absente du programme.
- 17 règles n'ont aucune action exploitable (règles vides ou uniquement des envois de SMS/messages, non gérés hors ligne) : 01DATE - Erreur si DDS n'est postérieure à la date de notification.; Afficher Kin; CheckIdPEV; Erreur : Femmes enceintes vaccinées; HOS - Masquer detalis si pas isolement; Hide Birth details; LAB01 - Assignez les détails du prélèvement au Labo; Rendre obligatoire les sympromes et classification  si contact est vu; S7 - Rendre obligatoire Date d'isolement; SMS: Send notification when birth notified to CRVS; SMS: Send notification when certificate not delivered; SUIV - Masquer elements de suivi; SUIV - Rendre coordonnées géographiques; System: Send notification when birth notified to CRVS; System: Send notification when certificate not delivered; System: Send notification when certificate received; Warning 6 weeks.

## 5. Couverture des fiches papier

Programmes DHIS2 accessibles depuis le compte : 6. L'outil couvre les 5 programmes qui ont des champs paramétrés.

| Fiche | Situation dans DHIS2 | Dans l'outil |
|---|---|---|
| Naissance couplée à la vaccination | Programme Tracker, non assigné aux unités de la ZS Watsa | Oui (procuration et vaccination en étapes du dossier) |
| Identification et suivi des contacts | Programme Tracker, assigné aux 18 aires | Oui |
| Listage des contacts d'un cas | Pas de formulaire propre : chaque contact est un dossier du programme contacts, relié au cas | Oui : saisie en tableau depuis le dossier du cas |
| Suivi journalier de plusieurs contacts | Étape « Suivi journalier » de chaque contact | Oui : suivi du jour en tableau |
| Visite à domicile | Programme Tracker, non assigné aux unités de la ZS Watsa | Oui |
| Notification d'alerte et investigation de cas (prélèvement, labo, prise en charge, statut final, PCI, localisation) | Programme Tracker à 8 étapes, assigné aux 18 aires | Oui, une étape par fiche papier |
| Accident de travail et maladie professionnelle | Programme d'événements (38 champs), non assigné aux unités de la ZS Watsa | Oui, ajouté comme fiche simple |
| Synthèse des mouvements aux PoE | Programme d'événements sans aucun champ, non assigné | Non : rien à saisir tant qu'il n'est pas paramétré |
| 15 rapports hebdomadaires MVE et 1 rapport MPOX | Formulaires agrégés (data sets) | Non : totaux à saisir dans DHIS2, module Saisie de données |

Anomalie supplémentaire (accident de travail) : la règle « Masquer Décès si Guéri » a pour condition `!d2:hasValue(#{GUERI}) && #{GUERI}== '1'`, qui ne peut jamais être vraie (variable à la fois vide et égale à '1', et un champ Oui/Non ne vaut jamais '1'). Condition attendue : `#{GUERI} == true`.

## 6. Recommandations

1. Assigner les programmes Naissance-Vaccination, Visite à domicile et Accident de travail aux unités de la ZS Watsa, ou confirmer qu'ils ne doivent pas y être utilisés.
2. Corriger les comparaisons du tableau 2 : remplacer '0' et '1' par false et true, et aligner les valeurs testées sur les codes ou libellés réels.
3. Supprimer ou rattacher les variables orphelines (section 3).
4. Supprimer les règles vides ou sans effet.
5. Paramétrer le programme « Synthèse des mouvements aux PoE » (aucun champ) ou le retirer.
6. Après correction, régénérer `dhis2-logic.json` (même requête que l'export initial) pour mettre l'application à jour.

## Contacts MVE : remarques complémentaires (décembre 2026)

- **Température** (`HeM3XSBCGlD`, étape « Suivi journalier des contacts ») est typée `INTEGER_POSITIVE` dans DHIS2 : une valeur comme 37,6 °C ne peut pas être enregistrée. L'application arrondit à l'entier le plus proche. Recommandation : passer ce champ en `NUMBER`.
- **« Est-ce que c'est le dernier jour de suivi ? »** (`RLo66HizupL`) est rendu obligatoire par une règle de programme. L'application enregistre « Non » quand la case n'est pas cochée, pour respecter cette règle.
- La fiche papier « Identification et suivi individuel des contacts » correspond à un seul programme : partie 1 = inscription, partie 2 = étape répétable « Suivi journalier ». L'application les présente comme deux écrans distincts sans modifier la structure DHIS2.
