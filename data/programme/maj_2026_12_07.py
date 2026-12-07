# Mise à jour de la campagne, 7 décembre 2026 (sources lues, liens ci-dessous). Idempotent. Usage : python3 maj_2026_12_07.py
#  - Karim Bouamrane retire sa candidature (3 déc., BFMTV-RMC) et soutient Raphaël Glucksmann
#  - Fabien Roussel maintient sa candidature (meeting d'Avion, 6 déc.) : Smic à 2 200 € brut, pas de pension sous le Smic
#  - sondages : Ipsos bva pour le Cevipof, la Fondation Jean-Jaurès, l'Institut Montaigne et Le Monde (6 déc.) ; Ifop pour LCI, Le Figaro et Sud Radio (1er déc.)
import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "autres_candidats.json"); x = json.load(open(F)); PR, M, S = x["progs"], x["mesures"], x["sections"]

PR["BOUAMRANE"]["retrait"] = {"date": "2026-12-03", "texte": "Ne se présente plus : retrait annoncé le 3 décembre 2026 sur BFMTV-RMC. Il soutient Raphaël Glucksmann : « le meilleur candidat pour incarner la social-démocratie ».",
                              "url": "https://citoyens.com/2026/presidentielle-2027-karim-bouamrane-retire-sa-candidature-et-rallie-raphael-glucksmann,03-12-2026.html"}

PR["ROUSSEL"]["note"] = ("Programme 2027 pas encore publié : positions recensées par France-Vote à partir de déclarations, votes et documents de campagne, "
                         "complétées par ses annonces de campagne. Candidature maintenue lors de son meeting d'Avion (6 décembre 2026).")
src = PR["ROUSSEL"].setdefault("sources", [])
for t, u in [("Meeting d'Avion, 6 déc. 2026 (ICI Hauts-de-France)", "https://www.ici.fr/hauts-de-france/pas-de-calais-62/avion/fabien-roussel-a-avion-dans-le-pas-de-calais-pour-son-premier-grand-meeting-de-campagne-5237076"),
             ("Meeting d'Avion, 6 déc. 2026 (Horizon Actu)", "https://www.horizonactu.fr/actualite-50779-presidentielle-2027-a-avion-fabien-roussel-veut-relancer-sa-campagne-en-promettant-un-nouvel-espoir-pour-la-gauche")]:
    if not any(s.get("url") == u for s in src): src.append({"t": t, "url": u})
sec = lambda nom: next(i for i, s in enumerate(S) if s["prog"] == "ROUSSEL" and s["section"] == nom)
NEW = [
 {"id": "roussel-45-3", "s": sec("Salaires"), "cle": True, "t": "Augmenter le Smic à 2 200 € brut (meeting d'Avion, 6 décembre 2026)", "sous": [], "page": None,
  "src": "https://www.ici.fr/hauts-de-france/pas-de-calais-62/avion/fabien-roussel-a-avion-dans-le-pas-de-calais-pour-son-premier-grand-meeting-de-campagne-5237076"},
 {"id": "roussel-46-2", "s": sec("Retraites"), "cle": False, "t": "Aucune pension inférieure au Smic revalorisé (meeting d'Avion, 6 décembre 2026)", "sous": [], "page": None,
  "src": "https://www.horizonactu.fr/actualite-50779-presidentielle-2027-a-avion-fabien-roussel-veut-relancer-sa-campagne-en-promettant-un-nouvel-espoir-pour-la-gauche"},
]
for n in NEW:
    M[:] = [m for m in M if m["id"] != n["id"]]; M.append(n)
json.dump(x, open(F, "w"), ensure_ascii=False, indent=1)

SJ = os.path.join(D, "..", "sujets.json"); sj = json.load(open(SJ))
sj["mesures"]["roussel-45-3"] = ["salaires", "smic", 3]; sj["mesures"]["roussel-46-2"] = ["retraites", "montant-pensions", 3]
json.dump(sj, open(SJ, "w"), ensure_ascii=False, indent=0)

SO = os.path.join(D, "..", "actu", "sondages.json"); s = json.load(open(SO)); L = s["sondages"]
NEWS = [
 {"institut": "Ipsos bva", "pour": "le Cevipof, la Fondation Jean-Jaurès, l'Institut Montaigne et Le Monde", "date": "2026-12-06", "terrain": "26 novembre au 3 décembre 2026",
  "echantillon": "12 490 personnes inscrites sur les listes électorales",
  "hypothese": "la plus large (1 sur 5), avec Gabriel Attal, Édouard Philippe, Bruno Retailleau et David Lisnard ; scores parmi les personnes certaines d'aller voter", "complet": True,
  "scores": {"RN": 29.5, "LFI": 17.5, "LISNARD": 13.5, "GLUCKSMANN": 11, "PHILIPPE": 7.5, "ATTAL": 3, "RETAILLEAU": 3, "ZEMMOUR": 3, "VILLEPIN": 2.5, "TONDELIER": 2.5,
             "ROUSSEL": 2, "DUPONTAIGNAN": 2, "RINER": 1.5, "POLONY": 1, "ARTHAUD": 0.5},
  "url": "https://www.ipsos.com/fr-fr/presidentielle-2027-intentions-de-vote-enquete-electorale-decembre-2026"},
 {"institut": "Ifop", "pour": "LCI, Le Figaro et Sud Radio", "date": "2026-12-01", "terrain": "27 au 30 novembre 2026", "echantillon": "1 694 personnes", "complet": False,
  "scores": {"RN": 34, "LFI": 17, "LISNARD": 15, "GLUCKSMANN": 8, "PHILIPPE": 8, "ATTAL": 3}, "url": "https://votons-2027.fr/sondages"},
]
for n in reversed(NEWS):
    L[:] = [o for o in L if not (o["institut"] == n["institut"] and o["date"] == n["date"])]; L.insert(0, n)
L.sort(key=lambda o: o["date"], reverse=True)
json.dump(s, open(SO, "w"), ensure_ascii=False, indent=1)
print("ok :", len(L), "sondages ; Bouamrane retiré ; 2 mesures Roussel")
