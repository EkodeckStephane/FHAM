# Lecture critique — `mfcs07matching.pdf`

**Fichier lu :** `C:\Users\User\Downloads\Documents\mfcs07matching.pdf`  
**Étendue :** les 12 pages, texte et références compris.  
**Titre :** *Dynamic Matchings in Convex Bipartite Graphs*  
**Auteurs :** Gerth Stølting Brodal, Loukas Georgiadis, Kristoffer Arnsfelt Hansen et Irit Katriel.

## Objet et résultats du PDF

Le papier traite du maintien dynamique d’un matching de cardinalité maximale dans un graphe biparti convexe. Un graphe est convexe dans son modèle si l’on peut ordonner les sommets d’un côté de telle sorte que les voisins de chaque sommet de l’autre côté forment un intervalle. Les auteurs exploitent cette représentation par intervalles pour stocker le graphe avec ses bornes, sans énumérer toutes les arêtes.

Leur contribution propre est une structure de données dynamique : mises à jour d’insertion/suppression en temps amorti `O(log² |X|)`, requête d’état d’un sommet en temps constant et bornes spécifiques pour retrouver le partenaire d’un sommet apparié. Le papier ne propose pas le problème d’affectation FHAM et n’optimise pas la somme des déplacements `|a-b|`.

Le papier rappelle des antériorités pour le matching **statique** dans les graphes bipartis convexes : Glover, Lipski–Preparata et un algorithme linéaire de Steiner–Yeomans. Ce dernier est cité comme travail antérieur, pas présenté comme la contribution des quatre auteurs de ce PDF. Le PDF lui-même n’est donc pas l’algorithme linéaire statique.

## Correspondance avec la faisabilité FHAM

En développant chaque occurrence de symbole en un sommet de demande et chaque position de cover en un sommet de capacité un, le graphe FHAM relie une demande de valeur `a` aux positions dont le hash `b` vérifie `|a-b| ≤ B`. En ordonnant les positions par leur valeur de hash, les voisins de chaque demande forment un intervalle. Le graphe développé est donc un graphe biparti convexe dans le sens employé par le PDF.

Conséquence : la **décision de faisabilité** FHAM s’inscrit dans une famille de problèmes de matching déjà étudiée. Hall et un solveur générique ne peuvent, à eux seuls, établir une contribution algorithmique originale. L’existence de matching statique linéaire mentionnée dans le PDF doit être intégrée à l’analyse de l’ingénierie de faisabilité.

La transposition de ses bornes à l’implémentation FHAM doit toutefois être démontrée. FHAM regroupe les occurrences par 256 valeurs et utilise des capacités entières; la taille du côté « positions du cover » peut être bien plus grande que l’alphabet. Le papier n’établit pas directement la complexité d’un algorithme linéaire sur ce graphe capacitaire agrégé.

## Ce que ce papier n’établit pas sur FHAM

- Il ne donne pas la condition capacitaire FHAM formulée avec les demandes `d_a`, les capacités `c_b` et les intervalles élargis par `B`.
- Il ne démontre pas que la vérification de Hall par tous les intervalles `[u,v]` est nouvelle ou équivalente à une caractérisation connue particulière.
- Il ne traite pas l’affectation de coût minimum `Σ |a-b|`, les résidus transmis, ni la reconstruction du message.
- Il ne réfute donc pas à lui seul l’originalité de la formulation et de l’optimisation FHAM; il rend en revanche obligatoire une comparaison formelle de la faisabilité avec le matching biparti convexe statique et ses variantes capacitaires.

## Décision provisoire pour l’audit de nouveauté

**Pertinence : forte pour la faisabilité et le coût algorithmique; indirecte pour le coût L1 et l’architecture de communication.** La formulation FHAM peut rester originale dans son domaine d’application ou dans la combinaison précise de ses contraintes et de son objectif, mais cette originalité n’est pas établie par le présent PDF. La phase 3 doit retrouver et lire les sources primaires citées pour les algorithmes statiques, puis comparer les modèles, garanties et coûts. La phase 4 doit prouver la caractérisation d’intervalles capacitaire. La phase 5/6 doit comparer réellement les implémentations spécialisées, le flot agrégé et l’affectation de coût minimum sur des cas communs.

**Correction de l’alerte précédente :** l’expression « algorithmes spécialisés pour le matching dans ces graphes, dont un algorithme linéaire » décrivait une antériorité rapportée dans la littérature citée par ce PDF. Elle ne décrivait pas l’algorithme dynamique proposé par Brodal et ses coauteurs. Le risque de chevauchement sur la faisabilité demeure; le PDF ne constitue pas une preuve que le cœur de l’optimisation FHAM est déjà connu.
