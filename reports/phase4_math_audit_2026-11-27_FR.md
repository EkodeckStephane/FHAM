# Audit mathématique — Phase 4 (état d’avancement)

**Date :** 27 novembre 2026  
**Source examinée :** `submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article.tex`  
**Portée de ce contrôle :** modèle d’affectation, faisabilité par intervalles, déficit de Hall et modèle de synchronisation.  
**Verdict actuel : ORANGE.** Les éléments audités ci-dessous sont cohérents sous les hypothèses énoncées. La phase 4 complète reste ouverte pour l’audit du code, l’alignement exhaustif des formulations et la validation sur les données réelles.

## Hypothèses explicites

- L’alphabet est l’ensemble entier `0,…,255`.
- Le budget `B` est entier et appartient à `0,…,255`.
- Chaque position de message représente une unité de demande, y compris lorsque plusieurs positions contiennent le même octet.
- Chaque position de hash du cover est une unité distincte de capacité; deux positions peuvent avoir la même valeur de hash.
- L’affectation est injective et le résidu signé `δ = α − h` est conservé dans le record externe.
- La borne de récupération `p^n` suppose des détections correctes indépendantes, des correspondances parfaites, des hashes stables et aucune correction d’erreurs.

## Résultats examinés

| Élément | Vérification | Résultat | Conclusion autorisée |
|---|---|---|---|
| Faisabilité sans borne | Affectation de `n` demandes à des positions distinctes; résidu signé permettant de reconstruire chaque octet | Démonstration valide sous les hypothèses ci-dessus | Faisable si et seulement si `n ≤ |P(I)|` |
| Faisabilité bornée | Réduction à un matching saturant les sommets de demande, puis théorème de Hall | Démonstration valide | Critère exact pour le graphe construit avec le budget `B` |
| Agrégation par valeurs | Conservation des multiplicités et intégralité du flot | Réduction valide; chaque unité de flot peut être affectée à des positions et locations distinctes dans leur classe | Le réseau agrégé préserve exactement la faisabilité |
| Critère intervallaire | Comparaison de l’oracle exhaustif, du DP ordonné, du critère intervallaire et du flot sur 9 800 petites instances | PASS sur toutes les instances | Validation finie de l’implémentation du critère et de la preuve; ne prouve pas une originalité algorithmique |
| Déficit `H_B` | Vérification de `H_B=0` si et seulement si la faisabilité; contre-exemple à l’égalité avec le nombre de positions non appariées | PASS; 194 divergences entre `H_B` et déficit total dans le petit domaine, plus le cas construit `(demandes 0,255; capacités 1,254; B=0)` où `H_B=1` et deux unités restent non appariées | `H_B` mesure le pire déficit d’un intervalle, pas le déficit global du matching |
| Affectation L1 | Reformulation par variables binaires avec contraintes de couverture des demandes et d’unicité des positions | Formulation cohérente | Le solveur rectangulaire minimise la somme des déplacements parmi les injections bornées réalisables |
| Rayon de goulot `B*` | Faisabilité monotone en `B` | Propriété valide | Recherche binaire valide avec un oracle exact |
| Synchronisation | `p^n` sous indépendance; borne d’union sous seules probabilités marginales `≥p` | Expressions valides sous leurs hypothèses | Elles ne modélisent pas la correction d’erreurs, les dépendances, ni les erreurs systématiques de descripteur |

La définition du rayon de couverture exige un codebook non vide; cette hypothèse est maintenant explicite dans le texte. L1 mesure le déplacement numérique `Σ|δ_j|`. Dans le sérialiseur à largeur fixe décrit dans le manuscrit, ce coût ne réduit pas la taille du record à longueur et paramètres fixés; aucune conséquence automatique sur la robustesse, la sécurité ou la compression n’est revendiquée.

Pour l’analyse informationnelle, si le record clair `R` et le cover `I` suffisent à reconstruire exactement le message, alors `H(M|I,R)=0` sous le modèle déterministe déclaré. Si `I` est sélectionné indépendamment de `M`, alors `H(M|I)=H(M)`. Ces égalités ne démontrent pas la confidentialité du record : pour un ciphertext `C`, les conclusions conditionnelles dépendent de la clé, de l’AEAD, de la longueur observable et de la politique de sélection du cover. Si la sélection de `I` dépend de `M`, l’indépendance requise n’est plus acquise. Ce point demeure une déduction conditionnelle du modèle; il n’est pas présenté comme une preuve de sécurité globale.

Pour tout intervalle, `D[u,v]−C_B[u,v]` unités de demande dans cet intervalle ne peuvent être toutes appariées. La déficience du matching complet est donc au moins ce surplus; maximiser les intervalles donne `H_B ≤ d`, où `d=n−|matching_{max}|`. L’égalité n’est pas générale, comme l’illustrent les 2 211 cas où `H_B` est strictement inférieur à `d` dans l’analyse post hoc des 7 200 lignes.

## Critère intervallaire et coût

