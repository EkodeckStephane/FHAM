# Audit initial FHAM — phase 1

**Manuscrit :** IMAGE-D-26-01586, *Bounded Intra-Cover Hash Assignment for Coverless Image Steganography*  
**Revue :** *Signal Processing: Image Communication*  
**Référence gelée :** `419a6a637c98233029875abb28bc83c7364a0c1b` (`419a6a6`)  
**Branche distante vérifiée :** `revision/step2-end-to-end-2026-11-21`, à `419a6a6` lors de cet audit  
**État de publication vérifié après transfert :** la branche GitHub pointe maintenant sur `2b5071f0bd07d6a4c12a272e906812223dbdd556`, enfant direct de la référence gelée. L’API GitHub expose le dossier de révision et son archive principale sous forme de pointeur LFS (SHA-256 `08f631c1b3025ef475ce8b0b6556ddac5a9467af9aad35019e56711292267ecd`, taille 188 214 269 octets). Cela confirme le commit et le pointeur LFS, pas encore le téléchargement et l’ouverture du contenu binaire depuis GitHub. Les modifications locales non suivies ou modifiées demeurent hors de la preuve au commit de référence.

## 1. Portée, méthode et verdict de phase

La référence a été vérifiée par Git local et par l’API GitHub. `419a6a6` est le commit intitulé *Enforce orange G-G2 stop and archive partial C-geo*. Les commits `a7849bb` (ablation des paramètres, 14 novembre), `a4775ee` (gel du protocole Étape 2, 21 novembre) et `419a6a6` sont des ancêtres successifs de la branche. Ils représentent des états différents : l’arbre de `a7849bb` ne contient pas les protocoles 1bis/1ter/1quater et Étape 2 tels qu’ajoutés plus tard; `a4775ee` gèle le protocole; `419a6a6` ajoute les résultats post hoc E-geo, l’incident et l’arrêt G-G2.

Le dépôt au commit contient 3 597 chemins suivis; 3 181 relèvent des catégories protocoles, résultats, scripts, code, tests, article, suppléments et rapports. Ces comptes indiquent le volume de l’arbre, pas le nombre d’artefacts scientifiquement validés. L’arbre racine comprend `config/`, `dataset/`, `paper/`, `protocols/`, `references/`, `reports/`, `results/`, `scripts/`, `src/`, `tests/`, les fichiers de dépendances et les instructions de reproduction.

Les deux rapports d’audit locaux du 26 novembre ont été lus. Ils déclarent explicitement être des restitutions structurées d’audits conversationnels, non des transcriptions intégrales ni une nouvelle exécution indépendante. Ils constituent des pistes et constats antérieurs à vérifier, et non des preuves expérimentales autonomes. Le premier signale notamment une lacune d’accès initial à l’archive S2; le second actualise l’accès au dépôt et corrige le cadrage AES-GCM/FHAM. Leurs verdicts antérieurs ne sont donc pas confondus avec ce présent audit.

**Verdict phase 1 : GREEN pour l’inventaire complet et le gel de référence.** L’inventaire SHA-256 des 3 597 blobs gelés est produit; les 21 tableaux historiques et leurs 23 liens vers les données concordent avec les manifestes après application des filtres de checkout Windows. Les 36 tableaux du manuscrit révisé sont identifiés et reliés (32 fragments externes et 4 tableaux intégrés directement dans le LaTeX), avec les sources et les lacunes marquées. Les cinq figures et l’algorithme sont également inventoriés; toutes les ressources graphiques référencées sont présentes et hachées. Le paquet de soumission au commit `2b5071f` est inventorié et ses 104 fichiers contrôlés contre les copies locales; l’intégrité LFS/ZIP est vérifiée localement. Le statut GREEN clôt l’inventaire, pas la validation scientifique ni la reproduction des expériences.

## 2. Inventaire initial des artefacts au commit gelé

