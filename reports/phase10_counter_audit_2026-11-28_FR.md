# Phase 10 — Trois contre-audits Q1 internes

Date : 28 novembre 2026  
Version examinée : package de révision `submission/SPIC_revision_2026-11` après les compilations du 28 novembre 2026.  
Nature : contre-audits internes assistés par IA; ils ne constituent pas des évaluations humaines externes ni une garantie d’acceptation.

## Verdict de phase

**GREEN — les trois contre-audits et la boucle de correction de la phase 10 sont achevés.** Les erreurs vérifiables relevées pendant ces contrôles ont été corrigées et le package a été reconstruit/vérifié. Ce verdict porte sur l’exécution de la phase 10. Il ne signifie pas que toutes les préoccupations scientifiques sont closes ni que la resoumission reçoit un GO.

**Décision globale sur la resoumission : GO CONDITIONNEL, non autorisé à ce stade.** Les barrières globales **G-G2 et G7 restent ORANGE**; R3.2, R3.4 et R3.6 restent partiellement résolus. La confirmation des auteurs concernant la déclaration d’usage de l’IA reste également requise avant dépôt. Les résultats géométriques partiels restent exclus et C-geo/F-geo ne sont pas rouverts.

## Périmètre et sources inspectées

- Manuscrit révisé, diff bleu, réponse point par point, cover letter et S1 dans le package courant.
- Audits des phases 1 à 9, notamment les audits mathématique, logiciel, expérimental et sécurité.
- Sources de l’article et des réponses, scripts de packaging, sidecars SHA-256, manifeste et archives S2.
- Résultats archivés cités pour les essais géométriques, la faisabilité/récupération, la sélection des covers, la sécurité V1 et le transport.

Les trois perspectives ci-dessous ont été conduites comme des examens internes adversariaux distincts. L’extraction de PDF et la comparaison des empreintes vérifient l’artefact livré; elles ne constituent pas une reproduction indépendante de toutes les expériences scientifiques.

## Contre-audit 1 — Reviewer scientifique

### Objections examinées

1. **Originalité excessive possible.** Hall, l’affectation rectangulaire, le matching convexe et les coûts de type Monge sont des outils connus; la seule application de Hall ou une amélioration empirique ne permettrait pas de revendiquer un nouvel algorithme général.
2. **Positionnement CIS incomplet.** Des approches single-cover antérieures associent déjà des symboles ou des bits à des positions dans une image inchangée; l’affirmation d’une première affectation intracover ne serait pas défendable.
3. **Portée du matching tolérant.** La littérature d’assemblage sélectif et de matching pondéré interdit d’attribuer à FHAM une nouveauté générale en affectation à coût convexe.
4. **Capacité dépendante des contenus.** Les taux élevés sur uniform bytes/ASCII ne décrivent pas les messages répétitifs ni les distributions textuelles.

### Verdict et corrections

- Le manuscrit limite la revendication à l’étude CIS d’une affectation injective bornée sur un codebook fini dérivé des descripteurs, avec diagnostics de multiplicités et comparaisons à codebook commun. Il ne revendique pas un nouvel algorithme général de matching.
- Les antériorités single-cover et selective-assembly sont distinguées; les limites d’accès à certaines sources et la portée de la recherche bibliographique restent déclarées dans les rapports d’audit.
- L’abstract et la conclusion donnent les résultats à B=2 selon les familles : 100 % pour uniform bytes et ASCII imprimable, 12,5 % pour le texte à templates et 0 % pour les octets répétés, à la longueur évaluée de 200.
- La récupération cross-corpus est formulée avec son dénominateur complet : 735/57 888 récupérations exactes du message source, sur 12 cellules primaires; elle n’est pas confondue avec la faisabilité d’affectation.

**Verdict de cette perspective :** positionnement corrigé et défendable dans son périmètre restreint. L’originalité générale des algorithmes classiques n’est pas revendiquée; l’absence de preuve exhaustive d’antériorité est une limite résiduelle, non une preuve de nouveauté.

