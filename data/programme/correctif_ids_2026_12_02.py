# Correctif du 2 décembre 2026 (retours de la bêta) : le 26 novembre, la reprise des programmes mot pour mot (maj_2026_11_26.py)
# a renuméroté des mesures. Quelques anciens identifiants, absents de sources/alias_ids_2026-11-26.json, ont été réattribués
# à des textes différents, alors que leur fiche d'analyse et leur classement (sujet, point) parlaient encore de l'ancienne mesure.
# Ex. : lisnard-81-1 (« Revenir sur l'accord franco-algérien de 1968 ») portait la fiche du chèque éducation.
# Ce script : déplace la fiche vers la mesure qui correspond (quand elle existe), met les autres de côté
# (data/fiches_brouillons/orphelines_2026-12-02.json) et reclasse les textes concernés.
import json, os
D = os.path.join(os.path.dirname(__file__), "..")
J = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
W = lambda f, o, ind=1: json.dump(o, open(os.path.join(D, f), "w", encoding="utf-8"), ensure_ascii=False, indent=ind)

# ancien identifiant -> mesure actuelle dont le texte correspond à la fiche (relu à la main)
DEPLACER = {"branco-154-1": "branco-341-3", "glucksmann-21-2": "glucksmann-300-14", "glucksmann-21-1": "glucksmann-300-13",
            "lisnard-81-1": "lisnard-80-1", "kazib-150-1": "kazib-149-10"}
# fiches dont la mesure n'existe plus sous cette forme : mises de côté
ORPHELINES = ["arthaud-127-1", "asselineau-144-1", "attal-15-1", "bertrand-72-1", "bouamrane-106-1", "dupontaignan-131-1",
              "dupontaignan-131-2", "glucksmann-25-1", "lisnard-80-1", "philippot-137-1", "retailleau-30-1", "retailleau-32-1",
              "tondelier-89-1", "tondelier-91-1", "lisnard-75-1"]
# nouveau classement des textes qui portent maintenant ces identifiants (confiance 2)
CLASSE = {"arthaud-127-1": "economie/nationalisations", "asselineau-143-1": "immigration/niveau-quotas", "asselineau-144-1": "salaires/smic",
          "attal-15-1": "ecole/ecole-autres", "attal-15-2": "societe/enfance", "bertrand-72-1": "societe/culture-sport",
          "bouamrane-106-1": "europe/place-ue", "branco-154-1": "ecole/superieur", "dupontaignan-131-1": "europe/place-ue",
          "dupontaignan-131-2": "ecologie/prix-energie", "glucksmann-21-2": "immigration/asile", "glucksmann-25-1": "europe/defense",
          "lisnard-80-1": "ecole/prive-public", "lisnard-81-1": "immigration/immigration-autres", "philippot-137-1": "economie/libre-echange",
          "retailleau-30-1": "salaires/net-cotisations", "retailleau-32-1": "europe/fonctionnement-ue", "tondelier-89-1": "immigration/immigration-autres",
          "tondelier-91-1": "europe/ukraine", "lisnard-75-1": "impots/impots-entreprises", "glucksmann-21-1": "immigration/asile",
          "kazib-150-1": "immigration/regularisations"}

if __name__ == "__main__":
    O = os.path.join("fiches_brouillons", "orphelines_2026-12-02.json")
    mis = J(O) if os.path.exists(os.path.join(D, O)) else {}
    for f in ["fiches_cowork.json", "fiches_auto.json"]:
        F = J(f); src = dict(F)   # on lit les anciennes fiches avant de déplacer (lisnard-81-1 -> lisnard-80-1, qui est aussi mise de côté)
        for k in ORPHELINES:
            if k in src: mis[k] = src[k]; F.pop(k, None)
        for old, new in DEPLACER.items():
            if old in src:
                if new in F and new not in ORPHELINES: print("déjà une fiche :", new); continue
                F[new] = src[old]
                if old not in DEPLACER.values(): F.pop(old, None)
        W(f, F)
    W(O, mis)
    S = J("sujets.json")
    for k, v in CLASSE.items():
        th, pt = v.split("/"); S["mesures"][k] = [th, pt, 2]
    W("sujets.json", S, 0)
    print(len(mis), "fiches mises de côté ;", len(DEPLACER), "déplacées ;", len(CLASSE), "mesures reclassées")