| Domaine | Emplacements à la référence | État d’inventaire |
|---|---|---|
| Manuscrit, tableaux, figures | `paper/`, sources LaTeX, tableaux générés et figures | Présents dans le dépôt; la révision Elsevier complète et son PDF doivent être comparés aux pièces locales de soumission et à leurs commits. |
| Code scientifique | `src/`, notamment modules FHAM, descripteurs, canal et V1 | Présent; couverture fonctionnelle et concordance des résultats à auditer en phase 5. |
| Protocoles | `protocols/`, étapes 1, 1bis, 1ter, 1quater, Étape 2, gel et addendum | Présents; statuts de protocole et amendements doivent être interprétés avec ordre chronologique. |
| Scripts | `scripts/`, runners, analyse, synthèse, génération de tables | Présents; les scripts producteurs exacts de chaque chiffre restent à relier dans une matrice automatisée. |
| Données et sorties | `results/`, sorties tabulaires, archives compressées, manifestes et journaux | Présents en partie; quelques données sources externes (images/captures) sont référencées sans distribution intégrale. Disponibilité n’équivaut pas à reproduction. |
| Tests | `tests/`, configuration pytest | Présents; aucune nouvelle suite de tests n’a été exécutée pendant cette phase. |
| Dépendances | `environment.yml`, `requirements.txt`, `requirements-lock.txt`, `pyproject.toml`, Dockerfile | Présents; cohérence du verrouillage avec les runners et V1 non vérifiée à cette phase. |
| Rapports | `reports/`, notamment rapports d’exécution Étape 2 et P4 | Présents; les journaux et résumés doivent être rapprochés des données brutes et des hashes. |
| Suppléments S1/S2 | pièces locales de soumission et archives candidates | S1 et S2 ne sont pas établis comme artefacts versionnés au commit gelé par le seul inventaire racine; contrôler les fichiers exacts, provenance, SHA et contenu. |
| Références | `references/`, bibliographie et journaux de vérification | Présents; vérification DOI/métadonnées intégrale et analyse des textes complets non achevées. |
| Incidents Étape 2 | `results/step2/geometry/`, `reports/`, protocole d’extension post hoc | Présents et matériels; sorties partielles C-geo exclues des estimations et stop G-G2 documenté. |

## 3. Relation des références Git

| Référence | Rôle établi par le message du commit | Relation vérifiée | Usage dans l’audit |
|---|---|---|---|
| `a7849bb533805bb817c59dd587f2bdf34aadb703` | Ajout des résultats d’ablation de paramètres | Ancêtre de `a4775ee` et de `419a6a6` | Source d’une version antérieure des expériences; ne pas substituer son arbre aux résultats gelés. |
| `a4775eeba7524065cfc3055c1c144f90ef039336` | Gel du protocole Étape 2 | Ancêtre de `419a6a6` | Référence protocolaire antérieure à l’ouverture post hoc et au stop. |
| `419a6a637c98233029875abb28bc83c7364a0c1b` | Stop G-G2 orange et archivage des sorties C-geo partielles | Commit GitHub de la branche vérifié | Base scientifique et de traçabilité pour cet audit. |
| `2b5071f0bd07d6a4c12a272e906812223dbdd556` | Publication du paquet de révision SPIC | Enfant direct de `419a6a6`; branche GitHub vérifiée sur ce SHA après transfert | Paquet audité au niveau intégrité : 104/104 chemins attendus présents; 91 fichiers identiques octet pour octet et 13 identiques après normalisation des fins de ligne. LFS et ZIP vérifiés ci-dessous. |

Au commit `419a6a6`, les fichiers C-geo indiquent `pixels_opened=true`, 200 codebooks, quatre archives d’affectation, 168 lignes de messages et 14 groupes complets; les sorties partielles sont déclarées exclues. Le journal de reprise indique un refus de relance. L’extension qualifie l’essai post hoc. G-G2 reste orange; le runner ordonne de ne pas reprendre C-geo et de ne pas ouvrir F-geo. Ces décisions sont conservées dans l’audit; aucune relance C-geo/F-geo n’est prévue.

### Vérification des tableaux et des artefacts de soumission

