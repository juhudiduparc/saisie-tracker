# Étalonnage de la lecture sur de vraies fiches scannées

Scripts utilisés en décembre 2026 sur les fiches de la ZS Watsa. Les fiches, les transcriptions et les caractères découpés ne sont **pas** dans ce dépôt (données de patients et de contacts) : il faut les fournir localement.

1. `orient.py`, `colorize.py` : pages PDF rendues à 150 dpi, remises à l'endroit, redressées (gris et couleur).
2. `zones.py` : zones manuscrites des fiches de suivi COUSP repérées à partir des étiquettes imprimées (Tesseract).
3. `realpipe.py` : portage Python de la chaîne de l'application (préparation de l'image, découpage `charRead`, normalisation 28×28, réseau).
4. `align.py` : alignement forcé d'un texte connu sur l'écriture (sur-découpage puis programmation dynamique).
5. `build_real.py` : caractères réels à partir des zones transcrites (fichiers `lab/*.txt`, une ligne par zone, `#` pour ignorer).
6. `train_real.py` : réentraînement du réseau (MNIST + polices + caractères réels), évaluation sur un dossier mis de côté.
7. `eval_e2e.py` : lecture de bout en bout des champs mis de côté.
