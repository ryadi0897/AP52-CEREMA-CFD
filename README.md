# AP52 — Comparaison des trois démarrages

Les tableaux proviennent des calculs STAR-CCM+ du projet. Les valeurs sont des résultats numériques, sans validation expérimentale. Le pas est de 0,002 s et la vitesse cible de 0,7 m/s.

Ouvrir Figure_18.html dans un navigateur après téléchargement. Le fichier fonctionne hors ligne avec ses données intégrées. profils.json contient six listes, dans l’ordre brusque, 2 s et 5 s, à 5 puis 10 s pour chaque cas. Chaque liste contient les deux branches de la surface libre séparées par la coque. Les points sont exprimés en mètres horizontalement et en millimètres verticalement.

Avec Python et NumPy, exécuter python calculs.py pour contrôler les bilans et les deux sondes. Dans un dossier de travail vierge, python generate_ap52_24m.py écrit les deux maillages, puis python verify_mesh.py vérifie leur connectivité et leurs aires. Ne pas lancer le générateur dans un dossier contenant déjà des MSH du même nom.

Les fichiers bilan indiquent le temps (s), le volume (m³), la variation du stock (kg), la sortie nette cumulée (kg), l’écart (kg) et le cumul du mélange (kg). Les profils de vagues utilisent le mètre et la seconde. La médiane du rapport des résidus est calculée sur les pas de chaque fenêtre.