Pour les demandes de valeurs dans `[u,v]`, toutes les positions admissibles se trouvent dans l’intervalle hash élargi et tronqué par l’alphabet. La condition nécessaire et suffisante est

`Σ[a=u..v] d_a ≤ Σ[b=max(0,u−B)..min(255,v+B)] c_b`

pour chaque `0 ≤ u ≤ v ≤ 255`. Les voisinages des sommets de demande sont des intervalles. Les composantes connexes de l’union des voisinages sont contiguës; un ensemble déficitaire entraîne alors une violation pour l’intervalle des valeurs de demande correspondant à une composante. Réciproquement, une violation d’intervalle donne directement un ensemble de demandes dont la capacité de voisinage est insuffisante. Ce résultat est une spécialisation de Hall aux voisinages intervallaires, pas une revendication d’algorithme général nouveau.

Des sommes préfixes donnent chaque somme en temps constant après prétraitement. Le contrôle exhaustif coûte `O(K²)` et `O(K)` mémoire; pour `K=256`, il teste au plus 32 896 intervalles, indépendamment de la longueur du message. Le critère est décrit comme une option de décision; le manuscrit n’affirme pas qu’un solveur de production dédié a été intégré ou mesuré sur les corpus complets. Les timings publiés restent ceux des implémentations effectivement évaluées.

## Expériences de vérification exécutées

Commande : `python scripts/phase3_assignment_equivalence_audit.py`  
Sortie : `reports/phase3_assignment_equivalence_audit_2026-11-27.csv`  
Résultat : `instances=9800 result=PASS`.

Le domaine comprend les multiensembles de demandes de taille au plus 3, les codebooks de taille au plus 4 sur l’alphabet `0,…,3`, et `B=0,…,3`. Les tests comparent l’énumération brute, le DP ordonné, le critère d’intervalles et le flot agrégé; ils vérifient faisabilité et coût L1 optimal. Le contre-exemple du déficit total est également vérifié directement.

Une seconde analyse, strictement post hoc, a calculé `H_B` pour les 100 covers enregistrés, deux descripteurs, trois budgets (`B=2,4,8`), quatre familles de messages et trois messages par famille (7 200 cas). Elle ne lit pas les images et ne lance aucun matching : elle réutilise les hashes par position, les payloads zlib-9 et les étiquettes de faisabilité déjà archivés. Le critère `H_B=0` concorde avec les étiquettes dans **7 200/7 200 cas**. Les 1 800 cas par famille agrègent uniformément les six couples descripteur-budget.

| Famille | Cas infaisables / 1 800 | `H_B < déficit total d` |
|---|---:|---:|
| Uniform bytes | 845 | 584 |
| Printable ASCII | 1 010 | 816 |
| Templated natural-language text | 845 | 613 |
| Adversarial repeated bytes | 359 | 198 |

Ces résultats utilisent les payloads zlib-9 : les octets répétés se compressent en payloads courts dans ce protocole, ce qui réduit leurs demandes encodées. Ils ne contredisent pas les résultats de capacité des messages non compressés. Les résumés par descripteur et budget figurent dans `results/stability_step1/step1ter/audit_diagnostics/GQ0_posthoc/interval_hall_deficit_summary.csv`; les 7 200 lignes sont dans `interval_hall_deficit_by_message_cover.csv`. Le script `scripts/audit_hall_interval_deficit_gq0.py` régénère ces artefacts depuis les données archivées.

## Modifications rédactionnelles faites

- Ajout de la condition nécessaire et suffisante par intervalles et de sa justification au modèle formel.
- Définition de `H_B` avec avertissement explicite sur la différence entre déficit maximal d’intervalle et cardinalité totale non appariée.
- Ajout du coût `O(K²)` / `O(K)` et de la limite d’interprétation expérimentale.
- Restriction du domaine du budget à un entier entre 0 et 255.
- Hypothèse de codebook non vide ajoutée à la définition du rayon de couverture.
- Ajout de la borne d’union `max(0,1−n(1−p))` lorsque seule une probabilité marginale est connue.
- Mise à jour de la réponse R3.2; elle indique que la décision intervallaire est analytique et que le benchmark de production manque.
- Précision de la preuve : les demandes à voisinage vide sont explicitement traitées comme une violation singleton de Hall.
- Mise à jour des localisations de R3.2 (pp. 12–14 et comparaison aux pp. 21 et 23) et R3.10 (pp. 50–51).
- Compilation finale : manuscrit 60 pages, diff bleu seul 61 pages, réponse 10 pages. Les localisations R3.2 restent pp. 12–14 et R3.10 pp. 50–51. Les sources et PDF ont été resynchronisés entre `FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/02_REVISION_SOURCE/` et `submission/SPIC_revision_2026-11/`; les empreintes PDF correspondantes concordent.

## Limites et travail restant