Le premier contrôle avait comparé les SHA des octets LF des blobs Git aux SHA calculés par les manifestes sur les fichiers restitués en checkout Windows. Ce contrôle ignorait `core.autocrlf=true` et était invalide. Le script a été corrigé pour appliquer les filtres de checkout (`git cat-file --filters`) avant de comparer.

Résultat corrigé au commit `419a6a6` : **21/21 tableaux** ont un manifeste; les **23/23 liens entrée→table** existent et leurs SHA-256 calculés sur le contenu checkout concordent avec les manifestes; les **21/21 SHA de sortie** concordent. Les manifestes désignent `scripts/generate_tables.py` comme générateur. Le paramétrage scientifique de chaque expérience n’est toutefois pas inscrit dans ces manifestes de rendu; il doit être relié aux manifestes d’expérience et protocoles pour fermer la matrice complète.

Au commit de publication `2b5071f`, **104/104 fichiers** du paquet local correspondent aux chemins versionnés. 91 sont identiques octet pour octet; les 13 écarts restants sont uniquement des fins de ligne et les contenus normalisés concordent. L’archive S2 principale fait 188 214 269 octets et son SHA-256 local `08f631c1b3025ef475ce8b0b6556ddac5a9467af9aad35019e56711292267ecd` correspond au pointeur LFS public. Les deux archives ZIP passent `ZipFile.testzip()` sans erreur : S2 principal, 5 778 entrées; compagnon sécurité V1, 29 entrées. Le binaire S2 distant n’a pas été téléchargé indépendamment; l’identité locale↔pointeur LFS↔commit est établie.

Les empreintes SHA-256 des pièces éditoriales locales concordent avec les fichiers versionnés au commit de publication : PDF original, PDF révisé, réponse, cover letter, diff bleu seul, S1 PDF et S1 TeX. La source originale et la source révisée du paquet sont incluses, ainsi que les sources de réponse, lettre et supplément. Cette vérification porte sur l’intégrité et l’identité des artefacts, pas encore sur leur exactitude scientifique ni leur rendu final.

## 4. Matrice initiale des 19 critiques

Les statuts ci-dessous reprennent les diagnostics des deux audits précédents, comme hypothèses de travail. Ils ne sont pas une validation finale des reviewers. L’examen des modifications paginées et des preuves sera fait en phase 2.

| ID | Sujet résumé | État déclaré antérieurement | Contrôle encore requis |
|---|---|---|---|
| R1.1 | Coût message et métadonnées | Résolu selon audit 1 | Recalculer tailles du message source/prétraité, record protégé, session et dénominateurs. |
| R1.2 | Payload effectif et distribution | Résolu, avec complément recommandé | Définir capacité effective, faisabilité, coût et coût par message récupéré. |
| R1.3 | Géométrie et synchronisation | Résolu rédactionnellement | Aligner conclusion et mesures réellement distinctes; caractériser portée de récupération. |
| R1.4 | Quatre références IEEE suggérées | Partiellement résolu | Vérifier DOI, textes intégraux et pertinence individuelle avant citation/exclusion. |
| R2.1 | Motivation scientifique et gap | Partiellement résolu après correction de l’audit 2 | Établir l’antériorité et l’utilité spécifique au-delà d’une reformulation d’outils connus. |
| R2.2 | Sécurité de la chaîne complète | Partiel | Séparer FHAM, AES-GCM, session, cover selection, trafic et image-only; préciser preuves et limites. |
| R2.3 | Secret dans record externe, image inchangée | Partiel selon audit 1 | Vérifier les premières phrases du résumé et introduction ainsi que la réponse. |
| R2.4 | Faisabilité versus récupération | Résolu antérieurement | Contrôler terminologie et dénominateurs dans tout le dossier. |
| R3.1 | FHAM comme couche, frontières architecturales | Partiel | Vérifier résumé, contributions, architecture et résultats. |
| R3.2 | Coût pratique du critère de Hall | Partiel | Vérifier analyse, implémentation, exactitude et coût comparé aux solveurs. |
| R3.3 | Robustesse des descripteurs visuels | Partiel | Vérifier références et ne pas transposer leurs garanties à FHAM. |
| R3.4 | Stéganalyse image-only | Partiel | Évaluer sélection conditionnelle des covers; invariance de pixels seule insuffisante. |
| R3.5 | Référence watermarking/deepfake | Partiel | Discuter pertinence sans confondre watermarking, stéganalyse et chiffrement. |
| R3.6 | Seuil de synchronisation nécessaire | Partiel | Définir positions/correspondances/hashes et relier aux données observées. |
| R3.7 | Effet de distribution dans résumé/conclusion | Résolu antérieurement | Vérifier présence, absence de répétition et concordance des chiffres. |
| R3.8 | Chiffrement chaotique | Résolu antérieurement | Valider discussion bibliographique et ne pas suggérer équivalence à AES-GCM. |
| R3.9 | λ fixe et changement de distribution | Insuffisant dans audit 1 | Vérifier transfert, sélection de λ et séparation des ensembles. |
| R3.10 | Hall en cas d’erreurs de localisation | Partiel | Séparer nouvelle affectabilité du décodage du record original. |
| R3.11 | Taxonomie CIS | Résolu antérieurement | Confirmer distinctions retrieval, génération, multi-cover et single-cover mapping. |