## Contre-audit 2 — Reviewer expérimental et reproductibilité

### Objections examinées

1. **Dénominateurs et métriques.** Une AF de 100 % pourrait être prise à tort pour une récupération exacte de 100 %.
2. **Sélection post hoc.** A7 est une analyse exploratoire post hoc et ne doit pas être décrite comme confirmatoire ou indépendante.
3. **Géométrie.** Les essais partiels C-geo ne peuvent pas être mélangés aux estimations principales; les seuils de correspondance par position ne sont pas mesurés par un taux d’enregistrement image-level.
4. **Reproductibilité du package.** Les sources, PDFs, archives et empreintes doivent être identiques entre dossier de livraison et répertoire canonique.

### Verdict et corrections

- La réponse R2.4 et l’article identifient explicitement 735/57 888 comme récupération exacte du message source dans les 12 cellules primaires; l’AFR est une métrique distincte.
- A7 reste étiqueté exploratoire/post hoc, avec ses données et son protocole conservés. Il n’est pas présenté comme test indépendant.
- G-G2 demeure ORANGE; les sorties C-geo partielles sont exclues des estimations et F-geo reste fermé. Pour R3.6, les taux ORB/RANSAC image-level de 99,50 % (BOSSBase) et 100 % (COCO) sont explicitement distingués du rappel des correspondances correctes pour chaque position; le texte précise que les seuils dérivés du modèle ne sont pas réputés atteints.
- La première vérification du package a détecté des empreintes périmées : l’archive LaTeX, les fichiers du graphical abstract, ainsi que plusieurs sidecars des PDFs. L’archive source a été reconstruite, les empreintes/sidecars rafraîchis et le diff bleu canonique synchronisé avec celui du dossier de livraison.
- `scripts/verify_phase9_package.py` a ensuite renvoyé **PASS** : 11 empreintes de package; 12 sidecars de livraison; graphical abstract 1800 × 720 px, 299,9994 dpi; ZIP S2 de reproductibilité avec 5 793 entrées et ZIP sécurité/endpoints avec 45 entrées; 4 fichiers de provenance.
- Les PDFs livrés ont été extraits et contrôlés : article 62 pages; diff 63 pages; réponse 10 pages; cover letter 1 page; S1 6 pages. Le diff contient uniquement des spans noirs et bleus (27 328 bleus; 4 750 noirs; aucun span rouge détecté). Article, réponse et diff contiennent les nouvelles formulations/dénominateurs contrôlés.

**Verdict de cette perspective :** package traçable et cohérent après correction des empreintes. Les tests ciblés et les analyses archivées ne remplacent pas une reproduction indépendante de toutes les expériences ni la validation des datasets externes.

## Contre-audit 3 — Reviewer sécurité et éditorial

### Objections examinées

1. **Pixels inchangés ≠ indétectabilité.** Une politique de choix du cover conditionnée par le message peut induire un biais même si chaque image demeure intacte.
2. **Protection AEAD ≠ dissimulation stéganographique.** Les résultats cryptographiques, la sélection d’images et le transport doivent être attribués à leurs couches respectives.
3. **Portée du protocole.** Les essais ne démontrent ni une preuve formelle, ni une gestion de clés de production, ni une détectabilité réseau universelle.
4. **Conformité et déclaration IA.** L’usage de l’IA dans l’analyse et la production d’une figure doit être déclaré de façon transparente; les déclarations à la première personne du pluriel supposent confirmation des auteurs.

### Verdict et corrections

