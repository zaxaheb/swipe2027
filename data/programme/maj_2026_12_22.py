# Mise à jour de la campagne, 22 décembre 2026 (sources lues, liens ci-dessous). Idempotent. Usage : python3 maj_2026_12_22.py
#  - Marine Tondelier quitte la course (13 déc.) : 67 % des militants écologistes approuvent l'accord de coalition avec LFI (Brut, Club des juristes)
#  - sondages publiés du 9 au 17 décembre : Harris Interactive (complet), Ifop x2, OpinionWay x2, YouGov, Elabe
import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "autres_candidats.json"); x = json.load(open(F)); PR = x["progs"]
PR["TONDELIER"]["retrait"] = {"date": "2026-12-13", "texte": "Ne se présente plus : le 13 décembre 2026, 67 % des militants des Écologistes ont approuvé l'accord de coalition avec La France insoumise, qui soutient Jean-Luc Mélenchon. « Je quitte la course à l'Elysée, mais sûrement pas le débat présidentiel. »",
                              "url": "https://www.brut.media/fr/articles/presidentielle-2027-les-ecologistes-rallient-officiellement-jean-luc-melenchon"}
json.dump(x, open(F, "w"), ensure_ascii=False, indent=1)

SO = os.path.join(D, "..", "actu", "sondages.json"); s = json.load(open(SO)); L = s["sondages"]
V = "https://votons-2027.fr/sondages"
NEWS = [
 {"institut": "Harris Interactive", "pour": "M6, RTL et L'Express", "date": "2026-12-17", "terrain": "15 au 17 décembre 2026",
  "echantillon": "2 388 personnes, dont 1 341 ont exprimé une intention de vote", "hypothese": "avec Édouard Philippe et Gabriel Attal", "complet": True,
  "scores": {"RN": 31, "LFI": 19, "LISNARD": 17, "GLUCKSMANN": 10, "PHILIPPE": 6, "ATTAL": 5, "RETAILLEAU": 3, "ZEMMOUR": 3, "VILLEPIN": 2,
             "ARTHAUD": 1, "ROUSSEL": 1, "DUPONTAIGNAN": 1, "RINER": 1},
  "url": "https://sondage-presidentielle.fr/dernier-sondage"},
 {"institut": "Ifop", "pour": "LCI, Le Figaro et Sud Radio", "date": "2026-12-16", "terrain": "14 au 16 décembre 2026", "echantillon": "1 605 personnes inscrites", "complet": False,
  "scores": {"RN": 31.5, "LFI": 19, "LISNARD": 17, "GLUCKSMANN": 11.5, "PHILIPPE": 6, "ATTAL": 3, "RETAILLEAU": 2.5}, "url": V},
 {"institut": "OpinionWay", "pour": "CNews", "date": "2026-12-15", "terrain": "14 au 15 décembre 2026", "echantillon": "1 001 personnes inscrites", "complet": False,
  "scores": {"RN": 32, "LFI": 19, "LISNARD": 18, "GLUCKSMANN": 12, "PHILIPPE": 7, "RETAILLEAU": 3}, "url": V},
 {"institut": "YouGov", "pour": "Le HuffPost", "date": "2026-12-15", "terrain": "9 au 15 décembre 2026", "echantillon": "1 045 personnes inscrites", "complet": False,
  "scores": {"RN": 32, "LFI": 13, "LISNARD": 14, "GLUCKSMANN": 12, "PHILIPPE": 6, "ATTAL": 3, "RETAILLEAU": 4}, "url": V},
 {"institut": "Elabe", "pour": "BFMTV et La Tribune Dimanche", "date": "2026-12-11", "terrain": "10 au 11 décembre 2026", "echantillon": "1 420 personnes inscrites", "complet": False,
  "scores": {"RN": 30, "LFI": 17, "LISNARD": 14.5, "GLUCKSMANN": 11.5, "PHILIPPE": 6.5, "ATTAL": 3, "RETAILLEAU": 2.5}, "url": V},
 {"institut": "Ifop", "pour": "LCI et Sud Radio", "date": "2026-12-09", "terrain": "7 au 9 décembre 2026", "echantillon": "1 884 personnes inscrites", "complet": False,
  "scores": {"RN": 31, "LFI": 18, "LISNARD": 17, "GLUCKSMANN": 10, "PHILIPPE": 7, "ATTAL": 3}, "url": V},
 {"institut": "OpinionWay", "pour": "Les Echos et Radio Classique", "date": "2026-12-09", "terrain": "8 au 9 décembre 2026", "echantillon": "944 personnes inscrites", "complet": False,
  "scores": {"RN": 34, "LFI": 18, "LISNARD": 16, "GLUCKSMANN": 12, "PHILIPPE": 7, "ATTAL": 2, "RETAILLEAU": 3}, "url": V},
]
for n in NEWS:
    L[:] = [o for o in L if not (o["institut"] == n["institut"] and o["date"] == n["date"])]; L.append(n)
L.sort(key=lambda o: o["date"], reverse=True)
json.dump(s, open(SO, "w"), ensure_ascii=False, indent=1)
print("ok :", len(L), "sondages ; Tondelier retirée")

