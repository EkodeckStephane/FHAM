# Phase 2 — audit des réponses aux reviewers

> **Mise à jour du 28 novembre 2026 :** les statuts de ce rapport sont un instantané intermédiaire du 26 novembre. La matrice finale faisant autorité, après la révision de l’article et les trois contre-audits, est [`phase10_reviewer_status_matrix_2026-11-28.csv`](phase10_reviewer_status_matrix_2026-11-28.csv), avec son contexte dans [`phase10_counter_audit_2026-11-28_FR.md`](phase10_counter_audit_2026-11-28_FR.md). Les six statuts partiels indiqués ci-dessous ne représentent donc plus l’état courant.

**Référence scientifique gelée :** `419a6a637c98233029875abb28bc83c7364a0c1b` (`419a6a6`).  
**Dossier de révision examiné :** commit publié `2b5071f0bd07d6a4c12a272e906812223dbdd556`; sources et PDF locaux actualisés le 26 novembre 2026.  
**Périmètre :** 19 commentaires originaux (R1: 4, R2: 4, R3: 11), réponses, emplacements revendiqués et contenu du manuscrit.

## Verdict de phase

**Phase 2 : ORANGE — revue point par point réalisée, mais six réponses demeurent partielles.** Douze points sont résolus au niveau de la réponse et des modifications visibles; un point est écarté avec justification scientifique. Les statuts et le texte intégral des commentaires/réponses sont consignés dans `phase2_reviewer_response_audit_2026-11-26.csv`.

| Statut indépendant | Nombre | Points |
|---|---:|---|
| RESOLVED | 12 | R1.1, R1.3, R1.4, R2.3, R2.4, R3.1, R3.2, R3.3, R3.7, R3.9, R3.10, R3.11 |
| PARTIALLY RESOLVED | 6 | R1.2, R2.1, R2.2, R3.4, R3.6, R3.8 |
| NOT APPLICABLE — SCIENTIFICALLY JUSTIFIED | 1 | R3.5 |
| UNRESOLVED | 0 | — |

« Résolu » signifie ici que la demande est traitée dans le texte et la réponse, et ne certifie ni l’exactitude des données, ni la validité mathématique, ni l’originalité bibliographique. Ces vérifications relèvent des phases suivantes.

## Points encore partiels et fermeture requise

- **R1.2 — payload effectif et surcharge :** l’article compare longueurs source, tailles de records protégés et ratios au chiffrement direct, et traite les distributions. Une métrique explicite d’efficacité de communication rapportant la charge utile source à l’ensemble des octets transmis n’a pas été identifiée. Définir le dénominateur et vérifier les coûts inclus avant de considérer la demande entièrement close.
- **R2.1 — motivation et importance scientifique :** le manuscrit expose le verrou du matching exact et le besoin d’une affectation bornée. La validité du *research gap* et le caractère distinct de la contribution dépendent encore de la confrontation au SOTA en phase 3.
- **R2.2 — sécurité de la chaîne :** la réponse documente des essais de records, de session et de transport et expose des hypothèses. La détectabilité image-only sous sélection conditionnelle de covers demeure explicitement non mesurée; les nombres de tests doivent être rapprochés des artefacts et de leurs unités en phases 5–7.
- **R3.4 — stéganalyse de l’image :** l’article distingue correctement l’invariance des pixels pour une image fixée du biais potentiel de la politique de sélection. La classification image-only demandée n’est pas évaluée. La réponse est transparente sur cette limite, mais la préoccupation de sécurité n’est pas empiriquement levée.
- **R3.6 — synchronisation :** les seuils de détection par position viennent d’un modèle indépendant avec correspondance parfaite et hashes stables. Le pilote mesure l’identification fermée de 8 covers sur 8, et la récupération à partir de la référence canonique; il ne mesure pas le rappel de keypoints/correspondances par position sur un échantillon indépendant représentatif. Présenter le seuil comme une exigence conditionnelle, pas comme une performance observée du détecteur.
- **R3.8 — chiffrement chaotique :** le manuscrit ajoute les trois références et précise qu’AES-GCM est le mécanisme effectivement évalué; aucune comparaison record-à-record n’est faite. La réponse satisfait la demande de discussion contextuelle, sous réserve de vérifier les références et d’éviter toute équivalence de garanties.

## Corrections rédactionnelles faites pendant la phase 2

Le résumé et la première phrase de l’introduction nomment désormais l’image partagée inchangée comme référence de hachage et le record externe protégé comme porteur des données de reconstruction. Les réponses R2.3 et R3.1 ont été alignées sur cette position. Les phrases répétées dans les réponses R3.5 et R3.7 ont été retirées. Les exclusions bibliographiques R1.4 et R3.5 sont conservées avec leur justification de pertinence, sans ajouter ces travaux comme comparateurs FHAM.

Les sources retouchées sont `revised/source/FHAM_SPIC_article.tex` et `review/Response_to_Reviewers_Revision.tex`. Le PDF de l’article a été reconstruit (57 pages), celui de la réponse (9 pages), et le diff bleu a été actualisé et reconstruit (57 pages). L’extraction du diff bleu trouve 4 495 segments de texte bleus et aucun segment rouge. La compilation du diff a nécessité la correction d’un marqueur LaTeX résiduel; le PDF livré est issu de la compilation corrigée. Les journaux LaTeX contiennent des avertissements de mise en page et de signets; ils ne signalent pas d’échec fatal pour ces trois sorties.

## Suite

Les six points partiels demandent soit des preuves/analyses supplémentaires, soit un contrôle de bibliographie. Ils seront traités dans les phases 3–7 sans inventer de résultats ni rouvrir C-geo/F-geo. La phase 2 ne donne pas de GO de resoumission.
