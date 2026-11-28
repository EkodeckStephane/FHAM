# Audit bibliographique de la revision

Date : 24 novembre 2026
Source : `FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/02_REVISION_SOURCE/FHAM_SPIC_article.tex`

Le manuscrit courant contient 30 references : 28 avec DOI et deux sans DOI. La compilation de l'article ne signale aucune citation non resolue. Cette verification confirme la coherence des cles de citation, mais ne confirme pas les metadonnees de chaque source ni son adequation a l'enonce cite.

## Verification Semantic Scholar

La cle fournie par l'auteur a ete utilisee pour une requete batch de 32 DOI, rassemblee avant le nettoyage bibliographique. Semantic Scholar a retourne HTTP 429 et aucune notice bibliographique. Les requetes batch anterieures avaient aussi retourne HTTP 429. Aucun autre appel n'a ete effectue apres ce retour. La cle n'est conservee ni dans ce rapport ni dans l'archive de reponse.

La bibliographie actuelle conserve 28 references avec DOI ; quatre notices du lot precedent ont ete retirees lors du nettoyage du perimetre. Les deux references sans DOI n'etaient pas dans le lot. La verification Semantic Scholar de toutes les references courantes reste donc incomplete.

## Pertinence des articles proposes par le reviewer 1

L'article sur la distribution de charge utile entre plusieurs images est cite comme travail adjacent sur la steganographie multi-image et distingue de l'affectation FHAM dans une image fixe. Les deux articles sur le watermarking par capture d'ecran et l'article sur la detection de deepfakes video traitent de taches et de modeles de signal differents ; ils ne sont pas cites comme preuves concernant FHAM.

## Travail bibliographique restant

Confirmer auteurs, titres, revue, annee et DOI des 30 notices aupres des pages editeur ou du registre DOI, puis verifier que chaque source appuie effectivement l'enonce associe. Rechercher par titre et auteur les deux notices sans DOI. Remplacer ce statut apres cette verification source par source.
Nouvelle tentative : une requete batch portant sur les 28 DOI de la bibliographie actuelle a ete envoyee apres une attente de deux secondes. Semantic Scholar a encore retourne HTTP 429, sans notice bibliographique. Le fichier `references/semantic_scholar_current_batch_2026-11-24.json` conserve cette reponse et la liste des DOI, sans la cle API.