# Le jeu : format des questions

Jeu de groupe sur un seul téléphone (l'« animateur ») : on lit la question à voix haute, on répond à l'oral, on révèle, on donne les points.
Ton : drôle, un peu moqueur envers **la campagne en général** (tout le monde promet des référendums, des milliards, du « choc »), jamais envers un candidat en particulier. On apprend en jouant : chaque révélation montre la critique et la réponse du camp, sourcées, comme l'app.

Données : `python3 data/jeu/commun.py` (mêmes mesures et fiches que l'app, candidats retirés exclus).
Chaque lot d'agent écrit `data/jeu/lots/<manche>.json` : une liste de questions au format ci-dessous.
`data/jeu/assembler.py` fusionne les lots, vérifie et écrit `data/jeu/questions.json`, lu par `site/build_jeu.py`.

## Une question

```json
{
  "id": "qui-0001",                 // <manche>-<numéro>, unique
  "manche": "qui",                  // qui | tir | defends | prix | mystere | promet
  "niveau": 1,                      // 1 facile, 2 moyen, 3 difficile
  "enfants": false,                 // true si jouable en mode Famille (texte court, mots simples, candidats connus)
  "q": "Qui propose ça ?",          // la consigne, courte
  "texte": "Constitutionnaliser l'argent liquide…",   // le contenu lu à voix haute (mesure, critique…), sans nom qui trahit la réponse
  "contexte": "",                   // optionnel : une ligne de plus (ex. la mesure visée par une critique)
  "choix": [ {"t": "Nicolas Dupont-Aignan", "prog": "DUPONTAIGNAN"}, {"t": "…", "prog": "…"} ],   // 2 à 4 choix, ordre libre (l'interface mélange)
  "bonne": 0,                       // index de la bonne réponse dans choix
  "revele": {
    "titre": "Nicolas Dupont-Aignan (Debout la France)",   // la réponse, en clair
    "explication": "1 ou 2 phrases : ce qu'il faut savoir, avec une pointe d'humour si ça s'y prête.",
    "critique": {"qui": "…", "camp": "…", "texte": "…", "media": "…", "url": "…"},   // optionnel, copié de la fiche
    "reponse":  {"qui": "…", "texte": "…", "media": "…", "url": "…"},                // optionnel, copié de la fiche
    "source":   {"t": "Programme officiel", "url": "…"}                              // obligatoire
  },
  "mesures": ["dupontaignan-12-3"],  // ids des mesures d'où vient la question
  "prog": "DUPONTAIGNAN"             // candidat concerné (pour équilibrer les parties) ; "" si aucun
}
```

Champs propres à certaines manches :
- `qui`, pièges (`"piege": true`) : `"bonnes": [0, 2]`, tous les choix qui proposent vraiment la même chose (prouvé par une mesure dans `mesures`). `bonne` reste la mesure lue. L'interface marque toutes les `bonnes` justes.
- `prix` : pas de `choix` ni `bonne`. `"nombre": 9, "unite": "Md€ par an", "min": 0, "max": 100, "pas": 1` (bornes du curseur). `revele.explication` donne l'écart « selon le candidat / selon les critiques ».
- `promet` : pas de `choix`. `"nombre": 7, "sur": 25` (combien de candidats en lice), `"min": 0, "max": 25`. `revele.liste` : noms des candidats concernés.
- `mystere` : `"indices": ["…", "…", "…", "…", "…"]` (5 mesures, de la plus vague à la plus révélatrice), `choix` 4 candidats, `bonne`. Points : 5 si trouvé au 1er indice, 1 au 5e.

## Les 6 manches

| manche | Nom affiché | Principe |
|---|---|---|
| `qui` | Qui a dit ça ? | Une mesure, 4 candidats. Pièges : la même idée existe dans un camp opposé. |
| `tir` | D'où vient le tir ? | Une critique d'une mesure : qui tire ? 4 familles de critiques. |
| `defends` | Défends-toi ! | Une mesure et sa critique : laquelle des 3 réponses le camp a-t-il vraiment donnée ? |
| `prix` | Le Juste Prix | Combien coûte la promesse ? Curseur, le plus proche gagne. |
| `mystere` | Le Programme mystère | 5 mesures d'un même candidat, une par une : qui est-ce ? |
| `promet` | Tout le monde le promet | Combien de candidats proposent X ? Le plus proche gagne. |

Familles de critiques (manche `tir`, champ `choix[].t`, sans `prog`) :
`Gauche radicale (LFI, extrême gauche)`, `Gauche (PS, écologistes, PCF)`, `Centre et gouvernement`, `Droite (LR et alliés)`, `Extrême droite (RN, Reconquête)`, `Économistes et think tanks`, `Juristes et institutions`, `Syndicats, patronat, associations`.

## Règles de fond

- Tout vient des données : aucun fait, chiffre ou citation inventé. Citations recopiées telles quelles.
- Aucune fausse mesure attribuée à quelqu'un.
- Le `texte` ne doit pas trahir la réponse (nom, parti, « mon gouvernement insoumis »…) : on réécrit le minimum, entre crochets si besoin : « [Le candidat] veut… ».
- Pas de condamnations ni de votes à l'Assemblée dans le jeu.
- Équilibre : ne pas laisser LFI (988 mesures) ou un seul camp dominer un lot.
- Français simple, phrases courtes. Pas de tiret cadratin.
