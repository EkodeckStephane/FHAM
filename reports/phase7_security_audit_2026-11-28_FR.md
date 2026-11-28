# Phase 7 — Audit de sécurité et de dissimulation

Date : 28 novembre 2026  
Périmètre : code V1 et preuves archivées du commit de protocole `a4775ee`, analyse exploratoire de la sélection de covers et audits de détectabilité réseau.  
Verdict de phase : **GREEN pour l’audit et la caractérisation des risques dans le périmètre des artefacts disponibles**.  
Gate G7 : **ORANGE**. Les résultats établissent des propriétés conditionnelles du prototype et révèlent une détectabilité dans des configurations testées; ils ne fournissent ni preuve formelle ni évaluation de déploiement général.

## 1. Résumé du verdict

Les quatre couches sont distinguées : l’affectation FHAM construit une représentation à partir d’un cover de référence; le record auxiliaire transporte les informations nécessaires à la reconstruction; le protocole V1 authentifie et chiffre ce record; le transport réseau et la politique de sélection des covers déterminent des observations supplémentaires pour un adversaire.

Les essais sauvegardés confirment que le prototype V1 rejette les classes de mutations testées, lie le record à la session, à l’époque, aux paramètres et au catalogue attendus, et conserve l’état de séquence lors des scénarios de redémarrage simulés avec une époque monotone externe. Ces résultats sont des essais finis de l’implémentation, pas une preuve cryptographique ou une garantie de déploiement.

Deux risques empiriques de dissimulation sont établis dans les périmètres étudiés : le profil TLS testé est fortement séparable d’un corpus de trafic TLS capturé non apparié (AUC moyenne maximale 0,976 avec les séquences de tailles de records); la règle « premier cover faisable » rééquilibre les identités des covers dans le catalogue D-b et une classification ID-only obtient une AUC groupée de 0,562 [IC bootstrap 95 % : 0,544–0,579] face au témoin de choix équitable dans les mêmes paires. Ces deux observations sont spécifiques aux corpus et protocoles décrits. Elles ne démontrent pas la détectabilité universelle d’une image FHAM ni celle d’un transport correctement apparié à une application hôte.

## 2. Modèle de menace et conclusions permises

| Adversaire | Connaissances et capacité évaluées | Preuve observée | Conclusion permise | Limite principale |
|---|---|---|---|---|
| Observateur des images / de la galerie | Possède le catalogue D-b et peut retrouver l’ID d’un cover reçu; compare le choix réel au choix équitable dans la même paire. | Audit post hoc sur 4 373 contenus distincts et 8 746 choix de segment; AUC groupée 0,562, IC bootstrap par contenu [0,544; 0,579]. | La politique testée laisse un signal d’identité de catalogue mesurable dans cette cohorte. | Classifieur ID-only volontairement étroit; galerie fixe de 100 images, paires D-msg/D-b; aucune stéganalyse générale par pixels, ni image de provenance inconnue. |
| Observateur du record auxiliaire | Lit, modifie, tronque, rejoue ou reordonne le record et les offres observables. | 18 classes V1 × 1 000 mutations : 0 acceptation; 58 880 mutations mono-bit : 0 acceptation; intégrité I1 : 20 000/20 000 altérations rejetées. | Les contrôles testés ont rejeté les mutations dans l’implémentation et les fixtures retenues. | L’échantillonnage fini n’est pas une preuve de sécurité; le record est protégé par AEAD et son contenu dépend des clés. |
| Adversaire réseau passif | Observe les tailles directionnelles de records TLS; corpus de référence ISCXVPN2016 NonVPN. | AUC moyenne : octets directionnels 0,701; nombres de records 0,799; premières 4 tailles 0,903; nombres + octets + 16 premières tailles 0,976. Contrôle HTTP apparié : séquences exactement identiques dans 80/80 paires. | Le profil FHAM testé est détectable face au trafic capturé non apparié; un contrôle dont les tailles sont construites pour correspondre supprime cette séparation de tailles dans l’expérience contrôlée. | Corpus daté, application locale, endpoint et framing spécifiques, captures groupées; pas de trafic mixte moderne, de timing complet ni de généralisation réseau. |
| Adversaire actif | Modifie frames, en-têtes, ciphertext, séquence, contexte, cover ou offre signée. | Résumé mutation V1 : 18 catégories, 18 000 essais, 0 acceptation; contrôles de signature, AEAD, contexte et rejeu. | Les contrôles correspondants fonctionnent dans les cas explicitement échantillonnés. | Pas de preuve formelle, fuzzing universel, modèle d’oracle ou revue indépendante du protocole. |
| Adversaire par rejeu / rollback | Rejoue une session ou restaure une ancienne base d’état. | 1 000 scénarios; aucune discontinuité après redémarrage et aucune acceptation d’un snapshot ancien lorsque l’époque monotone externe du test est conservée. | La protection fonctionne sous l’hypothèse de l’état d’époque externe non réversible. | SQLite seul ne résiste pas au rollback. Le fournisseur externe, sa persistance, son atomicité et sa disponibilité sont des exigences de déploiement non démontrées. |
| Adversaire connaissant l’identité à long terme compromise après session | Tente de déchiffrer un record capturé à partir de la clé d’identité divulguée ultérieurement. | Le test archivé indique que la divulgation de la clé d’identité ne déchiffre pas le record capturé; les clés de session viennent d’un échange X25519 éphémère signé et du transcript. | Le scénario précis testé est compatible avec la séparation entre identité et secret éphémère. | La propriété de forward secrecy n’a pas de preuve formelle; dépend de la génération, de l’usage unique et de l’effacement effectif des secrets éphémères. |

