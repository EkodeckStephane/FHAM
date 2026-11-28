# Phase 9 — Préparation du dossier de resoumission

Date de contrôle : 28 novembre 2026  
Périmètre : assemblage, cohérence documentaire, artefacts de révision et traçabilité des fichiers de téléversement.  
Verdict de phase : **GREEN — dossier complet, cohérent et contrôlé pour revue finale par l’auteur.**

## Ensemble courant

Le [manifeste de téléversement](../submission/SPIC_revision_2026-11/UPLOAD_MANIFEST.md) recense les versions courantes :

- article révisé (62 pages), sources LaTeX et archive source;
- diff bleu uniquement (63 pages);
- réponse aux reviewers (19 commentaires et localisateurs, 10 pages);
- cover letter (1 page) et cinq Highlights;
- S1 (6 pages), archive de reproductibilité S2 et compagnon V1 de sécurité/endpoint du 28 novembre;
- graphical abstract en PNG, source vectorielle PDF et légende.

L’archive de reproductibilité conserve les octets de la candidate vérifiée après la phase 6; seul son nom de livraison est neutralisé et daté du 28 novembre. Le compagnon V1 du 24 novembre et les images QA restent dans `archive/`, hors du jeu courant.

## Contrôles

| Vérification | Résultat |
|---|---|
| Article, diff, réponse, cover letter, S1 | 62, 63, 10, 1 et 6 pages respectivement |
| Réponse | 19 commentaires et 19 localisateurs; compilation précédente vérifiée |
| Highlights | 5 puces; longueurs 74, 79, 63, 70 et 78 caractères |
| S2 reproductibilité | 5 793 entrées ZIP; intégrité ZIP vérifiée |
| S2 V1 sécurité/endpoint | 45 entrées ZIP; intégrité ZIP vérifiée |
| Graphical abstract | PNG 1800 × 720 px à 300 dpi et PDF vectoriel; rendu inspecté visuellement, pas de texte tronqué ni de chevauchement observé |
| Cohérence des nombres dans le graphique | Script vérifie les CSV avant génération : contrôlé 40/40; stress 163/219 (74,4%); familles uniformes 100%, ASCII imprimable 100%, texte à templates 12,5%, répétition adversariale 0% |
| Provenance du graphique | JSON de provenance avec SHA-256 des CSV et de la source d’article; copies de livraison issues des mêmes rendus |
| Checksums | Sidecars de livraison et SHA256SUMS du package rafraîchis après génération |
| Contrôle automatique final | `verify_phase9_package.py` PASS : 11 empreintes canoniques, 12 sidecars, 4 entrées de provenance et intégrité des deux ZIPs |
| Sorties internes | Archives historiques, logs, auxiliaires LaTeX et captures QA hors du jeu courant |

La cover letter distingue les 12 800 sessions générées sur quatre profils TCP/TLS locaux de la comparaison au corpus TLS capturé; elle rapporte séparément les observations AUC locales (1,00) et la comparaison au corpus (0,976).

## Portée du verdict

La phase 9 est **GREEN pour la préparation du dossier** : les livrables sont présents, alignés sur la révision actuelle et traçables. Le graphical abstract a été créé depuis les résultats archivés, et non repris de l’ancien visuel de provenance inconnue. Le PNG est prêt si Editorial Manager demande un graphique abstrait; le PDF sert de source vectorielle. Son JSON de provenance est conservé pour l’audit et n’est pas destiné au téléversement éditorial.

L’accès direct au guide éditeur a répondu 403 pendant le contrôle; ce rapport ne prétend donc pas confirmer si le graphical abstract est obligatoire ni vérifier les consignes spécifiques au portail. Cette incertitude n’empêche pas de fournir le fichier optionnel prêt à l’emploi, mais la consigne affichée par Editorial Manager doit prévaloir au moment du dépôt.

Ce verdict de préparation n’est pas un GO de soumission scientifique. **G7 et G-G2 restent ORANGE** dans l’audit global; aucun téléversement ni push public n’a été effectué.

## Artefacts

- [Manifeste de téléversement](../submission/SPIC_revision_2026-11/UPLOAD_MANIFEST.md)
- [README du dossier](../submission/SPIC_revision_2026-11/README.md)
- [Graphical abstract PNG](../submission/SPIC_revision_2026-11/graphical_abstract/FHAM_SPIC_Graphical_Abstract.png)
- [Graphical abstract PDF](../submission/SPIC_revision_2026-11/graphical_abstract/FHAM_SPIC_Graphical_Abstract.pdf)
- [Provenance JSON](../submission/SPIC_revision_2026-11/graphical_abstract/FHAM_SPIC_Graphical_Abstract.provenance.json)
- [Script de génération](../scripts/create_spic_graphical_abstract.py)
- [Script de vérification du package](../scripts/verify_phase9_package.py)
- [SHA256SUMS du package SPIC](../FHAM_Elsevier_SPIC/06_SUBMISSION_NOTES/SHA256SUMS.txt)
- [Guide de build et téléversement](../FHAM_Elsevier_SPIC/06_SUBMISSION_NOTES/BUILD_AND_UPLOAD.txt)
