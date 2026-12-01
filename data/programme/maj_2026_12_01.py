# Mise à jour de la campagne, 1er décembre 2026 (sources lues, liens ci-dessous). Idempotent. Usage : python3 maj_2026_12_01.py
#  - Les Écologistes : projet d'accord avec LFI (30 nov.) ; Marine Tondelier reste candidate jusqu'au vote des adhérents (10-13 déc.)
#  - sondages : Cluster17 pour Politico (terrain 24-26 nov.) et OpinionWay (publié le 26 nov.)
import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "autres_candidats.json"); x = json.load(open(F)); PR = x["progs"]
PR["TONDELIER"]["note"] = ("Candidature maintenue à ce jour. Le 30 novembre 2026, Les Écologistes et La France insoumise ont annoncé un projet d'accord : "
  "les Écologistes soutiendraient Jean-Luc Mélenchon, avec un accord de coalition et des candidatures communes aux législatives. "
  "Les adhérents votent du 10 au 13 décembre 2026 ; Marine Tondelier ne se retirera qu'après ce vote.")
src = PR["TONDELIER"].setdefault("sources", [])
U = "https://www.timefrance.fr/politique/tondelier-prete-a-soutenir-melenchon-les-compromis-de-laccord-entre-lfi-et-les-ecologistes/"
if not any(s.get("url") == U for s in src): src.append({"t": "Projet d'accord LFI – Écologistes (30 nov. 2026)", "url": U})
json.dump(x, open(F, "w"), ensure_ascii=False, indent=1)

S = os.path.join(D, "..", "actu", "sondages.json"); s = json.load(open(S)); L = s["sondages"]
NEW = [
 {"institut": "Cluster17", "pour": "Politico", "date": "2026-11-26", "terrain": "24 au 26 novembre 2026", "echantillon": "1 640 personnes, dont 1 534 inscrites sur les listes électorales",
  "hypothese": "avec David Lisnard, Édouard Philippe, Bruno Retailleau, Dominique de Villepin, Gabriel Attal, Natacha Polony, Teddy Riner et François Asselineau", "complet": True,
  "scores": {"RN": 28.5, "LFI": 20, "LISNARD": 10, "GLUCKSMANN": 9, "PHILIPPE": 8, "RETAILLEAU": 5, "VILLEPIN": 3, "ATTAL": 2.5, "ROUSSEL": 2, "TONDELIER": 2,
             "POLONY": 2, "RINER": 2, "DUPONTAIGNAN": 2, "ZEMMOUR": 2, "ASSELINEAU": 1.5, "ARTHAUD": 0.5}, "url": "https://sondage-presidentielle.fr/dernier-sondage"},
 {"institut": "OpinionWay", "date": "2026-11-26", "complet": False,
  "scores": {"RN": 33, "LFI": 16, "LISNARD": 12, "GLUCKSMANN": 10, "PHILIPPE": 8}, "url": "https://votons-2027.fr/sondages"},
]
for n in reversed(NEW):
    L[:] = [o for o in L if not (o["institut"] == n["institut"] and o["date"] == n["date"])]; L.insert(0, n)
L.sort(key=lambda o: o["date"], reverse=True)
json.dump(s, open(S, "w"), ensure_ascii=False, indent=1)
print("ok :", len(L), "sondages ; note Tondelier à jour")
