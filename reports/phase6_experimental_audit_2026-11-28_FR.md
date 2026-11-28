# Phase 6 — Consolidation expérimentale et ablations

Date : 28 novembre 2026  
Verdict : **GREEN — dans le périmètre des preuves expérimentales archivées et de l’analyse exploratoire A7**  
Portée : recalcul des résultats archivés, vérification des dénominateurs, comparaison appariée des affectations, consolidation des intervalles descriptifs et synchronisation des artefacts de soumission. Les expériences confirmatoires ne sont pas réouvertes. C-geo et F-geo restent exclus.

## Verdict et limites

Les vérifications prévues pour cette phase sont maintenant documentées et synchronisées. Les résultats centraux ont été recalculés depuis les données brutes. Le défaut de dénominateur de l'expérience de répétition est corrigé dans l'article et le supplément. Les incertitudes ECC sont estimées par bootstrap en grappes sur huit covers. L'ablation composite A7 a été calculée sur l'ensemble figé des candidats D-msg et comparée à A6 en ne changeant que la borne d'affectation (B=4 contre B=0).

A7 est **rétrospective et exploratoire**, car elle a été spécifiée après la production des résultats D-msg. Elle ne constitue pas une confirmation indépendante et ne se généralise pas au-delà de la cohorte de 10 000 candidats et du catalogue D-b utilisés. Son résultat est néanmoins informatif pour la contribution marginale de l'affectation bornée au pipeline observé. Les limites géométriques sont conservées : les sorties partielles C-geo sont exclues et F-geo demeure fermé conformément à l'arrêt G-G2. Ce verdict vert de phase 6 ne vaut ni validation de G-G2 ni décision globale de soumission.

## Vérifications et preuves

| Élément | Méthode / artefact | Résultat |
|---|---|---|
| Inventaire des essais archivés | `scripts/build_experiment_registry.py`; `reports/experiment_inventory.md` | 24 fichiers bruts de premier niveau, 36 435 lignes. La couverture des valeurs déclarées est lexicale et globale, pas une validation individuelle des protocoles. |
| B=2, longueur 200, corpus contrôlé | Recalcul depuis `mapping_comparison_controlled_raw.csv` | FHAM : 40/40. Les observations partagent huit covers; 40/40 ne signifie pas généralisation à des covers indépendants. |
| B=2, longueur 200, corpus de stress | Recalcul depuis `mapping_comparison_stress_raw.csv` | FHAM : 163/219 (74,43 %); Abdulsattar : 1/219 (0,46 %); WYSAWIS : 111/219 (50,68 %). |
| Familles de messages, longueur 200 | `message_family_coverage_raw.csv` | Uniform bytes 40/40; ASCII imprimable 40/40; texte templatisé 5/40; bytes répétés 0/40, sur huit covers et cinq messages par famille et cover. |
| Ablation codebook × affectation | `causal_codebook_ablation_raw.csv` | Matching exact : 0/80 pour chaque codebook; FHAM borné L1 : spectral 80/80, Arr.4 80/80, DCT ordinal 79/80, wavelet-gradient 74/80. Cette ablation isole l’affectation et reste distincte de la comparaison composite A7. |
| Robustesse stratifiée | `scripts/audit_phase6_archived_results.py` | Les 24 cellules corpus × transformation concordent avec le résumé traité, pour 47 960 essais. Les taux exacts restent nuls hors identité dans ces cellules. |
| Répétition ECC | `results/phase6_existing_evidence/ecc_repetition_unconditional_by_domain.csv` | 160 affectations planifiées par facteur r; affectations faisables : 160, 159, 118 pour r=1,3,5. Les 42 échecs à r=5 restent dans le dénominateur et comptent comme échecs. |
| A7, substitution exacte appariée | Protocole `protocols/phase6_A7_exact_substitution_posthoc_2026-11-28.md`; scripts `run_phase6_A7_exact_substitution.py` et `summarize_phase6_A7_uncertainty.py` | 10 000 candidats, dénominateur complet. A6 B=4 : 9 742/10 000; A7 B=0 : 1 646/10 000; 8 096 pertes A6→A7 et aucune réussite A7 seule. Analyse rétrospective exploratoire. |
| Cohortes géométriques | Manifests D-b/E-geo et journal d’incident C-geo | D-b développement; E-geo validation post hoc; C-geo partiel exclu; F-geo fermé. Aucun résultat C-geo/F-geo ne contribue aux estimations de phase 6. |

