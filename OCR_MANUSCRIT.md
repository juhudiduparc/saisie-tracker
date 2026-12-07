# Lecture des fiches manuscrites (OCR)

## Version 11 : réseau élargi et apprentissage continu

- **Réseau de caractères** (`lib/chars-model.json`, 572 Ko) : chiffres, « / », « - », majuscules et minuscules (64 classes), deux fois plus de filtres que le lecteur de chiffres de la version 10. Entraîné sur MNIST et 37 polices manuscrites ; 98,8 % sur les chiffres MNIST, environ 80 % sur les lettres d'écritures jamais vues. Script : `tools/ocr/entrainer_caracteres.py`.
- **Apprentissage continu sur l'appareil** : quand une fiche scannée est vérifiée puis enregistrée (formulaire, ou ligne « OK » d'un fichier Excel nettoyé), les caractères découpés et la valeur validée deviennent des exemples (4 000 au plus par appareil). Un mot n'est gardé que si le découpage est cohérent (au moins la moitié des caractères déjà reconnus). La dernière couche du réseau est réentraînée sur ces exemples, chiffres et lettres séparément, avec un rappel vers les poids d'origine. Le nouveau réglage n'est retenu que s'il lit au moins aussi bien que le réseau de base sur des exemples mis de côté.
- **Confusions apprises** : les corrections des agents (« Vavira » corrigé en « Kavira ») alimentent une table de confusions qui rend la comparaison avec les noms connus plus juste.
- **Lexique régional** : noms de personnes et de lieux tirés de tous les dossiers (y compris ceux des collègues récupérés par la consolidation), des aires de santé, et d'une liste importable (Paramètres › Lecture des fiches). Un nom lu est rapproché du nom connu le plus proche, mot par mot ou en entier, seulement s'il se détache nettement ; la lecture brute reste proposée.
- **Partage** : avec l'espace Google Drive, chaque appareil dépose ses exemples, ses confusions et sa liste importée dans le dossier « Apprentissage OCR » et récupère ceux des autres agents.

Mesures sur 30 fiches neuves (banc `tools/ocr/banc_apprentissage.py`) :

| Situation | Tous champs | Chiffres et dates | Noms et lieux |
|---|---|---|---|
| Sans historique | 88 % | 91/97 | 28/40 |
| Noms déjà présents dans les dossiers | 93 % | 91/97 | 38/40 |
| Après apprentissage sur 20 fiches validées | 89 % | 94/97 | 28/40 |
| Historique et apprentissage | 95 % | 95/97 | 38/40 |

Mêmes réserves que plus bas : ce sont des écritures simulées par des polices ; les fiches de la ZS donneront les vrais chiffres, et l'apprentissage continu est justement fait pour s'y adapter.

## Ce qui a changé (version 10)

L'ancienne lecture passait la photo brute à Tesseract, lisait toute la page d'un coup et cherchait la valeur sur la même ligne de texte que l'étiquette. Elle lisait bien l'imprimé, très mal l'écriture à la main.

La nouvelle lecture se fait en cinq étapes, toutes sur le téléphone, sans réseau :

1. **Préparation de l'image** : mise à l'échelle, égalisation de l'éclairage (ombres et dégradés effacés), redressement automatique, binarisation adaptative (Sauvola), effacement des lignes pointillées et des bords de la photo.
2. **Repérage des étiquettes imprimées** : lecture de la page en mode « texte épars », position de chaque mot, rapprochement avec les libellés des champs DHIS2.
3. **Relecture de chaque zone écrite** à droite de son étiquette (ou en dessous), recadrée sur l'encre, fond blanchi, avec les seuls caractères attendus (chiffres pour une date, un âge, un téléphone ; lettres pour un nom ou un lieu). Trois variantes d'image sont lues et votent.
4. **Lecteur de chiffres manuscrits** : petit réseau de neurones (142 Ko, `lib/digits-model.json`) entraîné sur MNIST (70 000 chiffres écrits à la main) et sur 37 polices manuscrites. Il lit 0 à 9, « / » et « - ». Script : `tools/ocr/entrainer_chiffres.py`.
5. **Cases cochées et mots entourés** : repérage des petits carrés imprimés et mesure de l'encre à l'intérieur, pour les listes et les questions Oui/Non.