- La vérification exhaustive porte sur un petit alphabet fini; elle ne remplace pas l’analyse de toutes les entrées de production ni une preuve mécanisée.
- Le code de production n’intègre pas encore le test intervallaire dédié; aucune accélération réelle sur le corpus complet n’est revendiquée.
- L’analyse sur les 7 200 cas confirme les labels de faisabilité archivés; elle reste un diagnostic descriptif post hoc, pas un résultat confirmatoire préenregistré.
- L’audit complet des interfaces entre formulation, sérialisation, bornes, alphabet accepté et implémentation reste requis.
- Les complexités et le comportement de tous les solveurs doivent encore être rapprochés du code réellement utilisé et de la version verrouillée des dépendances.
- La contribution et le positionnement mathématiques restent assujettis aux limites de recherche d’antériorité notées en phase 3.
- Les autres volets de la phase 4 — preuve et audit de tous les résultats mathématiques, propriétés de l’objectif L1, modèle informationnel, saturation, correction d’erreurs et concordance intégrale avec S1/S2 — ne sont pas clos par ce rapport partiel.

## Décision

**Phase 4 : ORANGE, non clôturée.** Le critère intervallaire, `H_B` et les hypothèses de synchronisation examinés sont documentés et vérifiés à leur portée déclarée. La barrière ne peut passer au vert avant l’audit des volets mathématiques restants et leur concordance avec l’implémentation et les artefacts de preuve.

## Mise à jour de l’audit — 27 novembre 2026

### Vérifications et correctifs complémentaires

- Le décodeur applique une saturation dans `[0,255]`. L’équation d’extraction du manuscrit explicite maintenant `sat_[0,255]`; le texte précise que cette opération est inactive sur le cover identique et qu’elle ne répare pas un symbole altéré après transformation.
- Les méthodes d’affectation valident désormais que le message est une chaîne d’octets (codes 0–255). Les bornes de déplacement sont des entiers de 0 à 255; `lambda` doit être fini dans `[0,1]` et l’échelle résiduelle positive et finie. Les scores de stabilité sont contrôlés comme probabilités finies dans `[0,1]`.
- Le banc de stabilité historique (`/255`) et les analyses Step 1 préenregistrées (`/B`) sont explicitement distingués dans le manuscrit et S1. Les valeurs de lambda des deux configurations ne sont pas assimilées ni regroupées.
- La documentation de sérialisation est corrigée : `>4sBHHHI` occupe 15 octets; les mentions de 13 octets ont été remplacées.
- Le diff bleu a été régénéré pour inclure les changements de l’équation d’extraction, du coût de stabilité et de la taille de l’en-tête.
- Les contrats ont été couverts par des tests de régression; la suite complète passe (**45 tests réussis**). Un avertissement non bloquant indique que pytest n’a pas pu créer son cache dans `.pytest_cache`.
- L’article (60 pages), le diff bleu (61 pages) et S1 (6 pages) ont été compilés. Les artefacts sont recopiés dans le paquet de révision.

### Limites résiduelles et portée

Le corpus d’attaques sauvegardé rapporte des précisions agrégées; il ne conserve pas pour chaque essai la valeur entière pré-saturation nécessaire à une mesure rétrospective propre de la fréquence et de l’impact du clipping. Aucun effet chiffré de cette saturation sur les anciens résultats n’est donc revendiqué. Les essais de robustesse devraient être recalculés à partir des hashes bruts s’il faut quantifier cet effet.

Le contrôle mathématique/code réalisé ici porte sur les affirmations et interfaces examinées dans cette phase; il ne remplace pas un nouvel audit cryptographique complet du protocole V1 ni la reproduction indépendante de tous les tableaux. Le critère intervallaire reste un diagnostic décisionnel hors du solveur de production. La suite de tests valide l’implémentation présente, mais les 9 800 cas exhaustifs sont bornés à de petites instances.

### Verdict mis à jour

**Phase 4 : ORANGE.** Les incohérences vérifiées entre équation et saturation, domaine des octets, paramètres de stabilité et taille de l’en-tête sont corrigées et testées. Le clipping reste sans quantification d’impact sur les mesures de récupération archivées; les limites de portée ci-dessus restent ouvertes. Le manuscrit, S1 et le diff bleu sont synchronisés et compilés.

Un autre comportement d’interface demeure à surveiller : `BaseMethod.extract` redimensionne automatiquement toute image dont les dimensions diffèrent de celles de l’assignation, avec Lanczos, avant de recalculer les hashes. Cette convention est présente dans le code; son usage dans les runners de transformation, et son effet sur les mesures archivées, n’ont pas été établis exhaustivement dans le présent audit. Elle ne doit pas être interprétée comme une synchronisation géométrique générale.

## Clôture finale de phase 4 — 27 novembre 2026

Le rapport de rejeu `phase4_saturation_resize_replay_2026-11-27_FR.md` remplace le verdict ORANGE précédent. Les archives locales, de stress et externes ont été rejouées; les métriques coïncident pour 66 569 lignes ou agrégats et aucune extraction sur 66 969 n’a invoqué le redimensionnement automatique. L’effet du clipping est quantifié : il change une seule décision de récupération exacte dans les essais ECC et aucun résultat de récupération dans les autres archives. **Verdict final Phase 4 : GREEN**, dans le périmètre mathématique et les essais archivés documentés par le rapport final.
