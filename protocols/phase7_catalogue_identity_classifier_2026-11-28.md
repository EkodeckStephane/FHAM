# Phase 7 — Détectabilité image-only via identité du catalogue

Date de gel : 28 novembre 2026  
Statut : analyse exploratoire post hoc, fixée avant l’exécution du classifieur.

## Question et menace

Un observateur passif qui connaît le catalogue partagé peut comparer une image reçue aux images canoniques et retrouver son ID. Cette expérience mesure si l’ID seul distingue un cover retenu par le sélecteur FHAM du témoin tiré uniformément dans la même paire préassignée. Elle examine donc le biais de sélection dans le D-msg archivé; elle n’évalue pas les traces de pixels d’un algorithme de stéganalyse général sur des images de provenance inconnue.

## Données, partition et labels

- Cohorte : contenus distincts de `dmsg_selected_2000_per_family.csv.gz`, par famille, avec les paires canoniques et covers effectivement sélectionnés; tous les choix sont appariés par segment.
- Positif : ID du cover choisi par la règle archivée du premier cover faisable.
- Témoin : un des deux IDs de la même paire, tiré à probabilité 1/2 par segment avec une graine déterministe dérivée du SHA-256 du contenu et de l’indice de segment. Aucun pixel, feature réseau, message en clair ou famille comme feature n’est donné au modèle.
- Groupe : SHA-256 du contenu source. La partition train/test est déterminée sans utiliser les IDs de covers : SHA-256 du domaine `FHAM-PHASE7-ID-SPLIT-v1` concaténé au digest message; les premiers 80 % de l’espace lexicographique des digests vont au train, le reste au test. Les contenus identiques restent ensemble.
- Un classifieur catégoriel déterministe attribue à chaque ID un log-rapport de vraisemblance avec lissage de Laplace 0,5, appris sur les seules observations train. AUC et exactitude équilibrée à seuil log-rapport 0 sont évaluées sur test.
- Incertitude : 10 000 bootstraps par grappes de contenus test, à l’intérieur de chaque famille et au total. Les deux segments, les labels positif/témoin d’un même contenu et leurs choix appariés restent ensemble. Graine bootstrap 20261128.

## Arrêt et interprétation

Pas de réglage, sélection de modèle, recherche de seuil ou relance avec une autre partition. L’analyse porte sur quatre familles D-msg et le catalogue D-b fixe. Une séparation détectable indique une fuite liée à la politique de sélection dans cette population; elle n’établit ni une fuite du texte exact, ni la détectabilité sur une galerie différente. Une AUC proche de 0,5 ne prouverait pas l’indétectabilité générale.

Les résultats sont uniquement diagnostiques pour la révision scientifique. Ils ne réouvrent pas C-geo/F-geo et ne constituent pas une validation confirmatoire.

Script : `scripts/audit_phase7_catalogue_identity_classifier.py`. Sorties : `results/phase7_security/catalogue_identity_classifier.csv` et `catalogue_identity_classifier_summary.json`.