S'y ajoutent des corrections : confusions lettres/chiffres (O→0, l→1, S→5…), dates dont les barres ont été lues comme des « 1 », numéros congolais à 10 chiffres, rapprochement avec les options DHIS2, les aires de santé et les valeurs déjà saisies.

## Mesures

Banc d'essai : fiches synthétiques remplies avec 6 polices manuscrites (absentes de l'entraînement), photographiées virtuellement (inclinaison, perspective, ombre, flou, compression JPEG). Générateur : `tools/ocr/fiches_test.py`.

| Lot | Ancienne lecture | Nouvelle lecture |
|---|---|---|
| Lot de réglage (20 fiches, 123 champs) | 7 % | 85 % |
| Lot neuf, jamais vu pendant le réglage (30 fiches, 177 champs) | 34 % | 86 % |

Sur le lot neuf : dates, âges, effectifs et températures de 80 à 100 % ; cases cochées (sexe, relation, Oui/Non) de 71 à 100 % ; noms de personnes de 60 à 80 %.

## Limites

- Ces chiffres viennent de polices manuscrites, pas de vraies fiches de terrain. Ils indiquent l'ordre de grandeur du gain, pas la performance réelle, qui dépendra des stylos, du papier, des écritures et de la qualité des photos. **Un étalonnage sur 30 à 50 vraies fiches scannées est nécessaire.**
- Les noms en écriture liée restent la principale source d'erreur : Tesseract n'a pas de modèle pour l'écriture manuscrite. Les noms doivent toujours être relus.
- Le lecteur de chiffres a appris surtout des chiffres « à l'américaine » (MNIST). Le 1 avec un trait d'attaque et le 7 barré, fréquents en RDC, sont couverts en partie par les polices ; des exemples réels amélioreraient ce point.
- Toute valeur lue reste « à vérifier » dans le contrôle qualité tant que l'agent ne l'a pas validée.

## Pistes suivantes

- Réentraîner le lecteur de chiffres avec des chiffres découpés sur de vraies fiches de la ZS (quelques centaines suffisent).
- Lecteur de mots manuscrits complet hors ligne (type TrOCR, 60 à 150 Mo à télécharger une fois) : meilleur sur les noms, mais lourd et lent sur les téléphones d'entrée de gamme.
- Lecture en ligne par un service spécialisé (Google Cloud Vision, Azure) quand le réseau est disponible : très bonne sur l'écriture liée, mais les données des patients sortiraient de l'appareil ; à décider avec la DPS.

## Étalonnage sur les vraies fiches de la ZS Watsa (version 12, décembre 2026)

Données : 10 PDF scannés avec AnyScanner (373 pages) : 18 pages de fiches de listage des contacts (245 contacts) et 344 fiches de suivi individuel COUSP (aire de santé Doko, 20 novembre au 4 décembre 2026). Les images restent hors du dépôt : elles contiennent des noms de contacts.

Méthode :
- pages remises à l'endroit et redressées ; zones manuscrites repérées à partir des étiquettes imprimées (Équipe, Quartier/Village, Numéro de téléphone, Nom de l'agent, Aire de santé, Date de dernier contact) ;
- tableaux de listage transcrits à la main (noms, prénoms, âges, lieux) ; 224 zones des fiches de suivi transcrites à la main, dont 50 d’un dossier entier (suivi d’un cas au jour 8) mis de côté pour l'évaluation : ses agents et ses écritures n'ont jamais servi à l'entraînement ;
- chaque texte transcrit est aligné sur l'image (alignement forcé) pour obtenir des caractères réels découpés exactement comme sur le téléphone : 1 776 caractères de zones transcrites et 1 912 de « DOKO ».

Constats :
- **le découpage en caractères était le premier point faible**, avant le réseau. Sur l'écriture réelle au stylo, les traits sont interrompus et les capitales sont plus larges que hautes : un D était coupé en deux, un O en deux morceaux. Seuls 9 % des « DOKO » étaient découpés en 4 lettres ; 48 % après réglage ;
- l'encre bleue pâle devenait presque blanche une fois convertie en gris, et les pointillés sous l'écriture n'étaient pas effacés ;
- le « 1 » à long drapeau (forme ʌ), courant à Watsa, est lu comme un 7 ou un 0. Les mois « 11 » deviennent souvent « 10 ».

