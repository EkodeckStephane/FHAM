# Phase 8 — Révision intégrale du manuscrit

Date : 28 novembre 2026  
Périmètre : manuscrit révisé, réponse aux reviewers, diff bleu, sources miroirs et artefacts de compilation.  
Verdict de phase : **GREEN — révision éditoriale et consolidation structurelle exécutées dans le périmètre de la révision**.

## Corrections réalisées

- Résumé réécrit autour du contexte, du verrou d’affectation intracover, de la méthode, du cadre d’évaluation, des résultats principaux et du positionnement face aux antériorités de matching. Le résumé compte **249 mots** selon le comptage tokenisé vérifié.
- Le résumé conserve les résultats bornés aux configurations évaluées : faisabilité B=2 et dépendance aux familles de messages; profil JPEG/bruit B=4; coût du record; limites géométriques; observations de sécurité et de détectabilité spécifiques aux essais.
- La nouveauté est formulée comme une instanciation CIS et une évaluation d’affectation à codebook fini. Le texte reconnaît les antériorités selective assembly, les algorithmes de matching associés et le fait que FHAM n’introduit pas un nouvel algorithme général de matching.
- Les formulations d’introduction qui attribuaient au protocole une « dissimulation du trafic » ont été remplacées par des responsabilités de transport shaping/synchronisation et par une description des propriétés effectivement mesurées. La formulation générale sur l’absence de modification pixel a été restreinte au cover fixé; l’audit de sélection conditionnelle reste exposé séparément.
- Les références des standards X25519, Ed25519, HKDF et AES-GCM sont désormais citées à l’endroit où ces primitives sont décrites. Toutes les entrées bibliographiques de l’article sont citées.
- Les localisateurs de la réponse aux reviewers ont été actualisés après regroupement : résumé pp. 1–2, métriques p. 19, modèle de menace p. 10, comparaison p. 21 et sections Related Work pp. 4–7.

## Contrôles effectués

| Contrôle | Résultat |
|---|---|
| Compilation article, deux passes pdfLaTeX | Réussie; 62 pages |
| Compilation diff bleu, deux passes pdfLaTeX | Réussie; 63 pages |
| Compilation réponse aux reviewers, deux passes pdfLaTeX | Réussie; 10 pages |
| Couleurs du diff2 | Texte noir et bleu seulement; aucune suppression rouge |
| Renvois LaTeX, citations et labels | Aucun renvoi/citation non résolu; aucun label dupliqué |
| Bibliographie | Aucune entrée non citée après ajout des références standards |
| Sources miroirs | Source article identique entre le dépôt de soumission et le répertoire canonique; diff2 synchronisé |
| Contrôle visuel | Première page, résumé/introduction, page de Related Work et pages 18/20 de la nouvelle hiérarchie des résultats rendus et inspectés |
| Archives et empreintes | Archive LaTeX reconstruite (47 entrées); sidecars et checksums SPIC rafraîchis |

## Découpage des résultats

La section Experimental Results regroupe désormais les résultats sous quatre ensembles : conception et mesures; faisabilité et comparaison des méthodes; récupération, coût des records et sécurité de communication; robustesse et synchronisation. Les 33 analyses détaillées restent sous forme de sous-sous-sections afin de conserver les localisateurs utiles aux 19 réponses et la traçabilité des métriques distinctes. La hiérarchie réduit la fragmentation sans retirer les résultats nécessaires pour répondre aux reviewers. Les détails des protocoles et des artefacts restent documentés dans S1/S2. Les résultats négatifs et les limitations utiles aux reviewers demeurent visibles.

La phase 8 est **GREEN** pour la révision intégrale et la cohérence éditoriale du manuscrit dans ce périmètre; ce verdict ne constitue pas une décision globale de soumission.

Le statut de cette phase ne lève pas le verdict **ORANGE de G7** établi à la phase 7, ni le verrou géométrique G-G2. Il ne constitue pas une recommandation de soumission.

## Fichiers modifiés

- `submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article.tex` et son PDF.
- `submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article_diff2.tex` et `submission/SPIC_revision_2026-11/review/FHAM_SPIC_article_diff2_blue_only.pdf`.
- `submission/SPIC_revision_2026-11/review/Response_to_Reviewers_Revision.tex` et son PDF.
- Sources miroirs sous `FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/02_REVISION_SOURCE/`.
- `FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/FHAM_SPIC_LaTeX_Source.zip`, README de soumission et sidecars SHA-256.


