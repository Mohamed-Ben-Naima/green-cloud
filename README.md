# Green Cloud, Projet 1

| Dossier | Contenu |
|---|---|
| `00_Enonce\` | Cahier des charges (PDF), non publié sur GitHub |
| `S1_Application_Architectures\` | Rendu S1, schémas A et B, visuels V01 à V10 |
| `S2_Dimensionnement_Estimation\` | `S2_Rendu_GreenCloud` (v1.0, 19/11/2026, contient des erreurs corrigées depuis) et **`S2_Rendu_GreenCloud_v1.1`** (corrigé) ; `Visuels\` = v1.0, `Visuels_v1.1\` = corrigés |
| `S3_Revue_Croisee\` | Rendu S3 (corrections retenues), grille vierge pour l'équipe relectrice, visuels X01 à X04. Section 6 à remplir en séance |
| `S4_Presentation\` | Fiche de synthèse (1 page), `Sources_diapos\` (copie des 12 diapos et notes orales), visuels |
| `Donnees\` | `GreenCloud_Modele.xlsx` (formules, v1.1), prix AWS gelés, résultats v1.1, copie figée v1.0, registre S3 |
| `_tools\` | Scripts (hypothèses, modèle, visuels, rendus Word) |
| `_archives\` | Versions d'avant la vérification du 02/12/2026, non publiées sur GitHub |

Diaporama : https://claude.ai/artifact/2nffrTD3QQBNdCecFTUTjS (privé, à partager depuis son menu Partager ; export PPTX ou PDF depuis la page).

## Chiffres (modèle v1.1, Paris, à la demande)

| Variante | € / mois | kgCO2e / an |
|---|---|---|
| A (S1) | 621 | 48,4 |
| A optimisée | 334 | 10,0 à 42,8 |
| A optimisée + G1, G2, G4 | 306 | 9,7 à 42,5 |
| B | 371 | 12,4 |
| B + G1 à G5 | 297 | 8,3 |

Les fourchettes viennent de la part de serveur imputée aux machines burstable (20 % ou 100 % de leurs vCPU).
Recommandation : dimensionner A, puis migrer vers B avec ses cinq pratiques après un test de charge.

Reste à faire par l'équipe : choisir la version S2 à remettre, remplir la section 6 du rendu S3, valider l'auto-évaluation, répéter la soutenance.