Changements (version 12) :
- gris renforcé pour l'encre bleue ; pointillés pâles effacés (le texte et l'écriture, plus épais, sont épargnés) ;
- découpage : binarisation locale plus sensible, traits recousus, débris écartés, blocs coupés seulement au-delà de deux hauteurs de lettre ;
- réseau de caractères réentraîné avec les caractères réels (MNIST et polices conservés pour ne rien perdre ailleurs) ;
- **dates lues sous contrainte de format** : chaque date plausible (90 jours avant aujourd'hui à 3 jours après, écrite 5/12/2026, 05/12/26…) est alignée sur l'écriture et la meilleure est proposée ;
- **numéros et noms déjà connus** : l'écriture est alignée sur chaque numéro de téléphone déjà enregistré et sur chaque nom ou lieu du lexique. La proposition n'est faite que si elle se détache nettement ; sinon l'application s'abstient ;
- lexique public des lieux de la ZS Watsa (`lib/lexique-watsa.json`) : Kokolo, Kokiza, Mission, Kisanga, Agbarabhu, Karagba, Chauffeur, Nganzi, etc. Aucun nom de personne n'est publié.

Résultats sur le dossier mis de côté (lecture faite par l'application, dans le navigateur) :

| Champ | Avant (v11) | Après (v12) |
|---|---|---|
| Caractères justes, lecture libre d'un champ | 8 % | 57 % |
| Dates (jour et mois justes) | presque aucune | 14 sur 22 |
| Numéros de téléphone déjà enregistrés une fois | 0 sur 13 | 12 sur 13, aucun faux |
| Lieux (quartier/village) | non mesuré | 7 sur 13 reconnus, aucune fausse proposition |
| Caractères isolés bien découpés : chiffres / lettres | 50 % / 32 % | 66 % / 40 % |

Ce que cela veut dire sur le terrain :
- la lecture libre d'un champ manuscrit reste insuffisante : un champ entier n'est presque jamais juste sans aide. **La vérification par l'agent reste obligatoire** ;
- le gain réel vient des contraintes : format des dates, numéros déjà vus, noms et lieux déjà saisis. L'application devient utile dès que l'historique se remplit, d'où l'intérêt d'importer les listes de villages et de contacts et de partager l'apprentissage entre agents ;
- les lettres manuscrites restent la principale faiblesse. Plus de fiches réelles transcrites (quelques milliers de mots) ou un lecteur de mots manuscrits complet seraient nécessaires pour aller plus loin.

Scripts (sans données) : `tools/ocr/fiches_reelles/`.

## Deuxième lot de fiches réelles (version 13, décembre 2026)

Données : 37 fiches de suivi individuel, 18 fiches de notification et d'investigation de cas (CamScanner) et 2 photos prises au téléphone. 56 zones transcrites à la main (655 caractères), 7 gardées pour le test.

Ce qui a été essayé, et retenu ou non :

| Essai | Mesure | Décision |
|---|---|---|
| Ignorer jusqu'à 3 traits avant ou après la valeur (« le » devant une date, « : », « (j/m/a) » imprimé) | dates de ces fiches : 1 → 3 sur 13 (Python) ; aucune perte sur l'ancien test (16/22) | retenu |
| Dates écrites avec des points (28.11.2026) : variantes sans séparateur | aucun gain | écarté |
| Redressement de perspective des photos (coins de la feuille) | étiquettes lues : 70 → 52 et 59 → 62 mots (feuilles bombées) | écarté |
| Réseau réentraîné avec les 655 caractères en plus | 60 % → 59 % (ancien test), 41 % → 41 % (nouveau) | écarté, réseau de la version 12 conservé |
| Lieux confirmés : Ndala, Mangodro, Mazo, Bon Berger | | ajoutés au lexique |

Résultats dans l'application sur les fiches de notification et d'investigation : numéros déjà connus retrouvés 8 sur 21, aucun faux ; dates 0 sur 13. Sur les fiches de suivi, les résultats de la version 12 sont inchangés (dates 14/22, numéros 12/13, lieux 7/13, aucune fausse proposition).

Ce qui limite le plus la lecture sur ces fiches, et qui relève de la saisie plutôt que du logiciel :
- **mode noir et blanc de CamScanner** : la couleur de l'encre disparaît et les traits pâles sont effacés ou épaissis. Scanner en couleur (mode « Original » ou « Photo ») ;
- **feuilles bombées ou photographiées de biais** : poser la feuille à plat, téléphone parallèle à la feuille ;
- **écriture sur les mots imprimés et sur les pointillés serrés** des fiches de notification et d'investigation ; dates précédées de « le » ou écrites avec des points ; chiffres surchargés.

## Repérage des zones des fiches papier MVE (version 14, décembre 2026)

Les deux formulaires imprimés de la ZS Watsa ont désormais chacun leur propre gabarit géométrique :

- « Fiche de notification des cas de MVE » (1 page) ;
- « Fiche d'investigation de cas de MVE », pages 1, 2 et 3, traitées comme trois gabarits distincts.

Le fichier `lib/modeles-cousp.json` contient, pour chaque page, des mots imprimés servant d'ancres, puis la position de chaque champ DHIS2 : zone d'écriture, cases à cocher ou mots à entourer. Il ne contient que la géométrie et le texte imprimé du formulaire, aucune donnée de patient.

Fonctionnement à la lecture d'un scan ou d'une photo :

1. la page est reconnue par ses titres de section (les pieds de page communs aux trois pages ne suffisent pas) ;
2. les ancres trouvées dans le texte lu servent à calculer une homographie (moindres carrés avec RANSAC), qui corrige rotation, perspective et échelle d'une photo prise à la main ;
3. chaque case est recherchée près de sa position attendue, puis on mesure son remplissage ; l'encre bleue est isolée par un masque couleur relatif au papier, ce qui permet d'attribuer une coche ou un cercle à la bonne option ;
4. les zones manuscrites (dates, heures, nombres, texte) sont lues par le réseau existant ;
5. les valeurs sont réparties par étape DHIS2 (Notification, Investigation, Prélèvements), et les pages 2 et 3 d'une investigation sont rattachées au dossier créé par la page 1 du même lot.

Mesures sur 6 pages annotées (1 scan de notification, 2 photos de notification, 3 pages d'investigation) :

| Élément | Résultat |
|---|---|
| Reconnaissance du bon gabarit | 6/6 |
| Recalage (ancres retenues) | 31 à 190 par page |
| Cases cochées et mots entourés | 67/88 (76 %) |
| Partie date des champs date/heure | 3/7 |
| Dates, heures et nombres manuscrits | 1/24 |
| Texte libre manuscrit | 2/17 |

Limites constatées : les mots entourés (« État de santé », symptômes) et certaines questions de la page 2 restent mal attribués ; les valeurs manuscrites sont encore peu fiables, car la zone découpée englobe souvent une partie du libellé imprimé ou de la ligne voisine. Les pages d'investigation mesurées sont aussi celles qui ont servi de référence : le score réel sur de nouvelles copies sera probablement plus bas. Toute valeur proposée doit être vérifiée par l'agent avant enregistrement.

## Étalonnage sur les fiches vierges (version 17, décembre 2026)

Les fiches vierges du COUSP (notification, investigation pages 1 à 3) servent désormais de « fond » pour chaque gabarit :

- **vocabulaire imprimé** (`printed`) : les mots imprimés relevés sur la fiche vierge sont retirés des valeurs lues dans une zone de texte. Un libellé capté par une zone mal découpée (« Téléphone : », « Investigateur ») n'est plus proposé comme valeur ;
- **encre de fond** (`ink0`) : quantité d'encre de chaque zone sur la fiche vierge (pointillés, libellés). Une zone n'est lue que si elle contient nettement plus d'encre que sur la fiche vierge ;
- **score de fond des cases** (`s0`) : pour les deux cases dont le repérage capte du texte imprimé, le score mesuré à vide est soustrait.

Résultat : sur les 4 fiches vierges, aucune valeur n'est plus proposée (11 fausses valeurs avant étalonnage). Sur les fiches remplies annotées, les cases passent à 68/88 sans recul ailleurs.
