# Lecture des fiches manuscrites (OCR)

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
