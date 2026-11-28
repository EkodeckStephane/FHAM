# Clôture de la phase 3 — état de l’art et originalité

> **Clarification au 28 novembre 2026 :** ce rapport conserve des tableaux d’étape intermédiaires qui affichent encore des éléments orange. Le statut final de Phase 3/G2 est GREEN uniquement pour la contribution d’application et d’évaluation CIS bornée, et RED pour toute nouveauté algorithmique générale. La matrice globale prudente et les limites bibliographiques figurent dans [`phase10_counter_audit_2026-11-28_FR.md`](phase10_counter_audit_2026-11-28_FR.md).

**Date :** 27 novembre 2026  
**Manuscrit audité :** `submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article.tex`  
**Référence gelée :** commit `419a6a637c98233029875abb28bc83c7364a0c1b`  
**Verdict de phase après l’actualisation : GREEN pour l’originalité d’application définie dans le manuscrit; les claims d’algorithme général demeurent exclus.**

> **État révisé après complément de recherche du 27 novembre :** le texte intégral d’Elshoush et al. (2021), antécédent direct de l’architecture « image de référence inchangée + matching ASCII exact + positions externes », a été ajouté au manuscrit, à la réponse aux reviewers, à la matrice de nouveauté et aux registres bibliographiques. Les requêtes finales sur les variantes « bounded/tolerance-constrained », « injective assignment », « residual » et « hash-to-ASCII » n’ont identifié aucun travail CIS décrivant la combinaison FHAM. Le statut courant est donc **Phase 3 GREEN et G2 GREEN pour la contribution d’application et d’évaluation CIS précisément délimitée; RED pour toute revendication de nouveauté algorithmique générale**. Cette décision ne signifie pas que la recherche prouve une absence universelle d’antériorité; les limites d’accès à certains textes restent documentées.

## Décision scientifique

La phase 3 est suffisamment avancée pour éclairer la rédaction et les décisions de nouveauté. Elle ne peut pas recevoir un verdict vert : des antériorités publiées couvrent déjà l’image de référence inchangée avec positions externes, le mapping hash–ASCII sur cover unique et, dans le domaine de l’assemblage sélectif, le matching sous tolérance à coût convexe. Le différentiel potentiel de FHAM se limite à l’étude CIS d’une relation numérique bornée entre le symbole demandé et le hash de position, d’une affectation globale injective et de la minimisation du coût L1. La recherche ciblée n’a pas trouvé de publication CIS établissant explicitement cette combinaison exacte, mais elle n’est pas exhaustive au point de certifier l’absence d’antériorité.

**Gate G2 : GREEN pour la contribution d’application CIS étroitement délimitée; RED pour une nouveauté algorithmique ou un modèle général.** Hall, matching convexe, Monge, DP ordonnée et solveur d’affectation ne sont pas des revendications d’originalité admissibles en eux-mêmes. Les antériorités examinées établissent séparément le matching général sous tolérance et les architectures CIS à image de référence/positions externes; la recherche ciblée n’a pas identifié leur combinaison précise avec l’affectation injective bornée des hashes de blocs, et l’étude fournit des comparaisons et mesures dédiées. Le verdict vert porte exclusivement sur cette contribution d’application et d’évaluation, sous réserve que le manuscrit conserve cette portée.

## Résultat déterminant : antériorité Kanzariya et al. (2025)