### A7 : résultats par famille

Les taux ci-dessous sont pondérés par les candidats générés; les intervalles utilisent 10 000 rééchantillonnages des contenus distincts (SHA-256) au sein de chaque famille, graine 20261128. Les contenus dupliqués ont des résultats identiques et sont vérifiés par assertion. Ces intervalles portent sur les contenus observés, pour le catalogue D-b fixé.

| Famille | Candidats | A6, B=4 | A7, B=0 | Perte appariée A6→A7 | IC 95 % du taux A7 par contenu distinct |
|---|---:|---:|---:|---:|---:|
| Octets répétés adversariaux | 2 500 | 2 500 | 1 336 | 1 164 | 54,55 % [48,22 ; 60,87] |
| Texte naturel templatisé | 2 500 | 2 335 | 39 | 2 296 | 1,55 % [0 ; 3,88] |
| ASCII imprimable | 2 500 | 2 434 | 129 | 2 305 | 5,16 % [4,32 ; 6,04] |
| Octets uniformes | 2 500 | 2 473 | 142 | 2 331 | 5,68 % [4,76 ; 6,60] |

Les fréquences A6/A7 utilisent les 2 500 candidats par famille. Les intervalles décrivent une autre estimande, à poids égal par contenu distinct; ils ne doivent pas être lus comme des intervalles autour des fréquences de la colonne candidate. Les résultats montrent une baisse marquée avec le matching exact dans cette cohorte et illustrent la valeur empirique de la relaxation bornée. Ils ne démontrent pas une performance universelle.

### Couverture des ablations A0–A8

| Configuration | État et preuve | Portée de l’inférence |
|---|---|---|
| A0 — matching exact | Présent dans l’ablation croisée codebook × stratégie et dans A7 (B=0). | Référence d’affectation sur entrées appariées. |
| A1 — FHAM borné seul | Présent dans l’ablation codebook × stratégie. | Faisabilité d’affectation; ne mesure pas le canal complet. |
| A2 — FHAM + compression | Coûts de record et compression comparés dans les sorties de canal existantes. | Analyse de coût; aucune supériorité de capacité end-to-end n’est inférée. |
| A3 — FHAM + correction d’erreurs | ECC répétition recalculé avec échecs d’affectation inclus; RS couvert séparément dans le pipeline V1/D-msg. | Résultats ECC distincts conservés; pas d’agrégation entre codes différents. |
| A4 — sélection de positions stables | Présente dans les protocoles de stabilité et le profil D-msg. | Composant évalué; pas de nouvelle revendication causale autonome. |
| A5 — fallback isolé | Pas d’estimation causale autonome dans cette réanalyse. Le profil A6/A7 conserve la même sélection ordonnée de deux covers et le même quota de positions de repli. | Aucune contribution indépendante du fallback n’est revendiquée; A5 n’est pas nécessaire pour l’estimand apparié A6/A7. |
| A6 — pipeline composite | Cohorte D-msg existante : compression, RS, positions stables, fallback et deux covers candidats. | Proxy de faisabilité end-to-end prétransmission; ce n’est pas un taux de récupération après transformation. |
| A7 — pipeline avec matching exact | Comparaison appariée recalculée sur les mêmes 10 000 candidats, en remplaçant B=4 par B=0. | Estime l’effet marginal de la borne dans cette cohorte seulement; analyse exploratoire post hoc. |
| A8 — AES-GCM direct | Référence de coût et de protection présente dans les essais de canal. | Référence cryptographique de taille/coût, pas un concurrent stéganographique. |

La limitation A5 est explicitée plutôt que transformée en résultat : l’article et la réponse aux reviewers n’attribuent pas au mécanisme de fallback un gain causal séparé. L’estimation principale d’A7 maintient le fallback identique dans les deux bras.

### ECC : estimations inconditionnelles et incertitude

