# Phase 7 — Audit exploratoire de la fuite liée à la sélection des covers

Date de gel : 28 novembre 2026  
Statut : analyse post hoc descriptive; non confirmatoire.  
Question : dans le profil D-msg archivé, la sélection du premier cover faisable parmi une paire préassignée change-t-elle la distribution des images transmises par rapport à un choix indépendant au sein des mêmes paires?

## Population et sources figées

- Cohorte : `results/step2/detection/dmsg_selected_2000_per_family.csv.gz`, soit les 8 000 messages transmis dans le protocole D-msg, 2 000 par famille.
- Manifestes d’entrée : `results/step2/detection/dmsg_candidates.csv` et `results/step2/detection/dmsg_feasibility_all.csv`; le manifeste des 100 covers est `results/stability_step1/step1quater/manifest/D_b_images_sha256.csv`.
- Les entrées, leur nombre de lignes et leurs SHA-256 sont vérifiés avant calcul. Les IDs sélectionnés doivent appartenir à la paire préassignée de leur message.
- Les messages de contenu identique sont regroupés par SHA-256. Le script exige des paires et choix identiques au sein de chaque groupe. Aucun cover, message, paramètre ou résultat n’est sélectionné après consultation de l’analyse.

## Estimande et comparaison

Pour chaque message et chacun de ses deux segments, le protocole choisit le premier cover de la paire préassignée qui satisfait les contraintes d’affectation. L’observation est l’ID du cover sélectionné. Le contrôle apparié conserve la même paire et remplace ce choix par une sélection équitable à 1/2 entre ses deux membres. Ainsi, le contraste mesure le biais ajouté par la sélection de faisabilité à l’intérieur des paires; il ne compare pas la composition du catalogue D-b à une population naturelle d’images.

L’effet primaire est la distance de variation totale (TV) entre la distribution empirique des covers choisis et la distribution de référence induite par les deux extrémités de chaque paire à poids égal. L’analyse est faite séparément par famille sur les contenus distincts; une analyse candidate-pondérée est secondaire. Un test de randomisation conditionnel aux paires réattribue indépendamment le choix de chaque segment entre les deux extrémités (10 000 répétitions, graine 20261128). Les cinq tests (quatre familles et ensemble) sont corrigés par Holm. Des intervalles percentiles à 95 % sont calculés par bootstrap des contenus distincts au sein de chaque famille (10 000 répétitions, même graine).

## Interprétation autorisée

Une différence significative ou une TV élevée indique que le choix de faisabilité repondère les IDs de covers de cette cohorte et pourrait rendre la politique observable à un adversaire qui connaît le catalogue. Elle ne constitue pas, à elle seule, un résultat de stéganalyse par classifieur d’image, une mesure de fuite sémantique du message, ni une estimation de généralisation à une autre galerie, un autre domaine ou un trafic naturel. Une absence de différence détectable dans cette analyse ne prouverait pas l’indétectabilité.

L’analyse ne modifie pas les résultats géométriques, ne rouvre pas C-geo/F-geo, n’entraîne pas de classifieur, et n’utilise pas les pixels pour choisir les covers.

Script : `scripts/audit_phase7_cover_selection_leakage.py`. Sorties : `results/phase7_security/cover_selection_leakage_by_family.csv`, `cover_selection_leakage_summary.json`, et `cover_selection_input_manifest.json`.
