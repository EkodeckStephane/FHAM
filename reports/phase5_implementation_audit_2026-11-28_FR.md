# Phase 5 — Audit de l’implémentation et des dépendances

Date de l’audit : 28 novembre 2026  
Périmètre : implémentation FHAM, méthodes comparatives, affectation, sérialisation auxiliaire, contrats d’entrée et dépendances déclarées.

## Verdict

**GREEN pour la Phase 5 — audit d’implémentation réussi dans l’environnement effectivement disponible.** Les tests, validations de parsing et contrôles de dépendances passent. Ce verdict porte sur l’implémentation; il ne prétend ni reproduire les expériences historiques sous leur environnement archivé ni établir une preuve cryptographique. Les changements décrits ici sont présents dans l’arbre de travail; ils ne sont pas encore enregistrés dans un commit.

## Défauts et traitements

| ID | Fichier(s) | Constat | Correction/preuve | Impact établi |
|---|---|---|---|---|
| CODE-01 | `src/fham/methods.py`, `abdulsattar.py`, `wysawis.py` | Une instance réutilisée pouvait conserver le codebook d’une image précédente de même taille; les changements en place d’une image n’étaient pas détectés. | Le codebook est relié à une copie de l’image source; une image différente ou modifiée déclenche sa reconstruction. Tests couvrant image nouvelle de même taille et mutation en place. | Le risque concernait les appels réutilisant une instance. Les essais archivés ayant construit le codebook pour le cover évalué ne sont pas établis comme affectés; aucun résultat archivé n’a été recalculé ici. |
| CODE-02 | `src/fham/methods.py` | Une position sans mesure de stabilité recevait implicitement un score parfait de 1.0. | La valeur par défaut est maintenant 0.0. Test d’équivalence entre stabilité omise et stabilité explicitement nulle. | Les cartes complètes et les configurations où le terme de stabilité est inactif ne changent pas. Les cas avec positions non mesurées deviennent conservateurs; aucun recalcul de résultats archivés n’a été nécessaire d’après les configurations inspectées. |
| CODE-03 | `src/fham/assignment.py` | Risque d’interpréter la baseline aléatoire comme un solveur exact. | Son comportement séquentiel est documenté; un test confirme qu’elle peut échouer sur une instance où un matching existe. | Interprétation et étiquette de baseline clarifiées; les résultats de l’algorithme optimal ne changent pas. |
| CODE-04 | `src/fham/methods.py`, Phase 4 | Le redimensionnement automatique à l’extraction pouvait masquer une désynchronisation; le décodage applique une saturation des octets. | L’extraction exige maintenant la forme exacte et signale la synchronisation manquante. L’audit de rejeu Phase 4 n’a trouvé aucun appel ayant activé le redimensionnement dans les 66 969 extractions archivées. Le comportement de saturation et ses impacts ont été audités dans `reports/phase4_saturation_resize_replay_2026-11-27_FR.md`. | Le changement de forme ne modifie pas les essais archivés rejoués puisque le chemin de redimensionnement n’y était pas activé. Les résultats de saturation restent décrits dans le rapport Phase 4. |
| CODE-05 | `requirements-lock.txt`, `requirements.txt`, `pyproject.toml` | `reedsolo` était absent du lock alors qu’il est utilisé par les essais; OpenCV était verrouillé mais pas déclaré parmi les dépendances du projet. | Ajout de `reedsolo==1.7.0` au lock; ajout de `opencv-python>=4.11` aux dépendances du projet et de `requirements.txt`. | Les dépendances directes utilisées par les protocoles sont désormais déclarées. Le lock annonce Python 3.13.5, alors que cette exécution de contrôle tourne sous Python 3.11; la reproduction exacte du lock reste à faire sous Python 3.13.5. |
| CODE-06 | `src/fham/assignment.py` | Entrées publiques insuffisamment validées pour le domaine des octets, les bornes, les multiplicités et les paramètres de stabilité. | Ajout de validations et de tests de contrats. La cohérence de l’affectation agrégée et dense est couverte par les tests existants; la comparaison exhaustive décrite en Phase 4 reste la preuve indépendante de référence pour le domaine borné. | Les entrées invalides sont rejetées plus tôt; les entrées valides couvertes conservent leurs résultats. |
| CODE-07 | `src/fham/channel.py` | Les enregistrements auxiliaires malformés pouvaient provoquer des erreurs bas niveau, accepter des tokens hors grille ou transmettre des formes invalides plus loin dans le décodage. | Validation des dimensions, de la grille, des doublons, des résidus, des longueurs et des enveloppes tronquées; tests de non-régression. | Les records valides sérialisés par l’implémentation restent compatibles avec les tests de round-trip. L’audit cryptographique complet V1 et les scénarios adversariaux relèvent de la Phase 7. |
| CODE-08 | `src/fham/v1.py` | Le record V1 validait l’encodage local de chaque slot, mais ne liait pas encore le nombre de slots placés au champ `placed_count` ni les tokens à la grille déclarée. | Le parseur vérifie désormais les dimensions et la taille de bloc; l’empaquetage et le décodage vérifient les slots, les bornes de token et le compte des positions placées. Deux tests négatifs couvrent token hors grille et compte incohérent. | Les fixtures V1 valides continuent de passer. Cette correction resserre l’acceptation des records incohérents; elle ne modifie pas les records conformes produits par les scripts examinés. |

## Vérifications exécutées

- `python -m pytest tests/test_fham.py tests/test_strict_components.py -q` : **36 passed** (avant le dernier correctif V1).
- `python -m pytest tests/test_v1_protocol.py -q` : **11 passed**.
- `python -m pytest -q` : **59 passed** après l’ensemble des correctifs.
- `python -m compileall -q src/fham` : terminé sans erreur.
- `python -m pip check` : aucune dépendance cassée.
- Runtime utilisé pour ces contrôles : Python 3.11.9, Windows 10 build 26200; dépendances directes installées : cryptography 49.0.0, OpenCV 5.0.0.93, NumPy 2.4.6, pandas 3.0.5, Pillow 12.3.0, reedsolo 1.7.0, SciPy 1.17.1, scikit-image 0.26.0, scikit-learn 1.9.0, PyYAML 6.0.3 et pytest 9.1.1.
- `git diff --check` : aucune erreur de whitespace; avertissements de conversion CRLF/LF signalés par Git.
- Le cache de pytest n’a pas pu écrire son index sous `.pytest_cache` (accès refusé); cela n’a pas affecté l’exécution ni le résultat des tests.

## Portée et suites distinctes

1. Le lock historique conserve la provenance déclarée des expériences antérieures. Sa différence avec l’environnement courant n’invalide pas les tests exécutés dans l’environnement actuel et ne justifie pas de remplacer rétrospectivement cette provenance.
2. Toute reproduction d’un résultat historique doit employer l’environnement associé à ce résultat ou documenter explicitement l’écart. Ce contrôle de provenance appartient aux phases de reproduction expérimentale.
3. L’audit scientifique et cryptographique approfondi de V1 reste à traiter en Phase 7; la Phase 5 a contrôlé les contrats de parsing/sérialisation et les chemins principaux des runners consultés, sans revendiquer de preuve de sécurité.

Les résultats expérimentaux et incidents archivés sont conservés; aucun résultat n’a été supprimé ou remplacé par les correctifs de code.