La source archivée omettait les lignes d'essai lorsque l'affectation échouait. La réanalyse rétablit les 160 tentatives prévues pour chaque r et compte chaque affectation infaisable comme zéro récupération et zéro exactitude caractère. À r=5, les 30,4 % d'exactitude et 82,2 % d'exactitude caractère publiés précédemment étaient conditionnels aux 118 affectations faisables sur 160; les estimations inconditionnelles sont respectivement 22,4 % et 60,6 %.

| r | Faisabilité (160 assignations) | Exact valeur | Exactitude caractères, valeur | Exact géométrique | Exactitude caractères, géométrique |
|---:|---:|---:|---:|---:|---:|
| 1 | 100,0 % [100,0 ; 100,0] | 4,2 % [2,2 ; 6,3] | 58,8 % [49,0 ; 67,6] | 0,0 % [0,0 ; 0,0] | 9,4 % [8,2 ; 10,9] |
| 3 | 99,4 % [98,1 ; 100,0] | 9,2 % [6,6 ; 12,1] | 70,3 % [59,6 ; 79,0] | 0,0 % [0,0 ; 0,0] | 15,9 % [13,9 ; 18,1] |
| 5 | 73,8 % [62,5 ; 83,8] | 22,4 % [15,7 ; 28,8] | 60,6 % [47,7 ; 72,6] | 0,0 % [0,0 ; 0,0] | 15,9 % [12,9 ; 19,3] |

Intervalles percentiles descriptifs à 95 %, obtenus par 10 000 rééchantillonnages des huit covers (graine 20261128). Les bornes [0,0] pour l’exactitude géométrique décrivent les huit covers observés, tous à zéro; elles ne constituent pas une borne de population. Le script et les numérateurs/dénominateurs sont archivés dans `results/phase6_existing_evidence/`.

## Synchronisation des livrables

- Le texte révisé et `tab_ecc_repetition.tex` incluent le dénominateur inconditionnel, les intervalles par cover et leur interprétation limitée.
- Les sources de révision sous submission/SPIC_revision_2026-11/revised/source et FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/02_REVISION_SOURCE sont alignées; leurs fichiers article et diff2 ont les mêmes SHA-256. Le PDF article et le diff2 bleu uniquement ont été recompilés.
- Le générateur de tables lit désormais le CSV ECC réanalysé. Le supplément S2 est reconstruit depuis sa base d’archive et inclut les scripts, le protocole A7, le rapport de phase et les sorties CSV/JSON de phase 6.
- Le PDF article est recompilé, son tableau est vérifié par extraction de texte et rendu visuel (page 51); l’archive S2 passe `ZipFile.testzip()` et contient les scripts, données et protocole attendus. Les empreintes de l’article, du diff bleu uniquement et de S2 sont enregistrées dans leurs fichiers `.sha256`.
- Les anciennes sorties de l’acceptance gate de juillet 2026 et l’ancienne matrice d’affirmations sont conservées comme historique, mais ne constituent pas le verdict présent.

## Conditions de périmètre

1. Aucun rééchantillonnage, choix de paramètre ni sélection n’a été fait sur le test scellé.
2. Les essais par image et message partagent les mêmes covers; l’unité d’incertitude pour l’ECC est le cover, avec seulement huit grappes.
3. A7 est post hoc et exploratoire, malgré son protocole figé avant le calcul A7; les données D-msg existaient déjà.
4. La comparaison A6/A7 est limitée à la cohorte candidate D-msg, aux covers D-b et à la configuration fixée par le protocole. Aucun canal géométrique n’est évalué par A7.
5. C-geo/F-geo restent exclus conformément au gel existant; ce rapport ne lève pas le verdict orange G-G2.

## Verdict de phase

**GREEN pour la phase 6**, car les sorties utilisées sont réanalysées, les dénominateurs et les unités d’incertitude sont explicités, l’ablation composite manquante est fournie avec son statut exploratoire, et le manuscrit, ses sources de tableau et S2 sont synchronisés et vérifiés. Cette fermeture porte uniquement sur la consolidation expérimentale selon le périmètre ci-dessus. Elle ne certifie pas la validité universelle des résultats, la sécurité end-to-end, G-G2 ni le GO global de resoumission.
