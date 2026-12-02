# Swipe 2027

Les propositions des candidats à la présidentielle 2027, une par une, façon appli de rencontre : critiques sourcées, coût, votes à l'Assemblée, condamnations, chat IA.

- `site/` : l'application (site + fonctions IA Vercel + schéma Supabase). Le déploiement est expliqué dans `site/README.md`.
- `data/` : les données sources (programmes, fiches sourcées, scrutins de l'Assemblée, condamnations).
- `CONCEPT.md` : l'idée de départ.
- `ROADMAP_MAXIME.md` : les notes de Maxime sur la suite (à discuter).

Reconstruire le site après une modification des données : `cd site && python3 build.py`.

## Bêta : suivi des retours

Bêta lancée le 1er décembre 2026 (notes de lecteurs, forum, campagne à jour). On note ici chaque retour, avec sa date, ce qui a été fait et le commit, pour suivre directement sur git.

Statuts : 🔴 à faire · 🟡 en cours / à vérifier · 🟢 fait.

### À faire

| Date | Quoi | Statut |
|---|---|---|
| 2026-12-02 | Vercel ne semble plus déployer : le site en ligne n'affiche pas les commits depuis le 1er décembre (sondage Cluster17, forum, liste des candidats). Regarder l'onglet *Deployments* (blocage « Git author » du plan gratuit ? sinon *Promote to Production*). | 🔴 |
| 2026-12-01 | Lancer `site/supabase/migration-006.sql` dans Supabase : sans ça, le forum et les notes de lecteurs restent vides et publier échoue. | 🔴 |
| 2026-12-01 | Optionnel : variable `LLM_MODERATION` sur Vercel (modèle de la relecture automatique du forum). | 🔴 |
| fin nov. 2026 | 42 fiches de mesures restent à refaire (recherche interrompue par le quota). | 🔴 |

### Retours et corrections

| Date | Retour | Ce qui a été fait | Commit | Statut |
|---|---|---|---|---|
| 2026-12-02 | « Je comprends pas à quoi correspond le chiffre à droite ni la barre » (Explorer → Candidats) | Phrase d'explication au-dessus de la liste (nombre de mesures recensées, barre comparée au plus fourni, ce n'est pas un classement) et « 988 mesures » sur chaque ligne | 6abcdde | 🟢 |
| 2026-12-02 | Sur ordi, avec les noms masqués, le chat à droite affichait le candidat | Le panneau est caché tant que la carte n'est pas révélée ; poser une question révèle la carte | e61a2c6 | 🟢 |
| 2026-12-02 | Onboarding : besoin de tutos / de bulles qui montrent où aller | Visite guidée en 7 bulles (Swipe, Explorer, question, forum, profil, Infos), une fois pour tout le monde, relançable depuis Infos ; conseils la première fois sur Swipe, Explorer, parcours, mesure et forum | f629d07, 1e8f70a, f65679f | 🟢 (à vérifier en ligne) |
| 2026-12-02 | `/onboarding` ne marchait pas | La visite est passée directement dans la version de base ; `/onboarding` renvoie vers l'accueil. Cause probable : déploiement Vercel (voir « À faire ») | 1e8f70a | 🟢 |

Pour ajouter un retour : une ligne dans « Retours et corrections » avec la date, le retour tel qu'il a été dit, puis ce qui a été fait et le commit une fois corrigé.