## 5. Matrice initiale des observations des deux audits PDF

| Observation antérieure | Provenance | Traitement pour la suite |
|---|---|---|
| Noyau mathématique plausible; originalité doit être confrontée au matching biparti convexe, à Hall, à L1, au flot et à AllDifferent | Audit 01, sections 3–4 | Refaire recherche bibliographique, preuve, tests différentiels et cadrage de contribution. |
| FHAM ne peut être évalué comme concurrent stéganographique d’AES-GCM; AES-GCM direct est une référence de coût/protection | Audit 02, section 1 | Appliquer cette correction dans toutes les comparaisons et documents. |
| Récupération combinée rapportée à 94–98,75 % sous certaines configurations; configurations ne sont pas homogènes aux expériences B=2 | Audit 01, section 4 | Vérifier la table, le protocole, les populations, les IC et le dénominateur avant reprise. |
| G-G2 orange; une seule famille atteint le seuil; les sorties C-geo sont partielles et exclues, F-geo reste fermé | Audit 02, section 2 et commit gelé | Conserver stop; traiter P4 comme post hoc et ne jamais réintégrer les sorties exclues. |
| Défauts potentiels cache codebook, stabilité inconnue=1, heuristique aléatoire, saturation décodeur, dépendances | Audit 02, section 3 | Vérifier le code au commit, écrire les tests de régression demandés avant de conclure à l’impact. |
| AUC=1,00 dans des profils TCP/TLS locaux ne justifie qu’une conclusion limitée aux profils mesurés | Audit 01, section 5 | Vérifier features, flux bruts, split et répliquer les statistiques si possible. |
| Image non modifiée ne prouve pas l’indétectabilité si la sélection du cover dépend du message | Audit 01, section 5; Audit 02, sections 1 et 5 | Modéliser cover fixé versus cover sélectionné conditionnellement; mesure séparée à prévoir si pertinente. |
| Les 4 articles IEEE ont des pertinences différentes : allocation multi-image (forte indirecte), watermarking fréquentiel/écran-caméra (contextuelle), FAMM deepfake (faible) | Audit 02, section 4 | Recontrôler DOI et textes intégraux; répondre point par point à R1.4. |
| Vérification de données sauvegardées n’est pas reproduction indépendante | Audits 01–02 | Étiqueter chaque résultat comme disponible, inspecté, recalculé, reproduit ou non vérifiable. |

## 6. Contributions revendiquées et preuves disponibles à ce stade