- Le manuscrit distingue l’invariance pixel pour un cover fixé du biais de la politique de sélection. L’audit post hoc rapporte AUC catalogue-ID 0,562 (IC cluster-bootstrap 95 % : 0,544–0,579), avec sa galerie/cohorte et ses limites; il n’est pas appelé stéganalyse générale fondée sur les pixels.
- Les observations réseau restent bornées : AUC locale 1,00 dans les profils générés testés et AUC moyenne 0,976 contre le corpus TLS NonVPN capturé retenu. L’article les attribue au profil de communication observé, et non à FHAM seul.
- AES-GCM et les essais du prototype sont décrits comme protection du record et observations empiriques. L’hypothèse d’époque monotone externe, le cycle de vie des nonces/sessions et les limites d’effacement de secrets Python restent explicites. G7 reste ORANGE.
- La déclaration IA mise à jour spécifie l’assistance à la revue bibliographique, au développement du code d’audit post hoc, au plotting reproductible et à l’édition linguistique; le graphical abstract provient d’un script Matplotlib déterministe sur CSV archivés, sans générateur d’images ni œuvre tierce. La conformité à la politique générale Elsevier sur la transparence est prise en compte. La confirmation que tous les co-auteurs ont revu/édité le contenu final doit être obtenue avant soumission; cette confirmation ne peut être présumée par l’audit.

**Verdict de cette perspective :** les couches et limites sont mieux séparées et les risques observés sont conservés. G7 n’est pas levée et le protocole n’est pas présenté comme formellement sécurisé ou indétectable.

## Matrice finale des 19 commentaires

Les statuts détaillés et la raison pour chaque point figurent dans [`phase10_reviewer_status_matrix_2026-11-28.csv`](phase10_reviewer_status_matrix_2026-11-28.csv). Cette matrice remplace les statuts intermédiaires de l’audit de phase 2 du 26 novembre.

| Statut | Nombre | Commentaires |
|---|---:|---|
| RESOLVED | 14 | R1.1–R1.4; R2.1–R2.4; R3.1, R3.3, R3.7, R3.9–R3.11 |
| PARTIALLY RESOLVED | 3 | R3.2, R3.4, R3.6 |
| NOT APPLICABLE — SCIENTIFICALLY JUSTIFIED | 2 | R3.5, R3.8 |
| UNRESOLVED | 0 | — |

« Résolu » signifie que le commentaire a reçu une réponse motivée et que la modification correspondante est présente; cela ne transforme pas une limite déclarée en résultat positif ni ne certifie l’acceptation par le reviewer.

## Registre des risques résiduels

| Priorité | Risque / limite | Effet | Statut et suite |
|---|---|---|---|
| P0 | G-G2 géométrique ORANGE; succès inter-corpus faible et détection de correspondances par position non mesurée | Limite matérielle pour toute affirmation de récupération après géométrie | Respecter le gel; exclure les sorties partielles; aucune revendication de seuil atteint. Nouvelle étude uniquement sous protocole indépendant préenregistré. |
| P0 | G7 sécurité ORANGE; sélection conditionnelle et profil réseau mesurés dans des cadres restreints | Pas de revendication d’indétectabilité générale ou de sécurité formelle | Conserver les résultats négatifs, le modèle de menace et les limites V1. |
| P1 | R3.2 : test de Hall analytique O(K²) décrit, mais pas de benchmark d’un solveur spécialisé de production sur grandes charges | Comparaison opérationnelle incomplète | Indiquer cette limite; benchmark séparé si une revendication d’ingénierie spécialisée est nécessaire. |
| P1 | R3.4 : audit de sélection par identifiant de catalogue, non benchmark de stéganalyse pixel-image général | Détectabilité image-only seulement partiellement caractérisée | Maintenir le périmètre exact dans article/réponse; ne pas généraliser l’AUC. |
| P1 | R3.6 : exigences par position dérivées sous hypothèses et taux image-level seulement mesurés | Seuil de synchronisation en correspondances non validé empiriquement | Déclarer explicitement la mesure par position comme ouverte; aucun claim de réussite. |
| P1 | Déclaration IA affirme que les auteurs ont revu et édité le matériel | Engagement éditorial collectif | Confirmation de tous les auteurs avant dépôt. |
| P2 | Recherche d’antériorités non exhaustive; accès incomplet à certaines sources | Limite de certitude sur la nouveauté | Revendication de nouveauté étroite, textes accessibles et limites déclarés. |