## 3. Audit cryptographique du code V1

Inspection de `src/fham/v1.py`, des tests V1 et des sorties d’essais :

- Les offres X25519 éphémères sont signées avec Ed25519 et liées aux identités émetteur/destinataire, au rôle, à l’identifiant de session et à l’époque. Le transcript lie les deux offres, le hash du catalogue, l’époque et les paramètres.
- HKDF-SHA256 dérive quatre clés distinctes, séparées par rôle et usage (AEAD et confirmation). Les confirmations de clés sont comparées en temps constant via `hmac.compare_digest`.
- AES-GCM authentifie le header externe et le contexte attendu (catalogue, époque et paramètres). Les longueurs de frames/records, les champs, les slots, la compression et les paramètres ont des bornes explicites.
- L’identifiant du catalogue et l’image canonique choisie sont vérifiés; I1 vérifie le digest de la reconstruction avant d’avancer la séquence de rejeu.
- `V1RecordSender` mémorise les nonces déjà utilisés uniquement dans l’instance Python. Une nouvelle instance réutilisant la même clé ne récupère pas ce registre; l’API ne force pas elle-même un nouveau secret de session. L’unicité des nonces sous une même clé doit donc être garantie par le cycle de vie de session du système appelant. L’usage aléatoire des nonces 96 bits et les essais ne remplacent pas cette exigence.
- `V1ReplayGuard` consulte un fournisseur d’époque monotone hors SQLite, comme le précise sa documentation. La lecture de l’époque et la transaction SQLite ne forment pas une opération atomique avec le service externe; le déploiement doit définir une synchronisation fiable lors des rotations d’époque et des accès concurrents.
- Le code ne prétend pas garantir l’effacement physique des clés en mémoire Python. La provision, la rotation/révocation des identités, la récupération après panne, la gestion de l’époque externe et le stockage sûr des clés restent hors de la preuve expérimentale.

Les tests locaux ciblés ont été exécutés : `python -m pytest -p no:cacheprovider tests/test_v1_protocol.py -q` — **11 passés**. Ce résultat vérifie ces tests présents, non toutes les configurations ni la sécurité formelle du protocole.

## 4. Détectabilité des images et sélection conditionnelle

Pour un cover fixé indépendamment du message, l’affectation ne change pas les pixels : cette invariance est une propriété de construction. Elle ne suffit pas à conclure à l’indétectabilité du système, puisque le cover effectivement transmis peut être sélectionné selon la faisabilité du message.

L’audit post hoc reconstitue la règle archivée : une paire ordonnée est préassignée, puis le premier cover faisable est retenu. Dans les données D-msg/D-b, le taux de sélection du premier endpoint est de 89,87 % sur les contenus distincts pondérés également (TV par rapport au choix équitable dans chaque paire : 0,1011; test de randomisation apparié p = 0,00010, correction de Holm p = 0,00050). Les quatre familles montrent également un écart au choix équitable. Le classifieur indépendant de l’identité du catalogue, avec partition par contenu, a obtenu sur l’ensemble AUC 0,5616 (IC bootstrap en grappes 95 % : 0,5442–0,5790; exactitude équilibrée 0,5412).