# ---------- retraites : annonces récentes (RN 17 nov., Zemmour) et positions du 20 décembre (LCP) ----------
EU = "https://fr.euronews.com/2026/11/17/dose-de-capitalisation-depart-de-60-a-62-ans-marine-le-pen-devoile-sa-reforme-des-retraite"
LCP = "https://lcp.fr/actualites/faut-il-faire-payer-davantage-les-retraites-les-plus-aises-ce-qu-en-pensent-les"
R = os.path.join(D, "rn_programme.json"); r = json.load(open(R))
for n in [
 {"id": "rn-x7-4", "s": 29, "cle": True, "t": "Abroger la réforme de 2023 au 1er janvier 2028 et fixer l'âge de départ entre 60 et 62 ans selon l'âge du premier emploi stable, avec 160 à 168 trimestres (réforme présentée le 17 novembre 2026)", "sous": [], "page": None, "src": EU},
 {"id": "rn-x7-5", "s": 29, "cle": False, "t": "Créer un pilier de capitalisation obligatoire pour les actifs de moins de 52 ans au 1er janvier 2028, géré par la Caisse des dépôts et financé par environ 12 milliards d'euros par an de cotisations patronales redirigées (logement, formation)", "sous": [], "page": None, "src": EU}]:
    r["mesures"][:] = [m for m in r["mesures"] if m["id"] != n["id"]]; r["mesures"].append(n)
json.dump(r, open(R, "w"), ensure_ascii=False, indent=1)

x = json.load(open(F)); S, M = x["sections"], x["mesures"]
if not any(s["prog"] == "ZEMMOUR" and s["section"] == "Retraites" for s in S):
    S.append({"partie": "Positions de campagne", "chapitre": "Retraites", "section": "Retraites", "intro": "", "url": LCP, "prog": "ZEMMOUR"})
si = next(i for i, s in enumerate(S) if s["prog"] == "ZEMMOUR" and s["section"] == "Retraites")
n = {"id": "zemmour-ret-1", "s": si, "cle": True, "t": "Porter l'âge de départ à 64 puis 65 ans, puis l'indexer sur l'espérance de vie, et passer progressivement à la capitalisation, les personnes nées avant 1980 restant dans la répartition (LCP, 20 décembre 2026)", "sous": [], "page": None, "src": LCP}
M[:] = [m for m in M if m["id"] != n["id"]]; M.append(n)
json.dump(x, open(F, "w"), ensure_ascii=False, indent=1)

SJ = os.path.join(D, "..", "sujets.json"); sj = json.load(open(SJ))
sj["mesures"]["rn-x7-4"] = ["retraites", "age-depart", 3]; sj["mesures"]["rn-x7-5"] = ["retraites", "systeme-retraites", 3]; sj["mesures"]["zemmour-ret-1"] = ["retraites", "age-depart", 3]
json.dump(sj, open(SJ, "w"), ensure_ascii=False, indent=0)

# fiches : ajout des positions datées (ce qui fait remonter ces mesures dans « Les mesures du jour »)
FI = [os.path.join(D, "..", f) for f in ("fiches_cowork.json", "fiches_auto.json", "fiches.json")]
FD = {f: json.load(open(f)) for f in FI}
def add(mid, where, item):
    ok = False
    for f, d in FD.items():
        if mid in d:
            ok = True
            fi = d[mid]
            L = fi.setdefault("logique", {}).setdefault("arguments", []) if where == "arguments" else fi.setdefault(where, [])
            if not any(isinstance(o, dict) and o.get("texte") == item.get("texte") for o in L): L.append(item)
            fi["maj"] = "22 déc. 2026"
    if not ok: print("fiche absente :", mid)
SUSP = "Depuis le 1er septembre 2026, la hausse de l'âge prévue en 2023 est suspendue jusqu'en 2028 : l'âge légal va de 62 ans et 9 mois à 64 ans selon l'année de naissance (LFSS 2026, Service-public.fr)."
for mid in ("garantir-une-retraite-digne-1", "glucksmann-290-4", "philippe-1-1", "rn-9-4", "roussel-46-1"):
    for f, d in FD.items():
        if mid in d:
            c = d[mid].setdefault("concret", [])
            if SUSP not in c: c.append(SUSP)
add("garantir-une-retraite-digne-1", "reponses", {"qui": "Jean-Luc Mélenchon", "texte": "Interrogé sur une contribution des retraités, il se dit « d'accord pour payer davantage si les petites retraites ne sont pas taxées ».", "media": "LCP, 20 déc. 2026", "url": LCP})
add("glucksmann-290-4", "arguments", {"texte": "Il défend le retour à un âge légal de 62 ans ; les retraités les plus aisés « devront contribuer à la solidarité nationale ».", "media": "LCP, 20 déc. 2026", "url": LCP})
add("philippe-1-1", "arguments", {"texte": "Il maintient l'âge de 65 ans et 45 années de cotisation en moins de dix ans, sans hausse des cotisations.", "media": "LCP, 20 déc. 2026", "url": LCP})
add("rn-9-4", "arguments", {"texte": "Sa réforme présentée le 17 novembre 2026 : départ entre 60 et 62 ans selon l'âge du premier emploi stable, 160 à 168 trimestres, et un pilier de capitalisation obligatoire pour les moins de 52 ans.", "media": "Euronews, 17 nov. 2026", "url": EU})
add("lisnard-80-1", "arguments", {"texte": "Sur France 2, il précise que le crédit serait « plus important pour des enfants de milieux pauvres » et vise la carte scolaire « en milieu urbain ».", "media": "La Gazette France, 10 déc. 2026", "url": "https://www.lagazettefrance.fr/article/secu-ouverte-au-prive-contrat-de-travail-unique-plus-de-carte-scolaire-lisnard-precise-son-programme"})
add("lisnard-80-1", "critiques", {"camp": "Syndicats", "qui": "Sophie Vénétitay, secrétaire générale du SNES-FSU", "texte": "« Une privatisation de l'école, un big bang du système éducatif » : les familles qui ont plus de moyens choisiraient les écoles les plus demandées.", "media": "Basta!, 15 déc. 2026", "url": "https://basta.media/David-Lisnard-cinq-mesures-pour-mettre-a-terre-fonction-publique-Secu-Ecole-droit-du-travail"})
for f, d in FD.items(): json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
print("retraites : 3 mesures ajoutées, fiches datées")