## Boucle de correction et artefacts

1. Dénominateur de récupération et limites de R3.6 clarifiés dans l’article et la réponse.
2. Réponse R1.2 complétée par les fractions payload/record et les dénominateurs; les frais de cover et de transport sont exclus explicitement.
3. Diff bleu recompilé, vérifié sans texte rouge, puis synchronisé avec le répertoire canonique.
4. Archive source LaTeX reconstruite après les changements; empreintes de livraison et de package régénérées.
5. Vérificateur de package relancé : **PASS**.
6. Les fichiers auxiliaires LaTeX générés pendant les compilations de phase 10 ont été conservés dans l’archive locale `submission/SPIC_revision_2026-11/archive/build_intermediates/phase10_2026-11-28/`; ces journaux de build restent hors du package GitHub courant et hors des fichiers à téléverser à la revue.

Fichiers de référence :

- [`phase10_reviewer_status_matrix_2026-11-28.csv`](phase10_reviewer_status_matrix_2026-11-28.csv)
- [`phase7_security_audit_2026-11-28_FR.md`](phase7_security_audit_2026-11-28_FR.md)
- [`phase6_experimental_audit_2026-11-28_FR.md`](phase6_experimental_audit_2026-11-28_FR.md)
- [`phase8_manuscript_revision_2026-11-28_FR.md`](phase8_manuscript_revision_2026-11-28_FR.md)
- [`phase9_submission_package_2026-11-28_FR.md`](phase9_submission_package_2026-11-28_FR.md)
- [`verify_phase9_package.py`](../scripts/verify_phase9_package.py)

## Synthèse des gates globaux au 28 novembre

| Gate | Statut courant | Portée du verdict |
|---|---|---|
| G1 — Objet scientifique | GREEN | Problème et frontière entre codebook, affectation et protocole explicités. |
| G2 — Originalité | GREEN restreint / RED pour l’algorithme général | Seule l’application et l’évaluation CIS bornées sont revendiquées; Hall et les solveurs classiques ne sont pas revendiqués comme nouveaux. |
| G3 — Mathématiques | GREEN | Vérifications Phase 4 dans le périmètre documenté. |
| G4 — Bibliographie | ORANGE | Positionnement et références prioritaires audités; recherche non exhaustive et certains textes primaires/accessibles restent limités. |
| G5 — Méthodologie | GREEN avec limites | Protocoles, exclusions, incidents et statut post hoc tracés; cela ne convertit pas les explorations en confirmation. |
| G6 — Expérimentation | ORANGE au niveau de la resoumission | Phase 6 est close pour les preuves archivées; la barrière géométrique G-G2 reste orange et la synchronisation par position n’est pas validée. |
| G7 — Sécurité | ORANGE | Résultats et limites audités; pas de sécurité formelle, de déploiement général ni d’indétectabilité générale. |
| G8 — Reproductibilité | GREEN pour les artefacts contrôlés | Les packages, copies, sidecars et ZIPs passent les contrôles; cela ne vaut pas reproduction indépendante de chaque expérience. |
| G9 — Intégrité scientifique | GREEN dans le périmètre audité | Résultats négatifs, exclusions et analyses post hoc sont conservés et qualifiés. |
| G10 — Cohérence globale | GREEN pour le package courant | Article, réponse, diff, S1 et artefacts contrôlés sont alignés; confirmation finale des auteurs sur l’IA reste préalable au dépôt. |

Le statut de G4/G6 est plus prudent que la clôture opérationnelle des phases 3/6 : une phase peut être achevée dans son périmètre alors que la barrière globale conserve une limite scientifique matérielle.

## Décision finale

La phase 10 est **GREEN comme phase de contre-audit et de correction**. Le dossier demeure **GO CONDITIONNEL** et n’est pas prêt pour dépôt sans décision des auteurs sur les limites résiduelles et confirmation de la déclaration IA. Aucune garantie d’acceptation n’est formulée. Aucun téléversement ni push distant n’a été effectué.