Ces analyses sont post hoc, limitées à une galerie fixe et à une cohorte de messages déjà produite. L’unité de partitionnement/bootstrapping est le contenu source; les contenus distincts des familles naturelle et répétée sont peu nombreux. Les résultats démontrent un biais de la politique dans ce cadre précis, mais pas que l’image révèle le message, ni qu’un détecteur général peut identifier FHAM dans une galerie ouverte. Ils invalident toutefois toute formulation globale du type « les images sont indétectables parce que leurs pixels sont inchangés » lorsque la sélection de cover dépend du message.

L’intervalle de bootstrap initial pour la distance TV à haute dimension a été retiré : le protocole d’amendement documente son biais positif et conserve les fichiers initiaux pour la traçabilité. Le rapport ne cite que le point TV et le test de randomisation; l’intervalle est rapporté pour la mesure scalaire du taux de choix du premier endpoint.

## 5. Détectabilité du transport

Les mesures de transport disponibles établissent trois portées différentes :

1. **TCP brut :** la trame applicative et son marqueur sont observables, comme prévu par le contrôle positif.
2. **TLS et contrôle de taille apparié :** 80 échanges FHAM et 80 contrôles HTTP avaient exactement les mêmes tailles de records directionnelles dans 80/80 paires. Cela établit seulement l’équivalence de cette feature dans cette construction contrôlée; le volume total révèle encore la condition de longueur.
3. **Comparaison à du TLS capturé non apparié :** le détecteur groupé atteint AUC 0,976 avec comptes, totaux et premières tailles de records. L’échange FHAM mesuré est donc détectable contre ce corpus précis. Celui-ci provient d’ISCXVPN2016, comporte des captures d’applications enregistrées séparément et n’est pas un échantillon représentatif d’un réseau moderne mélangé.

Le résultat de transport doit être attribué au profil complet (framing applicatif, échanges, endpoint/TLS et séquences de records), pas à l’affectation FHAM seule. Le pilote ne prouve pas que le trafic est indétectable lorsqu’il est apparié, ni que toutes les configurations FHAM sont détectables.

## 6. Matrice d’affirmations et de preuves

| Affirmation | Hypothèses | Preuve | Limite | Conclusion autorisée |
|---|---|---|---|---|
| Le record V1 est confidentiel et authentifié pour les contextes testés. | Clés secrètes correctes; AES-GCM et échange de clés de la bibliothèque; contexte attendu fourni correctement. | Implémentation; tests V1; mutations, sweep de bits et intégrité archivés. | Prototype spécifique; aucune preuve de protocole ni analyse de canal auxiliaire. | Le prototype applique une protection AEAD et les mutations testées sont rejetées. |
| L’anti-rejeu/rollback fonctionne. | Séquence monotone persistée et fournisseur d’époque externe réellement monotone et fiable. | 1 000 essais, y compris redémarrage et snapshot restauré avec époque de test préservée. | SQLite seul est réversible; absence de service matériel/externe en production. | Protection observée sous l’hypothèse explicite d’époque externe. |
| Cover inchangé implique absence de modification pixel. | Même cover canonique fourni à l’émetteur et au récepteur. | Construction et hash canonique. | Ne couvre pas la distribution induite par le choix du cover. | Les pixels de la référence fixée ne sont pas modifiés par l’affectation. |
| La politique de sélection ne biaise pas les covers. | Choix équitable au sein des paires et galerie/cohorte étudiées. | Contredit par audit de choix/ID sur D-msg et D-b. | Pas d’inférence hors cohorte/galerie; audits exploratoires post hoc. | La politique présente un biais de sélection mesurable dans les données étudiées. |
| Le profil TLS testé se confond avec le trafic ordinaire. | Les distributions de records et autres observations sont comparables. | AUC 0,976 contre TLS capturé non apparié; appariement exact seulement dans un témoin construit. | Aucune généralisation au réseau moderne; timing/fingerprint non évalués par ce détecteur. | Le profil évalué est détectable contre le corpus de référence retenu. |

## 7. Artefacts et traçabilité