| Contribution candidate | Preuve actuellement repérée | Limite / décision provisoire |
|---|---|---|
| C1 — Affectation injective intracover à déplacement borné | Formulation du manuscrit et implémentations au dépôt; comparaison exact/borné dans tableaux existants | Originalité spécifique non établie avant revue SOTA. |
| C2 — Caractérisation de faisabilité et optimisation globale | Théorème de Hall proposé, solveur d’affectation/flot, tables et données sauvegardées | Preuve complète et antériorité d’intervalles à établir; optimisation L1 et décision de faisabilité à séparer. |
| C3 — Couche indépendante du descripteur | Résultats de codebooks communs cités dans Audit 02 : exact 0 % et borné B=2 entre 92,5 % et 100 % selon descripteur | Résultat sauvegardé, reproduction indépendante non effectuée; généralisation circonscrite aux descripteurs/corpus évalués. |
| C4 — Évaluation d’une intégration CIS–cryptographie | Sérialisation, canal auxiliaire, sécurité V1, détection réseau | Évaluation composite, non primitive nouvelle; sécurité globale et dissimulation image-only non démontrées. |

Matrice détaillée requise pour la phase suivante : **affirmation → hypothèses → méthode → preuve source → résultat recalculé → limites → formulation autorisée**. Aucun résumé de cette table n’est une validation d’originalité ou de sécurité.

## 7. Dépendances scientifiques et logicielles

| Chaîne | Dépendances identifiées | Contrôle à réaliser |
|---|---|---|
| Descripteur → codebook | `src/fham/descriptors.py`, `hashing.py`, jeux d’images externes et prétraitement | Provenance, dimensions, coordonnées, stabilité et répétabilité. |
| Message → affectation | `assignment.py`, `methods.py`, solveurs SciPy / flot / algorithmes internes | Contrats, exactitude, optimalité, cas impossibles, coût. |
| Affectation → récupération | `channel.py`, ECC et prétraitement/compression, sérialiseur | Entropie, pertes, erreurs corrélées, coûts réels et récupération exacte. |
| Session V1 | `v1.py`, X25519, Ed25519, HKDF, AES-GCM, SHA-256, SQLite | Versions, dérivation, nonce, anti-rejeu, rollback, provisioning, menace. |
| Expériences | scripts runners/summarizers, configurations, seeds, manifests et données externes | Identifier le script producteur exact, arguments, dépendances figées, SHA et unité d’analyse. |
| Article et suppléments | LaTeX, `elsarticle`, BibTeX, figures, tables et PDFs | Comparer sources, valeurs, références, renvois, pagination et contenu rendu. |

Les rapports antérieurs signalent notamment que `reedsolo` pourrait manquer du verrouillage et que la configuration de dépendances doit être confrontée aux expériences. Cela reste un constat à reproduire au commit gelé, pas une conclusion définitive sur les résultats.

## 8. Expériences existantes, manquantes et gelées

| Question | Existant repéré | À vérifier / manquant | Décision de protocole |
|---|---|---|---|
| Faisabilité B=2 et multiplicité | `results/bounded_assignment*`, `stress_bounded_assignment*`, tableaux de famille | Recalcul des taux, dénominateurs, intervalles et lien producteur | Audit des sorties existantes avant tout nouvel essai. |
| Attribution causale du matching borné | `causal_codebook_ablation*`, données par descripteur et tabulation | Reproduction, appariement des covers et budgets | Ne pas répéter avant audit des données brutes. |
| Paramètre λ/stabilité | Étapes 1 et ablations associées dans dépôt | Sélection indépendante, transfert, dépendance message/image | Ne pas considérer λ=0,75 universel; séparer validation et test. |
| Compression/ECC/robustesse | résultats historiques et familles nouvelles | A0–A8 harmonisés, exact recovery et coût par message réussi | Vérifier d’abord le registre d’expériences déjà présentes. |
| Géométrie C-geo/F-geo | P4 E-geo post hoc; sorties C-geo partielles ouvertes prématurément | Aucune reprise autorisée sous protocole gelé | C-geo non relancé; F-geo non ouvert. Un nouveau protocole indépendant nécessiterait décision distincte et données neuves. |
| Sécurité cryptographique V1 | runners, données de mutation/rollback et compagnon d’évidence annoncé | Reproduction à partir du code/données, cas redémarrage et exigences d’état externe | Aucune conclusion absolue à partir de zéro échec observé. |
| Détectabilité réseau | jeux de flux locaux, références NonVPN, AUC rapportées | Features, capture, split, labels, unités indépendantes, IC et marqueurs trivials | Limiter toute conclusion au protocole et aux profils mesurés. |
| Stéganalyse image-only sous sélection conditionnelle | Aucun résultat quantitatif confirmé par l’inventaire | Dataset/split indépendant, politique cover-fixed versus message-conditioned | Lacune scientifique potentiellement bloquante si le manuscrit revendique une dissimulation globale. |

