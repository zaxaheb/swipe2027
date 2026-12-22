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
| 2026-12-07 | Les Écologistes votent du 10 au 13 décembre sur l'accord avec LFI : mettre à jour la candidature de Marine Tondelier selon le résultat. Fait le 22 déc. : accord approuvé à 67 %, Tondelier retirée. | 🟢 |
| 2026-12-02 | Vérifier que Vercel déploie bien. Vérifié le 8 déc. dans l'onglet Deployments : chaque commit de `main` passe en production (4212de9 « Ready », Production). Fausse alerte de ma part. | 🟢 |
| 2026-12-01 | Lancer `site/supabase/migration-006.sql` dans Supabase. Vérifié le 8 déc. : l'API du forum en ligne répond (`/api/notes?forum=1`), la migration est passée. | 🟢 |
| 2026-12-01 | Optionnel : variable `LLM_MODERATION` sur Vercel (modèle de la relecture automatique du forum). | 🔴 |
| fin nov. 2026 | 42 fiches de mesures restent à refaire (recherche interrompue par le quota). | 🔴 |
| 2026-12-02 | Refaire les 15 fiches mises de côté (`orphelines_2026-12-02.json`) pour les mesures qui portent maintenant ces identifiants, ou les rattacher si la mesure revient. Les réponses déjà données par des utilisateurs à ces 22 identifiants restent rattachées au nouveau texte. | 🔴 |

### Retours et corrections

| Date | Retour | Ce qui a été fait | Commit | Statut |
|---|---|---|---|---|
| 2026-12-02 | « Je comprends pas à quoi correspond le chiffre à droite ni la barre » (Explorer → Candidats) | Phrase d'explication au-dessus de la liste (nombre de mesures recensées, barre comparée au plus fourni, ce n'est pas un classement) et « 988 mesures » sur chaque ligne | 6abcdde | 🟢 |
| 2026-12-02 | Sur ordi, avec les noms masqués, le chat à droite affichait le candidat | Le panneau est caché tant que la carte n'est pas révélée ; poser une question révèle la carte | e61a2c6 | 🟢 |
| 2026-12-02 | Onboarding : besoin de tutos / de bulles qui montrent où aller | Visite guidée en 7 bulles (Swipe, Explorer, question, forum, profil, Infos), une fois pour tout le monde, relançable depuis Infos ; conseils la première fois sur Swipe, Explorer, parcours, mesure et forum | f629d07, 1e8f70a, f65679f | 🟢 (à vérifier en ligne) |
| 2026-12-02 | `/onboarding` ne marchait pas | La visite est passée directement dans la version de base ; `/onboarding` renvoie vers l'accueil. Cause probable : déploiement Vercel (voir « À faire ») | 1e8f70a | 🟢 |
| 2026-12-02 | Remarque : « Villepin est jamais masqué » (noms masqués) | Le masquage ne cachait que « de Villepin » : « Villepin » seul l'est aussi maintenant (idem pour les autres noms à particule) | 1a44d00 | 🟢 |
| 2026-12-02 | Remarque : « Titre incohérent » sur Lisnard, « Revenir sur l'accord franco-algérien de 1968 » | Cause : le 26 nov., la reprise des programmes mot pour mot a renuméroté des mesures ; 22 anciens identifiants pointaient vers un autre texte que leur fiche et leur classement. Fiches déplacées vers la bonne mesure (5) ou mises de côté (15, dans `data/fiches_brouillons/orphelines_2026-12-02.json`), 22 mesures reclassées. Script : `data/programme/correctif_ids_2026_12_02.py` | 1a44d00 | 🟢 |
| 2026-12-02 | Remarque : « Incohérence du texte descriptif et du reste de la page (immigration ou énergie ?) » sur Tondelier, « Garantir les droits fondamentaux des personnes exilées » | Même cause : la fiche était celle de la sortie du nucléaire. Fiche retirée, mesure reclassée en Immigration | 1a44d00 | 🟢 |
| 2026-12-07 | Mise à jour de la campagne (« y a des news ») | Karim Bouamrane retiré (3 déc., soutient Glucksmann) ; Fabien Roussel : 2 nouvelles mesures annoncées à Avion le 6 déc. (Smic à 2 200 € brut, aucune pension sous le Smic) ; sondages Ipsos bva / Cevipof (6 déc., devient le « dernier sondage complet ») et Ifop (1er déc.). Pas d'autre nouvelle mesure vérifiable : les annonces de Glucksmann (proportionnelle), Villepin (vote à 16 ans) et Mélenchon (loi anti-concentration des médias) étaient déjà dans leurs programmes. Script : `data/programme/maj_2026_12_07.py` | eca92a0 | 🟢 |
| 2026-12-08 | Réponses trop binaires (oui / non / passer) ; « passer » pas clair | Nuances (plutôt oui / plutôt non) maquettées sous plusieurs formes puis écartées : on garde ♥ / ✕. Le bouton → devient « Passer → », écrit en toutes lettres | 4fd9109 | 🟢 |
| 2026-12-11 | Ajouter des tableaux de bord et graphiques d'usage dans l'admin | Section « Usage de l'app » (7 / 14 / 30 jours) : chiffres clés, courbes visiteurs / IA / forum, avis par jour, entonnoirs (parcours, forum, notes), écrans d'arrivée et passages, fonctions utilisées, sujets explorés, recherches sans résultat. La v2 envoie maintenant aussi la visite anonyme (`/api/visite`), donc le nombre de visiteurs couvre toute l'app | d807f1d | 🟡 (à vérifier en ligne) |
| 2026-12-22 | Mise à jour de la campagne (« dernières news, sondages, retraits, trucs du jour ») | Marine Tondelier retirée (13 déc., 67 % des militants écologistes pour l'accord avec LFI) ; 7 sondages du 9 au 17 déc. (Harris Interactive devient le dernier sondage complet ; Ifop, OpinionWay, YouGov, Elabe) ; retraites : réforme RN du 17 nov. (départ 60-62 ans, capitalisation pour les moins de 52 ans) et position de Zemmour ajoutées, positions du 20 déc. (LCP) dans les fiches Mélenchon, Glucksmann, Philippe, ce qui renouvelle « Les mesures du jour » ; suspension de la réforme 2023 rappelée dans les fiches retraites. Script : `data/programme/maj_2026_12_22.py` | 9a9b9f1 | 🟢 |

Pour ajouter un retour : une ligne dans « Retours et corrections » avec la date, le retour tel qu'il a été dit, puis ce qui a été fait et le commit une fois corrigé.