- Implémentation : `src/fham/v1.py`.
- Tests : `tests/test_v1_protocol.py`.
- Protocole et résultats de sécurité V1 : `protocols/FHAM_etape_2_addendum_gel_2026-11-21.md`, `results/step2/security/security_summary.json` et fichiers CSV associés.
- Détectabilité par identité de catalogue : `protocols/phase7_catalogue_identity_classifier_2026-11-28.md`, `scripts/audit_phase7_catalogue_identity_classifier.py`, `results/phase7_security/catalogue_identity_classifier_summary.json` et CSV.
- Sélection : `protocols/phase7_cover_selection_leakage_2026-11-28.md`, amendement du même jour, script et sorties `results/phase7_security/cover_selection_leakage_*`.
- Transport : `reports/traffic_transport_pilot.md`, `reports/matched_tls_control_pilot.md`, `reports/nonvpn_tls_detectability.md` et leurs scripts/résultats correspondants.

## 8. Défauts résiduels et priorités

| Priorité | Point restant | Effet sur la conclusion | Traitement requis |
|---|---|---|---|
| P0 rédaction | Mettre à jour l’article, la réponse reviewers et S1 pour remplacer toute généralisation d’indétectabilité par les résultats et limites de sélection/transport constatés. | Une version actuelle qui omettrait les nouvelles analyses serait incomplète au regard de R2.2/R3.4. | Phase 8; utiliser exactement les dénominateurs et le caractère post hoc indiqués ici. |
| P1 sécurité | Définir un mécanisme de production pour la persistance monotone et son atomicité avec l’état de session. | Le rollback dépend d’une hypothèse externe non réalisée par SQLite. | À faire avant toute revendication de déploiement; décrire comme hypothèse dans l’article. |
| P1 sécurité | Garantir l’unicité des nonces et l’usage de clés/session uniques au travers des redémarrages d’émetteur. | Le set de nonces est seulement en mémoire de l’instance. | Renforcer le contrat d’API/provisionnement et ajouter des tests de cycle de vie avant un déploiement. |
| P1 dissimulation | Évaluer une politique de sélection corrigée sur un catalogue et des messages indépendants, avec protocole confirmatoire préenregistré. | L’analyse actuelle est post hoc et propre à D-b/D-msg. | Nouvelle étude distincte; aucun résultat de ce type n’est revendiqué ici. |
| P1 réseau | Réévaluer sur trafic moderne mélangé et inclure les observations complètes de session si une revendication de dissimulation réseau est souhaitée. | Le corpus ISCXVPN2016 et le détecteur par tailles ont une portée restreinte. | Nouvelle collecte/protocole indépendant. |
| P2 cryptographie | Évaluation indépendante du protocole, analyse formelle et vérification des hypothèses de gestion des clés. | Les essais empiriques ne prouvent pas la sécurité cryptographique globale. | Exigible pour des revendications fortes ou un déploiement; pas nécessaire pour décrire honnêtement le prototype expérimental. |

## 9. Statut des gates

| Gate | Statut à l’issue de la phase 7 | Motif |
|---|---|---|
| G7 — Sécurité | **ORANGE** | Les mécanismes et limites sont audités, les essais et risques de sélection/transport sont documentés, mais aucune preuve formelle, aucun déploiement de gestion d’époque, aucune évaluation réseau moderne et aucune généralisation image-only ne sont disponibles. |
| G9 — Intégrité scientifique | **GREEN dans le périmètre audité** | Les résultats négatifs de détection réseau et le biais de sélection sont conservés; les analyses exploratoires sont étiquetées post hoc; le bootstrap TV invalide est écarté comme intervalle et préservé pour traçabilité. |
| G10 — Cohérence globale | **ORANGE jusqu’à la phase 8** | Le manuscrit existant précède l’intégration de ces nouveaux résultats d’audit; les documents de soumission doivent être synchronisés avant clôture éditoriale. |

## Décision de phase

**Phase 7 GREEN comme audit de sécurité et de dissimulation** : les composants, menaces, sorties, résultats négatifs et limites disponibles ont été examinés et reliés aux artefacts; les essais ciblés du protocole passent. Ce vert ne signifie pas que FHAM est « sûr » ou « indétectable ». **Gate G7 reste ORANGE** et l’article ne doit pas être soumis avant intégration des constats matériels et synchronisation des documents en phase 8.