## 9. Registre initial des risques et plan priorisé

| Priorité | Risque | Critère de fermeture |
|---|---|---|
| P0 | Originalité de C1–C3 non établie face aux algorithmes de matching/affectation existants | Revue SOTA documentée par textes intégraux et différence précise, sans revendiquer Hall classique comme nouveauté. |
| P0 | Sécurité/discrétion globale surévaluée par l’invariance des pixels ou le chiffrement du record | Modèle de menace par observateur, séparation des couches, traitement des biais de sélection et langage strictement soutenu. |
| P0 — reporté en phase 5/6 | Commit d’exécution de certains lots historiques non enregistré | Les runs archivés doivent être reproduits sous une révision contrôlée avant que leurs résultats soient qualifiés d’indépendamment reproductibles. La matrice indique `not recorded`, au lieu de déduire le SHA du commit de rendu. |
| P1 — reporté en phase 6 | Couverture des affirmations numériques par une reproduction primaire | Les 32 tables révisées ont leurs chemins de données/protocoles ou la lacune documentée; recalculer les métriques retenues et relier chaque phrase aux cellules/dénominateurs. |
| P1 — reporté en phase 5/6 | Données externes et configuration effective de certains lots | Réconcilier manifestes d’acquisition, dataset/partition, versions logicielles et paramètres réellement utilisés avant revendication de reproduction. |
| P0 | État documentaire actuel peut mélanger versions et résultats de plusieurs protocoles | Figer chaque artefact éditorial et associer tous les chiffres à population/protocole/dénominateur. |
| P1 | Défauts potentiels dans cache, stabilité inconnue, saturation et dépendances | Tests ciblés de régression au commit de travail contrôlé; analyse de l’impact sur résultats. |
| P1 | R2.1, R3.2, R3.4, R3.9 et R3.10 insuffisamment étayées | Preuve mathématique, comparaison d’algorithmes et limites de sélection/synchronisation analysées. |
| P1 | Résultats de trafic AUC élevés mal interprétés | Audit reproductible des flux, split, features, contrôles négatifs et incertitude. |
| P2 | Quatre références R1 et références R3 inégalement pertinentes | Vérification DOI/titre/auteurs/éditeur et lecture intégrale lorsqu’accessible; inclusion ou exclusion justifiée individuellement. |
| P2 | Incohérences possibles entre manuscrit, S1/S2, réponse, lettre et diff | Compilation et contrôle croisé automatisé après gel scientifique. |
| P3 | Style, pagination, figures, libellés et lisibilité | Contrôle rédactionnel et visuel final, après stabilisation des affirmations. |

### Ordre de travail

1. **Phase 1 — GREEN :** inventaire, versions, hashes et chemins d’évidence établis; limites d’exécution historiques explicites.
2. **Phase 2 :** examiner les 19 réponses et changements dans l’article avec emplacements exacts; recalculer le statut de chaque commentaire.
3. **Phase 3–4 :** SOTA, originalité, vérification des quatre articles IEEE et références R3; preuve complète du critère d’intervalles et audit des autres formulations.
4. **Phase 5 :** audit code/dépendances et tests de régression; quantifier tout impact avant toute mise à jour des chiffres.
5. **Phase 6–7 :** reproduire les résultats existants retenus, analyser les ablations manquantes, sécurité et détectabilité; respecter strictement l’arrêt C-geo/F-geo.
6. **Phase 8–9 :** seulement après fermeture des verrous bloquants, modifier et reconstruire manuscrit, réponse, lettre, Highlights, S1, S2 et diff.
7. **Phase 10 :** trois contre-audits internes à perspectives distinctes; les présenter comme internes assistés par IA, non comme revues humaines externes.

## 10. Limites de cette phase

