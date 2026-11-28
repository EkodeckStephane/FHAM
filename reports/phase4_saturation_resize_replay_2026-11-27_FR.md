# Phase 4 — Vérification finale du clipping et du redimensionnement

**Date :** 27 novembre 2026  
**Verdict Phase 4 : GREEN** pour la consolidation mathématique auditée et les deux vérifications résiduelles clôturées ici.  
**Périmètre :** effet de la saturation au décodage et déclenchement du redimensionnement automatique dans les essais de récupération archivés.

## Méthode

Le rejeu utilise les images contrôlées, de stress et externes enregistrées dans les manifestes, les scripts d’attaque d’origine, les mêmes graines, les mêmes méthodes d’affectation et les mêmes configurations. Pour chaque symbole, le script conserve la somme entière avant saturation, compte les valeurs inférieures à 0 et supérieures à 255, puis compare la justesse avant/après clipping. Il compare également les métriques recalculées avec les valeurs archivées.

Le test couvre les essais classiques, les transformations étendues, l’ECC par répétition, le balayage de lambda, le transfert sur images de stress et la validation stratifiée BOSSBase/BOWS2/COCO. Les essais dont l’affectation échoue ne produisent pas d’extraction et sont exclus du compte des décodages.

Script : `scripts/audit_archived_saturation_resize.py`  
Sorties ligne à ligne : `results/phase4_saturation_resize_audit/`  
Commande complète : `python scripts/audit_archived_saturation_resize.py`  
La validation stratifiée a été exécutée séparément avec `--stratified-only`; les autres analyses ont été rejouées avec les options `--lambda-only` et `--lambda-transfer-only`.

## Résultats du rejeu

| Archive | Métriques archivées rejouées | Décodages vérifiés | Symboles saturés | Essais avec changement de justesse | Variation nette de symboles corrects |
|---|---:|---:|---:|---:|---:|
| Robustesse classique | 280/280 | 28 000 | 24 | 0 | 0 |
| Transformations étendues | 1 480/1 480 | 148 000 | 123 | 0 | 0 |
| Répétition ECC | 16 169/16 169 | 1 815 960 | 4 052 | 31 | −33 |
| Balayage lambda | 200/200 agrégats | 60 000 | 157 | 0 | 0 |
| Transfert lambda | 480/480 essais affectés | 55 680 | 170 | 0 | 0 |
| Robustesse stratifiée | 47 960/47 960 | 4 796 000 | 3 119 | 0 | 0 |
| **Total** | **66 569 lignes/agrégats** | **6 903 640** | **7 645** | **31** | **−33** |

Les 15 lignes de l’archive de transfert lambda restantes correspondent à des affectations déclarées impossibles; elles ne contiennent donc aucun décodage à rejouer. Les images externes des trois corpus stratifiés étaient disponibles et aucun fichier de la sélection archivée n’a manqué.

Le clipping modifie l’exactitude uniquement dans l’expérience ECC : 33 caractères source supplémentaires sont erronés dans le bilan cumulé de 31 essais. Le nombre d’essais de récupération exacte passe de 2 159 sans clipping à 2 158 avec clipping, soit une seule décision d’exactitude sur 16 169 essais. Les résultats publiés ont été produits avec le clipping effectivement implémenté; leurs métriques rejouées correspondent exactement aux archives. Cette différence mesurée ne change pas les conclusions de l’étude ECC.

## Redimensionnement automatique

Le redimensionnement interne de `BaseMethod.extract` a été confronté aux dimensions de chaque image attaquée dans les 66 969 appels d’extraction rejoués : **0 changement de dimensions détecté et 0 appel au chemin de redimensionnement automatique**.

Les fonctions des essais concernés rendent toutes des matrices de dimensions d’origine : JPEG et filtres conservent la grille; rotations utilisent une sortie de taille `(width, height)`; les attaques de redimensionnement et de recadrage restaurent explicitement la taille initiale; les parcours P1/P2/P3 fixent également leur sortie à la forme du cover de référence. Le redimensionnement de secours dans l’extracteur n’a donc pas contribué aux résultats archivés examinés.

## Conclusion de phase

Les équations d’affectation, de faisabilité intervallaire, de déficit, de coût L1, d’extraction et de synchronisation vérifiées dans le rapport mathématique sont cohérentes avec leurs hypothèses déclarées. Les valeurs archivées sont confirmées par rejeu pour l’ensemble des séries ci-dessus. La saturation produit un effet mesuré, rare et localisé à l’ECC; elle est maintenant explicitée dans le modèle de décodage. Le chemin de redimensionnement automatique n’est pas utilisé dans ces essais.

**Phase 4 : GREEN.** Ce verdict clôt la consolidation mathématique et ces vérifications des résultats archivés. Il ne vaut pas verdict global de resoumission : l’audit logiciel plus large de la phase 5, l’audit de sécurité et les autres gates demeurent distincts.