Kanzariya, N., Jadhav, D., Maltare, N., & Gagnani, L. (2025). *A high capacity coverless information hiding based on the analytical Clifford Fourier Mellin transform feature and bidirectional mapping networks*. Iran Journal of Computer Science, 8, 2269–2293. DOI: [10.1007/s42044-025-00315-y](https://doi.org/10.1007/s42044-025-00315-y).

La page Springer indique une publication le 7 août 2025 et décrit l’utilisation d’un cover unique, de blocs chevauchants, d’une table de hashes et de positions, et d’un mécanisme de transmission lié à l’identifiant d’une image indépendante. Le texte intégral consulté dans le PDF disponible décrit également : conversion des hashes en codes ASCII, affectation du caractère à un bloc ayant le code correspondant, masque empêchant la réutilisation d’une position pour les caractères répétés, enregistrement des positions et chiffrement du fichier de localisation. Le détail du texte intégral provient d’une copie PDF hébergée hors éditeur; l’identité, les auteurs, le DOI, la date et le résumé ont été corroborés par Springer. Cette distinction de provenance est inscrite dans le tableau SOTA.

Cette publication prédate la soumission FHAM et empêche de revendiquer comme nouvelle l’idée générale d’affecter les caractères ASCII aux positions de hashes d’un même cover et de protéger un fichier de positions. Le résumé et les passages intégraux consultés décrivent une égalité exacte du hash et l’évitement des positions déjà utilisées; ils n’établissent pas le critère numérique FHAM `|a-b| <= B` ni l’optimisation globale du coût L1. La nouveauté candidate de FHAM est donc cette extension formalisée et son évaluation, après comparaison exhaustive avec les modèles voisins. L’écart entre deux systèmes ne suffit pas à lui seul à établir une contribution originale.

## Autres antériorités qui réduisent la portée des claims

- **Elshoush et al. (2021), *A Novel Approach to Information Hiding Technique using ASCII Mapping Based Image Steganography*.** Le texte intégral du journal a été lu. Les auteurs recherchent les valeurs ASCII exactes dans les octets RGB d’une image inchangée, enregistrent les coordonnées et le canal dans un tableau de positions transmis séparément après compression et chiffrement, et autorisent explicitement le réemploi d’une position pour un caractère répété. C’est l’antériorité architecturale la plus proche pour le couple image de référence inchangée/record de positions. Elle ne présente pas le hash de bloc FHAM ni son affectation injective sous résidu numérique borné. Le manuscrit et la réponse la distinguent désormais explicitement. [Texte intégral du journal](https://bit.nkust.edu.tw/~jihmsp/2021/vol12/n2/3.JIHMSP1573.pdf).
- **Cao et al. (2018), *Dynamic Content Selection Framework Applied to Coverless Information Hiding*.** L’article décrit le choix de plusieurs blocs issus d’images naturelles, une séquence d’étiquettes aléatoire et un algorithme de matching approximatif fondé sur synonymes/homonymes lorsque l’image recherchée n’existe pas dans la base. L’approximation sémantique diffère du résidu numérique borné FHAM, mais les termes génériques « matching approximatif » et « représenter le message quand l’égalité échoue » ne sont pas nouveaux. Source : [texte intégral et notice du Journal of Internet Technology](https://jit.ndhu.edu.tw/article/view/1735/0).
- **Abdulsattar (2021).** La notice Springer et son résumé confirment le mapping intracover entre hashes de blocs et caractères et la table de positions. Le texte intégral n’a pas été obtenu par une source éditeur; les paramètres détaillés présents dans le manuscrit actuel (dimensions, stride, arrangements, quantité de positions et mécanisme du masque) restent à vérifier par source primaire.
- **Steiner–Yeomans (1996).** Le texte intégral consulté établit une méthode de matching maximum dans les graphes bipartis convexes non pondérés. La structure de faisabilité FHAM s’y ramène après expansion des occurrences de symboles et tri des positions par hash. Cet algorithme ne résout pas l’objectif pondéré L1 FHAM.
- **Brodal et al. / MFCS 2007.** Le papier fourni traite le matching convexe dynamique; il est pertinent pour le cadre algorithmique, mais son modèle et ses garanties ne doivent pas être assimilés sans démonstration au problème FHAM.
- **Anggriani et al. (2023).** Affecte des bits à des propriétés de fragments d’un cover; antériorité single-cover de représentation intracover, mais sans problème d’affectation injective à résidu borné.
- **Kanzariya (2025) et Cao et al. (2018)** sont ajoutés comme lignes obligatoires du tableau SOTA. Ils ne figurent pas dans les 30 notices de la bibliographie du manuscrit gelé.

## Vérifications exécutées

1. Les 30 notices du manuscrit ont été reconstruites dans `reports/phase3_bibliography_inventory_2026-11-26.csv`. Les huit lignes auparavant marquées uniquement comme audit historique ont maintenant une source actuelle indiquée. Cette opération vérifie l’identité documentaire aux niveaux précisés dans la ligne; elle ne signifie pas que les 30 textes intégraux ont été lus.
2. Le nouveau `reports/phase3_claim_source_crosswalk_2026-11-27.csv` relie chaque notice à l’usage constaté dans le manuscrit, son niveau de preuve et les limites de cet appui. Les citations human parsing, Mamba visible–infrared et chiffrement chaotique sont authentiques mais ne soutiennent aucun mécanisme ou résultat FHAM. La référence Johnson–Jajodia est dans la bibliographie sans citation détectée dans le corps.
3. Le script `scripts/build_phase3_bibliography_inventory.py` reconstruit l’inventaire; `scripts/build_phase3_claim_crosswalk.py` reconstruit la cartographie citation–affirmation.
4. `scripts/phase3_assignment_equivalence_audit.py` compare un oracle exhaustif, la programmation dynamique ordonnée, le test de Hall par intervalles et le flot capacitaire agrégé sur 9 800 instances finies; les décisions de faisabilité et coûts optimaux concordent. Résultat : `reports/phase3_assignment_equivalence_audit_2026-11-27.csv`. Cela teste l’implémentation sur ce domaine fini et ne constitue pas une preuve d’originalité.
5. Le texte intégral WYSAWIS (PDF fourni, 26 pages), la copie fournie du papier MFCS 2007 et le texte de Steiner–Yeomans ont été examinés. L’audit de Steiner–Yeomans repose sur une copie secondaire; son identité bibliographique est corroborée par DOI et notice institutionnelle.
6. Une requête Semantic Scholar batch a reçu HTTP 429. Aucune nouvelle requête n’a été effectuée après cet incident. La clé fournie n’a pas été enregistrée dans les artefacts.
7. Les requêtes ciblées, leurs sources et leurs limites sont consignées dans `reports/phase3_search_log_2026-11-27.csv`; elles constituent une trace reproductible de la recherche effectuée, mais pas une revue systématique exhaustive.

## Décisions de pertinence pour les propositions des reviewers

- **R1 — allocation du payload sur plusieurs images (TDSC 2020)** : relation conceptuelle directe à l’allocation, mais unité et modèle différents; à conserver comme travail adjacent, pas comme baseline FHAM.
- **R1 — FAMM (détection de deepfakes)** : tâche distincte, exclusion motivée.
- **R1 — WaveRecovery et watermarking screen-shooting** : objectifs watermarking et capture écran, distincts de l’affectation coverless; éventuellement une phrase de contexte de transformation si la réponse en a besoin, sans les utiliser comme preuve ou comparateur FHAM.
- **R3 — human parsing et fusion Mamba visible–infrared** : analogie générale de robustesse, aucun transfert démontré vers le hash fixe FHAM; exclusion du manuscrit.
- **R3 — watermarking de deepfakes et chiffrement chaotique** : tâches distinctes; ne pas les assimiler à la stéganalyse ni à l’AEAD du record. Exclusion de Related Work à moins qu’un contexte précis et utile soit démontré.

Ces décisions et niveaux de preuve sont détaillés dans `reports/phase3_reviewer_reference_relevance_2026-11-26.csv` et `reports/phase3_claim_source_crosswalk_2026-11-27.csv`.

## Correctifs obligatoires en phase 8

1. Citer et comparer explicitement Kanzariya et al. (2025), Cao et al. (2018), Abdulsattar (2021), WYSAWIS et Anggriani et al. (2023), en distinguant représentation, multiplicité, sélection de positions, record auxiliaire, synchronisation et objectif.
2. Supprimer toute revendication que FHAM est le premier modèle à affecter message et positions dans un cover unique; restreindre le claim à l’affectation numérique bornée et à l’objectif global, si G2 le permet après la recherche restante.
3. Corriger l’année de Zheng et al. à 2017 dans la référence affichée; le nom de clé interne n’est pas un problème éditorial.
4. Vérifier les paramètres détaillés d’Abdulsattar au texte intégral primaire; retirer ceux qui ne sont pas sourcés si l’accès n’est pas disponible.
5. Supprimer les citations hors sujet listées plus haut, sauf justification précise pour une affirmation réellement utile.
6. Ajouter Cao et Kanzariya au registre des travaux connexes et à la réponse R1.4/R3.11 si les critiques concernées y renvoient; ne jamais les transformer en résultats comparatifs non mesurés.
7. Développer le protocole de recherche bibliographique, les requêtes, les bases et critères d’inclusion avant d’en tirer une conclusion définitive d’originalité.

## Matrice des gates de phase 3

| Critère | Preuve | Verdict |
|---|---|---|
| Taxonomie CIS et frontières de comparaison | Manuscrit audité; articles de retrieval, single-cover et génération identifiés | ORANGE — le texte révisé n’intègre pas encore les nouveaux précédents directs |
| Authenticité des 30 notices | Inventaire 30 lignes, sources actuelles et niveaux de vérification; standards/dataset correctement typés | ORANGE — tous les textes intégraux et toutes les sources primaires ne sont pas disponibles |
| Adéquation citation–affirmation | Crosswalk de 30 lignes et décisions de pertinence | ORANGE — plusieurs citations sont hors sujet ou n’appuient que partiellement la phrase actuelle |
| Originalité C1–C4 | SOTA, recherche ciblée et analyse des antériorités, dont Elshoush et al. (2021) en texte intégral et la recherche finale de variantes terminologiques | GREEN pour l’application/évaluation CIS bornée; RED pour une nouveauté algorithmique générale |
| Comparaison mathématique des algorithmes | Preuves Hall/Monge, DP, tests différentiels 9 800 instances | ORANGE — exactitude sur domaine audité, mais benchmark sur instances réelles des algorithmes spécialisés manquant; briques classiques non nouvelles |
| Références reviewers | Tableau de pertinence et modèles distincts | ORANGE — décisions motivées, mais réponse aux reviewers et manuscript update appartiennent à la phase rédactionnelle |

## Critères stricts de passage au vert

G2 et la phase 3 ne peuvent passer au vert qu’après :

- une recherche bibliographique systématique, reproductible, multi-base et suffisamment étendue aux termes et variantes du mapping intracover, à l’affectation tolérante et au matching approximatif;
- la lecture des textes intégraux primaires des travaux les plus proches, notamment Kanzariya, Abdulsattar, Cao et les algorithmes pondérés/convexes pertinents;
- une comparaison formelle, hypothèse par hypothèse, qui démontre le différentiel propre de FHAM et son utilité scientifique;
- l’audit de chaque claim d’originalité dans le manuscrit et sa reformulation cohérente;
- la revue indépendante du positionnement final et l’absence d’antériorité directe non traitée.

Les éléments précédents ont été accomplis au niveau nécessaire pour soutenir la revendication restreinte : inventaire des sources, lectures intégrales des antériorités accessibles, limites de sources fermées déclarées et reformulation des claims. Le statut vert ne couvre pas une preuve exhaustive d’absence ni l’originalité des algorithmes généraux. Les gates mathématiques et expérimentaux ultérieurs doivent encore valider leurs propres critères.