- Aucune nouvelle expérience, suite logicielle ou reproduction de chiffres n’a été exécutée dans cette phase. Les deux ZIP ont subi un contrôle d’intégrité CRC sans erreur.
- Les runs historiques ne disposent pas tous d’un commit d’exécution vérifiable. Les snapshots de juillet contiennent `NO_GIT_REPOSITORY`; le commit de génération d’une table ne remplace pas celui du run scientifique. Ces résultats sont marqués « données sauvegardées inspectées, reproduction indépendante non effectuée » dans la matrice.
- `tab_multi_corpus_recovery` reprend la table 1quater précédemment appelée `tab_step1quater_results`; les lignes affichées correspondent aux valeurs du rapport, mais le fichier source ancien a été retiré, donc son identité binaire historique n’est pas revendiquée.
- `tab_step2_endpoint_detection` est reliée au résumé de résultats, aux prédictions de test, aux métadonnées, au runner/analyseur et au protocole Étape 2. Le run commit n’est pas enregistré dans ses métadonnées; aucune nouvelle AUC n’a été calculée ici.
- Le contrôle initial des SHA de tableaux comparait à tort les blobs LF et les fichiers checkout Windows. Le script utilise maintenant `git cat-file --filters`; résultats : 21/21 manifestes, 23/23 liens d’entrée et 21/21 sorties concordants. Les 13 différences locales du paquet sont des fins de ligne seulement.
- Le crosswalk conceptuel historique `tab_security_scope.audit_provenance.json` avait une empreinte TeX périmée; la version livrée est toutefois incluse et hashée dans le paquet au commit `2b5071f`. Cette table ne porte pas de résultats numériques.
- Les deux audits PDF ont été lus, mais ne remplacent pas les 19 commentaires originaux verbatim ni les PDF/S1/S2 à contrôler à la phase 2.
- La vérification bibliographique complète et l’analyse de textes intégraux n’ont pas été effectuées.
- Le paquet de publication est maintenant présent sur GitHub au SHA `2b5071f`; l’audit scientifique reste gelé sur son parent `419a6a6`. La branche et le pointeur LFS ont été vérifiés par l’API; le SHA-256 LFS concorde avec l’archive locale. Le binaire distant n’a pas été téléchargé séparément.

**Décision phase 1 : GO vers la phase 2.** L’inventaire requis est complet et les artefacts sont figés par commit/hash. Les inconnues d’exécution historique et les contrôles scientifiques non réalisés sont transférés explicitement aux phases 5 et 6. Ce GO ne signifie ni résultats confirmés par reproduction indépendante ni manuscrit prêt à resoumettre.

## Complément de clôture — objets du manuscrit révisé

Le contrôle objet par objet au commit de paquet `2b5071f` confirme :

- **36/36 tableaux mappés** : 32 fragments externes et 4 tableaux intégrés directement au fichier article. Aucun tableau sans correspondance. Voir `reports/phase1_manuscript_table_map_2b5071f.csv`.
- **5 figures et 1 algorithme inventoriés** par étiquette et légende; toutes les ressources graphiques référencées sont présentes et dotées d’une empreinte SHA-256. Voir `reports/phase1_figure_algorithm_inventory_2b5071f.csv`.
- **0 objet non mappé, 0 ressource graphique manquante**; les fichiers du paquet ont une intégrité exacte ou équivalente après normalisation des fins de ligne.

La phase 1 est **GREEN pour l’inventaire complet, le gel des références et la traçabilité des artefacts éditoriaux**. Ce verdict ne signifie pas que les résultats sont reproduits : les commits d’exécution historiques manquants sont signalés dans la matrice et restent à traiter en phases 5–6. Aucune expérience, suite logicielle ni reproduction de résultats n’a été lancée pour cette clôture. Le contrôle CRC des ZIP vérifie l’intégrité des archives, pas le code scientifique.

**Décision : GO vers la phase 2.** Le gel scientifique demeure `419a6a6`; le commit `2b5071f` sert à vérifier l’intégrité du dossier de révision. Les inconnues recensées restent explicitement ouvertes dans leurs phases respectives.
