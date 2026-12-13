# Manche « Qui a dit ça ? » : génère data/jeu/lots/qui.json
# Usage (depuis la racine du dépôt) : python3 data/jeu/gen_qui.py
# La sélection des mesures, les réécritures (minimales, fidèles) et les pièges sont écrits à la main ci-dessous.
# Le script ne fait que l'assemblage : choix des distracteurs selon le niveau, critique et réponse copiées des fiches.
import sys, os, re, json, random, hashlib
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import charger

D = charger(); M = D['mesures']; F = D['fiches']; C = D['candidats']; SUJ = D['sujets']

PARTI = {'LFI': 'La France insoumise', 'RN': 'Rassemblement national'}
def nom(p): return C[p]['cand']
def titre(p): return f"{nom(p)} ({C[p]['nom']})"

# Position gauche-droite approximative, et familles politiques (pour les niveaux).
X = {'ARTHAUD': -5, 'LABIB': -5, 'KAZIB': -5, 'LFI': -4, 'BRANCO': -3.5, 'ROUSSEL': -3.5, 'TONDELIER': -3,
     'BATHO': -2.5, 'GLUCKSMANN': -2, 'MIKOLAJCZAK': -1, 'VILLEPIN': 0, 'RINER': 0.5, 'DUBUISSON': 0.5,
     'BECHT': 1, 'ATTAL': 1, 'PHILIPPE': 1.5, 'POLONY': 2, 'LALANNE': 2, 'BERTRAND': 2.5, 'LISNARD': 3,
     'RETAILLEAU': 3, 'ASSELINEAU': 3, 'DUPONTAIGNAN': 3.5, 'PHILIPPOT': 4, 'RN': 4.5, 'ZEMMOUR': 5}
FAM = [
    {'ARTHAUD', 'KAZIB', 'LABIB', 'LFI'},
    {'LFI', 'BRANCO', 'ROUSSEL', 'KAZIB'},
    {'GLUCKSMANN', 'TONDELIER', 'BATHO', 'ROUSSEL', 'MIKOLAJCZAK', 'LFI'},
    {'ATTAL', 'PHILIPPE', 'BECHT', 'VILLEPIN', 'RINER', 'DUBUISSON', 'MIKOLAJCZAK'},
    {'RETAILLEAU', 'BERTRAND', 'LISNARD', 'PHILIPPE'},
    {'DUPONTAIGNAN', 'PHILIPPOT', 'ASSELINEAU', 'POLONY', 'LALANNE', 'BRANCO'},
    {'RN', 'ZEMMOUR', 'DUPONTAIGNAN', 'PHILIPPOT'},
]
CONNUS = ['LFI', 'RN', 'PHILIPPE', 'ATTAL', 'GLUCKSMANN', 'RETAILLEAU', 'ZEMMOUR', 'TONDELIER', 'ROUSSEL',
          'LISNARD', 'VILLEPIN', 'BERTRAND']
assert set(X) == set(C), set(X) ^ set(C)

# Proposition proche chez un autre candidat : jamais en distracteur (sinon deux bonnes réponses).
PROCHES = {
    'arthaud-311-2': ['LABIB', 'KAZIB'], 'kazib-380-3': ['LFI'],
    'batho-121-1': ['TONDELIER'], 'asselineau-318-1': ['PHILIPPOT'],
    'philippe-177-3': ['ATTAL'], 'attal-323-9': ['PHILIPPE'], 'philippe-184-2': ['ATTAL'],
    'attal-15-3': ['LISNARD'], 'philippe-176-6': ['RN'], 'philippot-350-6': ['RN', 'GLUCKSMANN'],
    'construire-la-securite-sociale-integrale-1': ['ROUSSEL', 'BRANCO', 'KAZIB'], 'roussel-49-1': ['LFI', 'BRANCO'],
    'roussel-46-1': ['LFI', 'TONDELIER', 'KAZIB', 'GLUCKSMANN'], 'garantir-une-retraite-digne-1': ['ROUSSEL', 'TONDELIER', 'KAZIB', 'GLUCKSMANN'],
    'reunir-une-assemblee-constituante-pour-passer-a-la-6e-republique-1': ['ROUSSEL'], 'roussel-52-1': ['LFI', 'RN', 'PHILIPPOT', 'ASSELINEAU', 'DUPONTAIGNAN', 'BRANCO', 'TONDELIER', 'GLUCKSMANN'],
    'roussel-53-1': ['LFI', 'ZEMMOUR', 'DUPONTAIGNAN', 'ASSELINEAU', 'PHILIPPOT', 'LALANNE', 'BRANCO', 'ATTAL'],
    'assumer-l-independance-de-la-france-dans-le-monde-1': ['ROUSSEL', 'ZEMMOUR', 'DUPONTAIGNAN', 'ASSELINEAU', 'PHILIPPOT', 'LALANNE', 'BRANCO'],
    'lalanne-162-1': ['LFI', 'ROUSSEL', 'ZEMMOUR', 'DUPONTAIGNAN', 'ASSELINEAU', 'PHILIPPOT', 'BRANCO'],
    'lalanne-161-1': ['DUPONTAIGNAN', 'ASSELINEAU', 'PHILIPPOT', 'BRANCO'], 'dupontaignan-131-1': ['ASSELINEAU', 'PHILIPPOT', 'LALANNE', 'BRANCO'],
    'philippot-134-1': ['ASSELINEAU', 'DUPONTAIGNAN', 'LALANNE', 'BRANCO'], 'asselineau-141-1': ['PHILIPPOT', 'DUPONTAIGNAN', 'LALANNE', 'BRANCO'],
    'une-republique-de-la-souverainete-populaire-permanente-1': ['RN', 'ROUSSEL', 'BECHT', 'ASSELINEAU', 'BRANCO', 'DUPONTAIGNAN', 'PHILIPPOT', 'GLUCKSMANN'],
    'becht-113-1': ['LFI', 'RN', 'ROUSSEL', 'ASSELINEAU', 'BRANCO', 'DUPONTAIGNAN', 'PHILIPPOT', 'VILLEPIN', 'MIKOLAJCZAK'],
    'philippot-140-1': ['LFI', 'RN', 'ROUSSEL', 'BECHT', 'ASSELINEAU', 'BRANCO', 'DUPONTAIGNAN'],
    'dupontaignan-349-4': ['PHILIPPOT'], 'philippot-137-6': ['DUPONTAIGNAN'],
    'dupontaignan-349-2': ['ASSELINEAU', 'MIKOLAJCZAK', 'RETAILLEAU', 'BRANCO'], 'asselineau-320-6': ['DUPONTAIGNAN', 'MIKOLAJCZAK', 'RETAILLEAU', 'BRANCO'],
    'mikolajczak-389-13': ['DUPONTAIGNAN', 'ASSELINEAU', 'RETAILLEAU', 'BRANCO', 'BERTRAND'], 'branco-343-16': ['DUPONTAIGNAN', 'ASSELINEAU', 'MIKOLAJCZAK', 'RETAILLEAU'],
    'asselineau-320-3': ['DUPONTAIGNAN', 'ATTAL'], 'attal-326-1': ['DUPONTAIGNAN', 'ASSELINEAU'],
    'rn-14-5': ['LISNARD', 'BRANCO', 'DUPONTAIGNAN', 'PHILIPPOT'], 'philippot-352-1': ['RN', 'LISNARD', 'BRANCO', 'DUPONTAIGNAN'],
    'rn-x3-2': ['BRANCO', 'DUPONTAIGNAN'], 'rn-12-2': ['ZEMMOUR', 'PHILIPPOT', 'BERTRAND', 'DUPONTAIGNAN', 'RETAILLEAU'],
    'philippot-350-3': ['RN', 'ZEMMOUR', 'BERTRAND', 'DUPONTAIGNAN', 'RETAILLEAU'], 'bertrand-332-1': ['RN', 'ZEMMOUR', 'PHILIPPOT', 'DUPONTAIGNAN', 'RETAILLEAU'],
    'zemmour-39-1': ['RN', 'ROUSSEL', 'PHILIPPOT', 'ATTAL', 'RETAILLEAU', 'BRANCO', 'DUPONTAIGNAN', 'BERTRAND'],
    'rn-x2-2': ['ZEMMOUR', 'BERTRAND', 'DUPONTAIGNAN', 'LISNARD', 'ATTAL'], 'zemmour-36-2': ['RN', 'BERTRAND', 'DUPONTAIGNAN', 'LISNARD'],
    'bertrand-333-1': ['RN', 'ZEMMOUR', 'DUPONTAIGNAN', 'LISNARD'],
    'rn-3-7': ['ATTAL', 'DUPONTAIGNAN', 'ASSELINEAU', 'BERTRAND'], 'dupontaignan-346-4': ['RN', 'ATTAL', 'ASSELINEAU'],
    'asselineau-317-5': ['RN', 'DUPONTAIGNAN', 'BERTRAND', 'ATTAL'], 'bertrand-333-4': ['RN', 'ASSELINEAU', 'DUPONTAIGNAN'],
    'rn-15-3': ['ZEMMOUR', 'DUPONTAIGNAN', 'ASSELINEAU', 'LISNARD', 'BRANCO'], 'zemmour-42-1': ['RN', 'DUPONTAIGNAN', 'ASSELINEAU', 'PHILIPPOT', 'LISNARD'],
    'dupontaignan-348-1': ['RN', 'ZEMMOUR', 'ASSELINEAU', 'LISNARD'], 'asselineau-319-4': ['RN', 'ZEMMOUR', 'DUPONTAIGNAN', 'LISNARD'],
    'rn-x1-2': ['BERTRAND', 'LISNARD', 'DUPONTAIGNAN'], 'bertrand-68-4': ['RN', 'LISNARD', 'DUPONTAIGNAN'],
    'rn-1-7': ['RETAILLEAU', 'ZEMMOUR', 'DUPONTAIGNAN', 'LISNARD', 'PHILIPPE'], 'retailleau-27-1': ['RN', 'ZEMMOUR', 'DUPONTAIGNAN', 'LISNARD'],
    'rn-1-2': ['LISNARD', 'BRANCO', 'DUPONTAIGNAN'], 'rn-1-3': ['ZEMMOUR', 'RETAILLEAU', 'LISNARD'], 'zemmour-35-2': ['RN', 'RETAILLEAU', 'LISNARD'],
    'addictions-et-drogues-pour-une-strategie-sanitaire-1': ['TONDELIER', 'ARTHAUD', 'GLUCKSMANN', 'KAZIB'],
    'tondelier-363-5': ['LFI', 'ARTHAUD', 'GLUCKSMANN', 'KAZIB'], 'arthaud-315-2': ['LFI', 'TONDELIER', 'GLUCKSMANN', 'KAZIB'],
    'glucksmann-292-3': ['LFI', 'TONDELIER', 'ARTHAUD', 'KAZIB'],
    'arthaud-126-1': ['KAZIB', 'LABIB', 'ROUSSEL', 'LFI'], 'labib-386-1': ['ARTHAUD', 'KAZIB', 'TONDELIER', 'PHILIPPOT'],
    'roussel-50-1': ['ARTHAUD', 'KAZIB', 'LABIB', 'LFI'], 'kazib-149-1': ['LABIB', 'ARTHAUD', 'ROUSSEL', 'LFI', 'TONDELIER'],
    'labib-385-2': ['KAZIB', 'ARTHAUD', 'ROUSSEL', 'TONDELIER'], 'roussel-45-3': ['ARTHAUD', 'KAZIB', 'LABIB', 'TONDELIER', 'LFI'],
    'tondelier-87-1': ['ARTHAUD', 'KAZIB', 'LABIB', 'ROUSSEL', 'LFI', 'GLUCKSMANN'],
    'augmenter-les-salaires-1': ['GLUCKSMANN', 'KAZIB', 'ROUSSEL', 'TONDELIER', 'ARTHAUD', 'LABIB', 'BRANCO'],
    'branco-337-5': ['LFI', 'GLUCKSMANN', 'KAZIB', 'ROUSSEL', 'TONDELIER', 'ARTHAUD', 'LABIB'],
    'arthaud-124-2': ['KAZIB', 'LABIB'], 'kazib-149-5': ['ARTHAUD', 'LABIB'],
    'arthaud-311-12': ['LABIB'], 'labib-385-6': ['ARTHAUD'], 'roussel-47-1': ['LFI', 'KAZIB', 'LABIB', 'ARTHAUD', 'TONDELIER'],
    'kazib-149-6': ['LFI', 'ROUSSEL', 'LABIB', 'ARTHAUD', 'TONDELIER'], 'kazib-147-1': ['LFI', 'ROUSSEL', 'TONDELIER', 'RN'],
    'roussel-44-1': ['LFI', 'TONDELIER', 'VILLEPIN', 'BRANCO', 'KAZIB', 'RN'],
    'tondelier-89-6': ['PHILIPPOT', 'LABIB'], 'tondelier-363-6': ['BRANCO'], 'tondelier-366-3': ['LFI', 'BRANCO'],
    'organiser-la-formation-des-fonctionnaires-au-contact-du-public-et-creer-un-brevet-obligatoire-pour-les-policiers-1': ['BRANCO', 'TONDELIER'],
    'une-police-de-proximite-au-service-de-la-surete-des-citoyens-1': ['BRANCO', 'TONDELIER', 'GLUCKSMANN', 'PHILIPPOT', 'ASSELINEAU', 'KAZIB'],
    'refonder-et-ouvrir-l-enseignement-superieur-1': ['LISNARD', 'BRANCO', 'TONDELIER', 'KAZIB', 'GLUCKSMANN'],
    'tondelier-365-1': ['ATTAL', 'GLUCKSMANN'], 'attal-15-1': ['TONDELIER', 'GLUCKSMANN'],
    'retailleau-359-1': ['BRANCO', 'ATTAL'], 'retailleau-358-9': ['BRANCO', 'GLUCKSMANN'],
    'dupontaignan-348-4': ['BRANCO'], 'dupontaignan-345-49': ['TONDELIER'], 'tondelier-362-3': ['DUPONTAIGNAN'],
    'mettre-fin-au-pillage-economique-de-la-nation-1': ['RN', 'VILLEPIN', 'PHILIPPOT', 'BRANCO', 'ASSELINEAU', 'POLONY'],
    'rompre-avec-la-maltraitance-animale-1': ['ASSELINEAU', 'BRANCO', 'GLUCKSMANN'],
    'rn-x7-1': ['LISNARD', 'DUPONTAIGNAN', 'ZEMMOUR'], 'lisnard-368-5': ['RN', 'DUPONTAIGNAN', 'BERTRAND'],
    'lisnard-81-13': ['PHILIPPOT', 'ASSELINEAU', 'BRANCO'], 'philippot-352-4': ['ASSELINEAU'],
    'lisnard-371-6': ['PHILIPPE', 'RETAILLEAU', 'BECHT', 'DUPONTAIGNAN'], 'becht-109-1': ['LISNARD', 'DUPONTAIGNAN', 'PHILIPPE'],
    'attal-321-9': ['BERTRAND', 'DUPONTAIGNAN', 'RETAILLEAU', 'LISNARD'], 'bertrand-65-3': ['ATTAL', 'DUPONTAIGNAN', 'RETAILLEAU', 'LISNARD', 'PHILIPPE', 'ZEMMOUR'],
    'retailleau-29-1': ['ATTAL', 'BERTRAND', 'DUPONTAIGNAN', 'LISNARD'],
    'retailleau-30-1': ['ATTAL', 'RINER', 'PHILIPPE', 'DUBUISSON'], 'attal-321-6': ['RETAILLEAU', 'RINER', 'PHILIPPE', 'DUBUISSON'],
    'philippe-1-1': ['LISNARD', 'BERTRAND', 'RETAILLEAU'], 'retailleau-30-5': ['PHILIPPE', 'LISNARD', 'BERTRAND'],
    'lisnard-75-10': ['ATTAL', 'PHILIPPE', 'RINER', 'VILLEPIN'], 'attal-321-3': ['LISNARD', 'PHILIPPE', 'RINER', 'VILLEPIN', 'RETAILLEAU'],
    'philippe-5-1': ['RETAILLEAU'], 'retailleau-30-4': ['PHILIPPE'],
    'philippe-176-5': ['BERTRAND'], 'philippe-178-2': ['BRANCO', 'GLUCKSMANN'],
    'attal-322-5': ['BRANCO', 'RETAILLEAU', 'GLUCKSMANN', 'RN'],
    'tondelier-366-2': ['LFI', 'ASSELINEAU', 'DUPONTAIGNAN', 'RN'],
    'lever-les-obstacles-a-l-autonomie-des-personnes-en-situation-de-handicap-1': ['TONDELIER', 'ASSELINEAU', 'DUPONTAIGNAN', 'RN'],
    'zemmour-34-5': ['RN'], 'rn-1-6': ['ZEMMOUR', 'BERTRAND'], 'zemmour-38-2': ['RETAILLEAU'],
    'kazib-382-1': ['LFI'], 'tondelier-364-6': ['BRANCO', 'LFI'], 'tondelier-364-4': ['MIKOLAJCZAK', 'BATHO'],
    'batho-330-2': ['MIKOLAJCZAK', 'BRANCO'], 'mikolajczak-389-4': ['BATHO', 'BRANCO', 'ARTHAUD', 'VILLEPIN'],
    'batho-330-4': ['MIKOLAJCZAK'], 'batho-119-1': ['ASSELINEAU', 'TONDELIER', 'BRANCO', 'LFI'],
    'arthaud-315-3': ['MIKOLAJCZAK', 'BATHO'], 'batho-330-6': ['BRANCO', 'LFI'],
    'tondelier-363-3': [], 'philippot-355-1': ['MIKOLAJCZAK', 'DUBUISSON'], 'polony-408-7': ['BRANCO', 'LFI', 'GLUCKSMANN', 'PHILIPPOT'],
    'polony-405-1': ['BRANCO', 'LFI', 'PHILIPPOT', 'ASSELINEAU'], 'polony-159-1': ['DUPONTAIGNAN', 'GLUCKSMANN', 'BRANCO', 'MIKOLAJCZAK', 'ZEMMOUR'],
    'dupontaignan-344-1': ['BRANCO', 'POLONY', 'GLUCKSMANN', 'MIKOLAJCZAK', 'ZEMMOUR'],
    'polony-160-1': ['PHILIPPE', 'LISNARD', 'TONDELIER', 'DUPONTAIGNAN'], 'philippe-6-1': ['POLONY', 'LISNARD', 'TONDELIER', 'DUPONTAIGNAN', 'ATTAL'],
    'attal-15-6': ['PHILIPPE', 'LISNARD', 'POLONY', 'RETAILLEAU', 'TONDELIER', 'DUPONTAIGNAN', 'BECHT'],
    'polony-406-1': ['RETAILLEAU', 'LISNARD', 'BECHT'], 'retailleau-359-3': ['LISNARD', 'BECHT', 'POLONY'],
    'branco-341-32': [], 'villepin-203-3': [], 'kazib-384-1': ['BRANCO', 'LFI'],
    'labib-385-7': [], 'asselineau-144-3': ['LABIB'], 'riner-168-1': ['ATTAL', 'LISNARD', 'PHILIPPE', 'VILLEPIN'],
    'mikolajczak-389-15': [], 'mikolajczak-389-16': ['DUPONTAIGNAN', 'ATTAL'], 'dupontaignan-349-12': ['MIKOLAJCZAK', 'PHILIPPOT'],
    'branco-343-23': [], 'zemmour-171-1': ['PHILIPPE', 'RN', 'ATTAL'], 'philippe-2-1': ['ZEMMOUR', 'ATTAL', 'RN'],
    'zemmour-36-1': ['RN', 'PHILIPPE', 'LISNARD', 'PHILIPPOT', 'DUPONTAIGNAN'], 'rn-3-3': ['DUPONTAIGNAN'], 'dupontaignan-346-2': ['RN'],
    'philippot-351-6': [], 'dupontaignan-348-3': [], 'lisnard-80-4': ['DUPONTAIGNAN'],
    'rn-4': ['DUPONTAIGNAN', 'POLONY', 'LABIB'], 'dupontaignan-344-2': ['RN', 'POLONY', 'LABIB'], 'polony-158-2': ['RN', 'DUPONTAIGNAN'],
    'philippe-185-5': [], 'philippe-3-1': ['RETAILLEAU', 'BECHT'], 'becht-110-1': ['RETAILLEAU', 'PHILIPPE'],
    'roussel-175-1': [], 'retailleau-358-5': ['RN', 'PHILIPPOT', 'ZEMMOUR'], 'rn-x7-2': ['ZEMMOUR', 'RETAILLEAU'],
    'rn-1': ['ZEMMOUR', 'RETAILLEAU', 'BERTRAND'], 'zemmour-34-3': [],
    'zemmour-35-1': ['PHILIPPE', 'RN', 'ATTAL', 'BERTRAND', 'RETAILLEAU', 'LISNARD', 'DUPONTAIGNAN', 'PHILIPPOT'],
    'dupontaignan-129-1': ['RN', 'RETAILLEAU', 'ZEMMOUR', 'LISNARD', 'PHILIPPE'], 'branco-153-1': ['LFI', 'ROUSSEL', 'TONDELIER', 'VILLEPIN', 'KAZIB', 'RN', 'GLUCKSMANN'],
    'rn-1-4': ['ZEMMOUR', 'RETAILLEAU', 'LISNARD', 'BERTRAND'], 'bertrand-69-1': ['ATTAL', 'PHILIPPE', 'ZEMMOUR', 'RETAILLEAU', 'LISNARD'],
    'labib-165-1': ['ARTHAUD', 'KAZIB', 'LFI', 'ROUSSEL'], 'dupontaignan-130-1': ['RN', 'ZEMMOUR', 'PHILIPPE', 'LISNARD', 'PHILIPPOT', 'BERTRAND', 'RETAILLEAU'],
    'branco-157-1': ['PHILIPPOT', 'ASSELINEAU', 'DUPONTAIGNAN', 'KAZIB', 'ARTHAUD', 'LALANNE'], 'roussel-48-1': ['GLUCKSMANN', 'DUPONTAIGNAN', 'POLONY', 'MIKOLAJCZAK', 'BRANCO', 'LFI', 'ZEMMOUR'],
    'glucksmann-23-2': ['VILLEPIN', 'BRANCO', 'LFI'], 'glucksmann-290-1': ['LFI', 'BRANCO', 'PHILIPPOT', 'ATTAL', 'RN', 'DUPONTAIGNAN'],
    'glucksmann-290-7': ['DUPONTAIGNAN', 'POLONY', 'MIKOLAJCZAK', 'BRANCO', 'ROUSSEL', 'ZEMMOUR'], 'philippe-177-4': ['RN', 'DUPONTAIGNAN', 'ZEMMOUR', 'PHILIPPOT', 'BERTRAND'],
    'rn-3-6': ['PHILIPPE', 'DUPONTAIGNAN', 'ZEMMOUR', 'PHILIPPOT', 'BERTRAND'], 'rn-1-5': ['ZEMMOUR'], 'rn-20': ['ASSELINEAU', 'ZEMMOUR'],
    'attal-321-1': ['GLUCKSMANN', 'LFI', 'MIKOLAJCZAK'], 'retailleau-30-9': ['BECHT', 'PHILIPPE'], 'lisnard-75-9': ['PHILIPPE', 'BERTRAND', 'RETAILLEAU'],
    'bertrand-65-1': ['PHILIPPE', 'LISNARD', 'RETAILLEAU'], 'villepin-192-1': ['MIKOLAJCZAK', 'PHILIPPE'], 'dupontaignan-344-7': ['PHILIPPOT', 'ASSELINEAU'],
    'arthaud-311-5': ['ROUSSEL', 'KAZIB', 'LABIB', 'TONDELIER', 'LFI'], 'philippot-137-2': ['ROUSSEL', 'GLUCKSMANN', 'BRANCO', 'ASSELINEAU', 'DUPONTAIGNAN', 'LFI'],
    'philippot-137-3': ['LFI', 'ROUSSEL', 'RN', 'KAZIB', 'TONDELIER', 'GLUCKSMANN'], 'branco-337-3': ['RN', 'DUPONTAIGNAN'],
    'mikolajczak-387-2': ['DUBUISSON', 'ROUSSEL', 'KAZIB'], 'dubuisson-400-2': ['KAZIB', 'MIKOLAJCZAK', 'ROUSSEL'], 'kazib-149-10': ['ARTHAUD', 'LABIB', 'BRANCO'],
    'philippot-140-1': ['LFI', 'RN', 'ROUSSEL', 'BECHT', 'ASSELINEAU', 'BRANCO', 'DUPONTAIGNAN'],
}

def proches_auto(mid):
    """Candidats classés sur le même point précis (hors « autres ») : à éviter en distracteur."""
    s = SUJ.get(mid)
    if not s or s[1].endswith('autres'): return set()
    out = set()
    for i, v in SUJ.items():
        if i in M and v[1] == s[1] and v[2] >= 2: out.add(M[i]['prog'])
    return out

def rng(key): return random.Random(int(hashlib.md5(key.encode()).hexdigest(), 16))

USE = __import__('collections').Counter()

def distracteurs(mid, p, niveau, enfants, interdits=()):
    ban = {p} | set(PROCHES.get(mid, [])) | set(interdits)
    auto = proches_auto(mid)
    pool = [q for q in X if q not in ban]
    if enfants:
        kp = [q for q in pool if q in CONNUS]
        if len(kp) >= 3: pool = kp
    R = rng(mid)
    noise = {q: R.random() for q in pool}
    dx = lambda q: abs(X[q] - X[p])
    fam = set().union(*[f for f in FAM if p in f]) - {p}
    use = lambda q: USE[q] / 6 + noise[q] * 2
    if niveau == 1:
        cand = sorted([q for q in pool if dx(q) >= 3.5], key=lambda q: (q in auto, use(q) + (0 if q in CONNUS else 1.5)))
        out = cand[:3]
        if len(out) < 3: out += [q for q in sorted(pool, key=lambda q: -dx(q)) if q not in out][:3 - len(out)]
    elif niveau == 3:
        cand = sorted(pool, key=lambda q: (q in auto, q not in fam, round(dx(q)) + use(q) / 2))
        out = cand[:3]
    else:  # niveau 2 : un proche, deux lointains
        near = sorted([q for q in pool if dx(q) <= 2.5], key=lambda q: (q in auto, q not in fam, use(q)))
        far = sorted([q for q in pool if dx(q) >= 3.5], key=lambda q: (q in auto, use(q)))
        out = near[:1] + far[:2]
        if len(out) < 3: out += [q for q in sorted(pool, key=lambda q: (q in auto, use(q))) if q not in out][:3 - len(out)]
    for q in out: USE[q] += 1
    return out

def mots(t): return {w for w in re.findall(r"[a-zàâçéèêëîïôûùüœ0-9]{5,}", t.lower())}

def critique(mid, texte, idx=None):
    f = F.get(mid)
    if not f or not f.get('critiques'): return None
    cs = [c for c in f['critiques'] if c.get('url') and c.get('media')]
    if not cs: return None
    if idx is not None: c = cs[idx]
    else:
        mt = mots(texte)
        c = max(cs, key=lambda c: (len(mots(c['texte']) & mt) * 40 - max(0, len(c['texte']) - 160)))
    return {k: c[k] for k in ('qui', 'camp', 'texte', 'media', 'url')}

def reponse(mid, crit, idx=None):
    f = F.get(mid)
    if not f or not f.get('reponses'): return None
    rs = f['reponses']
    if idx == -1: return None
    if idx is not None: r = rs[idx]
    else:
        ct = mots(crit['texte']) if crit else set()
        r = max(rs, key=lambda r: ((crit and r['url'] == crit['url']) * 80 + len(mots(r['texte']) & ct) * 30 - max(0, len(r['texte']) - 200)))
    return {k: r[k] for k in ('qui', 'texte', 'media', 'url')}

OFFICIELS = {'www.lavenirencommun.org', 'rassemblementnational.fr', 'www.edouardphilippe.fr', 'attalpresident.fr',
             'place-publique.eu', 'www.avecretailleau.fr', 'www.nousfrance.fr', 'www.unenouvelleenergie.fr',
             'lesecologistes.fr', 'delphinebatho.fr', 'www.lutte-ouvriere.org', 'www.debout-la-france.fr',
             'les-patriotes.fr', 'upr.fr', 'anasse2027.fr', 'ruches.org', 'natachapolony2027.fr',
             'npa-revolutionnaires.org', 'lafrancehumaniste.fr', 'parti-equinoxe.fr', 'dubuisson2027.fr'}
def source(mid):
    u = M[mid]['url']; host = urlparse(u).netloc
    if host in OFFICIELS: t = 'Programme officiel'
    elif host == 'www.wikiglucksmann.fr': t = 'wikiglucksmann.fr (site de soutien, non officiel)'
    else: t = host.replace('www.', '')
    return {'t': t, 'url': u}

def resume_court(mid):
    f = F.get(mid)
    if not f or not f.get('resume'): return ''
    r = f['resume'].split(' ; ')[0].split(' : ')[0].strip().rstrip('.')
    if r.startswith(('Faut-il', 'Peut-on')) or 'peu débattue' in r or r.endswith('?'): return ''
    return r + '.' if 30 <= len(r) <= 230 else ''

SECTION_FMT = ['Une mesure de {n}, rubrique « {s} ».', 'C\'est dans le programme de {n}, chapitre « {s} ».',
               '{n} la range dans « {s} ».', 'Programme de {n}, rubrique « {s} ».']
def explication_defaut(mid, p):
    r = resume_court(mid)
    if r: return r
    s = M[mid]['section']
    return rng(mid + 'x').choice(SECTION_FMT).format(n=nom(p), s=s)

# Sélection : id | e (= mode Famille) | texte réécrit (vide = texte original)
SEL = '''
# LFI
augmenter-les-salaires-1|e|Porter immédiatement le SMIC à 1 700 euros net et indexer les salaires sur l'inflation
garantir-une-retraite-digne-1|e|Abroger la réforme Macron à 64 ans, puis restaurer le droit à la retraite à 60 ans à taux plein pour 40 annuités de cotisations
reunir-une-assemblee-constituante-pour-passer-a-la-6e-republique-1|e|
garantir-le-droit-au-logement-1||Faire appliquer le droit inconditionnel à un hébergement d'urgence de qualité et atteindre l'objectif de « zéro sans-abri » à l'issue du quinquennat
reduire-le-temps-de-travail-et-faire-naitre-une-societe-du-temps-choisi-1|e|Rétablir immédiatement la durée légale du travail à 35 heures et passer aux 32 heures dans les métiers pénibles ou de nuit
refonder-et-ouvrir-l-enseignement-superieur-1|e|Garantir à tous les bacheliers l'accès sans sélection à la formation de leur choix en démantelant le système Parcoursup
la-bifurcation-ecologique-pour-une-societe-de-l-harmonie-1||
rompre-avec-la-maltraitance-animale-1|e|
creer-un-etat-d-urgence-sociale-1||
faire-la-revolution-fiscale-1|e|
eradiquer-la-pauvrete-1||
un-emploi-stable-pour-chacun-1||
construire-la-securite-sociale-integrale-1||
decoloniser-les-mentalites-1|e|Instaurer le 4 février comme jour férié national en mémoire des victimes de l'esclavage et de leurs luttes
organiser-la-formation-des-fonctionnaires-au-contact-du-public-et-creer-un-brevet-obligatoire-pour-les-policiers-1||Mettre en place le récépissé de contrôle d'identité par les agents de police et la gendarmerie pour lutter contre le contrôle au faciès
reconstruire-une-ecole-globale-pour-l-egalite-et-l-emancipation-1||
creer-une-conscription-ecologique-pour-le-secours-collectif-1||
addictions-et-drogues-pour-une-strategie-sanitaire-1||Légaliser et encadrer par un monopole d'État la consommation, la production et la vente de cannabis à des fins médicales et récréatives
defendre-l-espace-comme-bien-commun-de-l-humanite-1||
une-republique-de-la-souverainete-populaire-permanente-1||Instaurer le référendum d'initiative citoyenne (RIC), par lequel les citoyens peuvent révoquer des élus, proposer ou abroger une loi et modifier la Constitution
une-police-de-proximite-au-service-de-la-surete-des-citoyens-1||
la-revolution-citoyenne-dans-les-medias-1|e|
assumer-l-independance-de-la-france-dans-le-monde-1||
mettre-fin-au-pillage-economique-de-la-nation-1||
lever-les-obstacles-a-l-autonomie-des-personnes-en-situation-de-handicap-1||Assurer l'autonomie financière des personnes en situation de handicap en revalorisant l'allocation aux adultes handicapés (AAH) à hauteur du SMIC
en-finir-avec-la-souffrance-et-la-mort-au-travail-1|e|
# RN
rn-1|e|
rn-1-2||
rn-1-3|e|
rn-1-7|e|
rn-3-3||
rn-3-5|e|
rn-3-7|e|
rn-4|e|
rn-5||
rn-6|e|
rn-7-2|e|Exonérer d'impôt sur le revenu tous les jeunes actifs jusqu'à 30 ans
rn-8-3|e|
rn-9-4||
rn-11||
rn-12-2|e|
rn-15-3|e|
rn-16||
rn-cb-3||
rn-x2-2|e|
rn-x5-3|e|
rn-x7-1|e|
rn-x3-2|e|
# PHILIPPE
philippe-1-1|e|
philippe-2-1||Réduire de 250 000 le nombre de postes de fonctionnaires sur le quinquennat, grâce aux gains de productivité de l'IA.
philippe-3-1|e|
philippe-5-1|e|
philippe-5-4||
philippe-6-1|e|
philippe-7-1||
philippe-176-1||
philippe-176-2|e|
philippe-176-5||
philippe-177-3||
philippe-177-6|e|
philippe-6-5||
philippe-178-2||
philippe-180-1||
philippe-181-1||
philippe-184-1|e|
philippe-184-2|e|
philippe-185-2|e|
philippe-190-5||
# ATTAL
attal-321-2||[Le candidat] s'engage à n'augmenter aucun impôt pendant le quinquennat, alors qu'il propose 150 milliards d'euros d'économies.
attal-321-3||Introduire un véritable pilier de capitalisation dans le système de retraite, à côté de la répartition.
attal-321-4|e|Remplacer le Code du travail par une Constitution du travail d'une cinquantaine de pages.
attal-321-6||Augmenter de 250 € nets par mois le salaire médian dès le début 2027, en supprimant des cotisations qui pèsent sur le travail.
attal-321-9||Supprimer le plafond d'heures supplémentaires fixé par le Code du travail, aujourd'hui de 220 heures par an et par salarié à défaut d'accord collectif.
attal-322-3|e|Créer un ministère de l'Eau, chargé de coordonner tous les acteurs et d'apaiser la gestion de la ressource en eau.
attal-322-5||Sécuriser le programme de 14 EPR, avec l'objectif d'atteindre un réacteur construit par an.
attal-323-1||Instaurer la comparution immédiate pour les mineurs récidivistes.
attal-323-2||Créer un délit de maintien illicite : les préfets pourront ordonner directement l'expulsion, sans dépendre des lenteurs judiciaires.
attal-323-9||Supprimer le juge de l'application des peines ainsi que les remises automatiques de peine.
attal-324-1|e|Créer des États-Unis d'Europe par un premier référendum européen, organisé en même temps dans tous les pays qui ont vocation à les intégrer.
attal-325-1|e|Que chaque Français dispose d'un assistant médical IA, en appui des médecins, sans les remplacer.
attal-15-1|e|Viser moins de 20 élèves par classe, comme dans les meilleurs systèmes éducatifs européens.
attal-15-2|e|Soumettre aux Français, par référendum, l'interdiction des réseaux sociaux pour les moins de 15 ans.
attal-15-3|e|Rétablir un certificat d'études à la fin du CM2, nécessaire pour entrer au collège.
attal-15-6|e|Augmenter les professeurs de 200 euros nets par mois dès la rentrée 2027, et jusqu'à 500 euros nets en milieu de carrière.
attal-15-12|e|Généraliser à l'enseignement des mathématiques la méthode de Singapour, qui fait passer l'élève du concret à l'abstrait.
attal-9-3||Une immigration choisie par système à points, inspirée du système canadien : offre d'emploi stable, logement, parler français, respecter nos valeurs.
attal-326-1|e|
attal-326-4||Inscrire dans la Constitution un principe de rapidité : deux mois maximum pour répondre aux porteurs de projets. Passé ce délai, le silence vaudra accord.
attal-326-5||Instaurer chaque année, à date fixe, une journée référendaire : les Français répondront à plusieurs questions à choix multiples sur les grands choix du pays.
# GLUCKSMANN
glucksmann-304-1|e|
glucksmann-298-4|e|
glucksmann-292-3||
glucksmann-25-2||Proposer d'étendre la dissuasion nucléaire française aux autres pays de l'Union européenne, en gardant la souveraineté française sur la décision d'emploi.
glucksmann-21-1||
glucksmann-21-4|e|
glucksmann-295-1||Sortir de la dépendance aux GAFAM en 5 ans, en créant un fonds souverain européen pour investir dans les alternatives numériques libres et européennes.
glucksmann-295-2|e|
glucksmann-295-4||Supprimer l'article 16 de la Constitution (pouvoirs exceptionnels du Président en temps de crise).
glucksmann-296-2|e|
glucksmann-296-3||
glucksmann-298-2||
glucksmann-300-9|e|
glucksmann-19-2|e|
glucksmann-300-13||
glucksmann-304-3|e|Rendre l'État exemplaire : flottes des administrations à l'électrique, et le train plutôt que l'avion pour les ministres.
glucksmann-26-2||
glucksmann-25-6|e|Reconnaître enfin un État palestinien aux côtés d'Israël.
# RETAILLEAU
retailleau-30-1||Baisser les cotisations de 30 milliards d'euros par an. La moitié revient directement aux salariés, soit environ 500 euros nets par an au salaire médian.
retailleau-29-1||Instaurer un seuil « zéro cotisation » à partir de 1 623 heures par an : au-delà, plus aucune cotisation sociale, ni salariale ni patronale.
retailleau-30-3||Créer un Compte social unique : chaque adulte aura un compte retraçant toutes les aides non contributives qu'il perçoit, avec un plafond national.
retailleau-30-4|e|Fusionner douze dispositifs en un Revenu familial de 240 euros par enfant, versé chaque mois à tous, dès le premier enfant.
retailleau-30-5||Partir dès 63 ans sera un droit. À 65 ans, le taux plein sera garanti à tous, quels que soient les trimestres cotisés ou validés.
retailleau-30-7||Créer un Revenu d'incitation à l'activité en remplacement du RSA, de la prime d'activité et de l'allocation de solidarité spécifique.
retailleau-356-1||Supprimer le principe de précaution tel qu'il figure dans la Charte de l'environnement, par une révision constitutionnelle soumise au référendum.
retailleau-356-2|e|[Pour les centrales nucléaires,] fixer d'emblée un horizon de 80 ans.
retailleau-357-1|e|Inscrire dans la Constitution le droit à la sécurité, à égalité avec les libertés fondamentales.
retailleau-27-1|e|Supprimer le droit du sol sous toutes ses formes et préserver le droit du sang.
retailleau-358-5|e|Ouvrir le référendum législatif à tout sujet, sans exception.
retailleau-358-6||Un « dernier mot démocratique » : lorsque le Conseil constitutionnel censurera une loi, le Président pourra en appeler au peuple, ou au Congrès, pour désavouer cette décision.
retailleau-358-9|e|Supprimer la carte scolaire.
retailleau-359-1|e|Instaurer un examen d'entrée en sixième qui déterminera l'affectation du collégien dans des groupes de niveau.
retailleau-359-2|e|Rétablir la note chiffrée, claire et lisible.
retailleau-359-3|e|Créer un réseau d'internats disciplinaires, au moins un par académie.
retailleau-26-1||Doubler le coût du titre de séjour, porter la taxe de naturalisation à 1000 euros et rendre payantes les demandes de réexamen de l'asile.
retailleau-360-1||Abaisser le seuil du référendum d'initiative partagée d'un dixième à un vingtième du corps électoral, soit environ 2,5 millions de citoyens.
# ZEMMOUR
zemmour-35-2||
zemmour-36-1|e|
zemmour-36-2|e|
zemmour-38-1|e|Pas de hausse du Smic, mais une baisse de la CSG pour les travailleurs modestes
zemmour-38-2|e|
zemmour-39-1|e|
zemmour-40-1||
zemmour-42-1|e|
zemmour-43-1|e|
zemmour-34-3|e|
zemmour-34-5||
zemmour-171-1||
zemmour-42-2|e|
zemmour-172-1|e|
# ROUSSEL
roussel-44-1|e|
roussel-45-2||Augmenter de 5 % les salaires et pensions sous 2 500 € net et indexer les salaires sur l'inflation
roussel-46-1|e|
roussel-47-1|e|
roussel-49-1||
roussel-50-1|e|
roussel-51-1|e|
roussel-52-1|e|
roussel-53-1||
roussel-175-1|e|
roussel-45-3|e|Augmenter le Smic à 2 200 € brut
roussel-46-2|e|Aucune pension inférieure au Smic revalorisé
# BERTRAND
bertrand-65-2|e|
bertrand-65-3||
bertrand-65-4||Dans les entreprises de plus de 250 salariés, il ne pourra plus y avoir de versement de dividendes aux actionnaires s'il n'y a pas un plus accordé aux salariés.
bertrand-332-1|e|Je préfère le photovoltaïque que ces satanées éoliennes, je l'ai toujours dit.
bertrand-333-1|e|
bertrand-333-2|e|
bertrand-333-4|e|
bertrand-333-6||
bertrand-334-1|e|
bertrand-334-2||
bertrand-72-1|e|
bertrand-72-3||
bertrand-68-4||
bertrand-336-2|e|
bertrand-336-3|e|
bertrand-336-4||
# LISNARD
lisnard-75-2||Instaurer un contrat de travail unique pour les nouveaux emplois, fusionnant CDI et CDD, avec des indemnités de licenciement progressives.
lisnard-75-3||Un système de charges patronales négatives pour les embauches de personnes au RSA depuis plus de 2 ans.
lisnard-75-7||Supprimer les charges pour les employeurs à domicile au niveau du SMIC.
lisnard-75-4||Un socle de pension minimale par répartition pour tous les retraités dès 65 ans, complété par un minimum-vieillesse à 1000 euros par mois.
lisnard-367-3||Autoriser les nouvelles techniques génomiques (NTG) et l'usage raisonné des phytosanitaires sur base scientifique.
lisnard-367-4||Supprimer l'interdiction de location des passoires thermiques et la remplacer par un bonus-malus incitatif.
lisnard-368-3|e|Permettre aux communes volontaires d'armer leur police municipale.
lisnard-368-5||Face à l'islamisme : interdiction des Frères musulmans, contrôle des écoles hors contrat, expulsion des prêcheurs radicaux, interdiction du voile à l'université.
lisnard-370-3|e|Créer un consortium pharmaceutique européen, sur le modèle d'Airbus, pour relocaliser les chaînes de valeur.
lisnard-80-1||Instaurer progressivement un chèque-éducation : un financement public équivalent, que la famille choisisse l'enseignement public ou privé.
lisnard-80-4|e|Étendre l'initiation au grec, au latin et à la philosophie dès le primaire.
lisnard-81-2|e|
lisnard-81-13||
lisnard-371-4|e|Le premier jour, nommer un gouvernement de douze ministres, pour décider plus vite.
lisnard-371-6|e|Toute nouvelle norme imposera la suppression de deux normes de rang équivalent.
lisnard-75-10||Faire évoluer [les régimes de retraite, au-delà d'une pension minimale,] vers la capitalisation, à partir des cotisations obligatoires des salariés et des employeurs.
# TONDELIER
tondelier-87-1|e|
tondelier-362-2|e|
tondelier-362-3|e|Réduire la vitesse maximale des véhicules thermiques à 110 km/h sur autoroute.
tondelier-362-4|e|Atteindre 21 % d'agriculture bio en 2030, 25 % en 2032 et 100 % à la fin du siècle.
tondelier-362-5|e|Doubler le kilométrage de voies cyclables continues en 3 ans pour atteindre 120 000 km en 2032.
tondelier-362-6||Un moratoire sur les grands projets inutiles et imposés comme le canal Seine-Nord Europe, l'autoroute A69, le TGV Lyon-Turin et les extensions d'aéroport.
tondelier-363-3||Limiter la surpopulation carcérale par un numerus clausus.
tondelier-363-4|e|
tondelier-363-5||
tondelier-363-6||
tondelier-91-6||Consacrer les 140 milliards d'avoirs russes gelés dans les banques européennes à des réparations de guerre.
tondelier-364-1||Interdire l'ensemble des polluants éternels (PFAS) et des perturbateurs endocriniens, immédiatement pour la nourriture, le textile et les produits de beauté.
tondelier-364-4|e|
tondelier-364-6||Limiter les dépassements d'honoraires des spécialistes à 50 % du tarif de la Sécurité sociale, et les interdire pour la moitié des ménages les moins aisés.
tondelier-364-15|e|
tondelier-365-1||
tondelier-89-6||Démanteler l'agence Frontex et créer une agence chargée de la protection des droits fondamentaux des personnes migrantes.
tondelier-366-2||
tondelier-366-5||
tondelier-366-27|e|
tondelier-362-8|e|
tondelier-364-24|e|
# BECHT
becht-109-1||
becht-110-1||
becht-111-1||
becht-111-2||
becht-112-1||
becht-113-1||
becht-114-1||
becht-115-1||
# BATHO
batho-327-1||J'appliquerai une nouvelle boussole : l'empreinte écologique et un indice de santé sociale qui mesure la qualité de vie.
batho-328-5||
batho-329-1||
batho-119-1||
batho-330-2||
batho-330-4||
batho-330-5||
batho-330-6||
batho-121-1||
batho-331-5||J'appliquerai une règle d'or de la constance pour que les normes ne changent pas en permanence.
# ARTHAUD
arthaud-311-2||Expropriation sans indemnité ni rachat de leurs actionnaires, en commençant par ceux de l'industrie pétrolière et des industries de guerre !
arthaud-124-2||
arthaud-311-4||
arthaud-311-12||
arthaud-311-15||
arthaud-313-1||
arthaud-314-2||Troupes françaises, hors d'Afrique !
arthaud-315-1||La levée des brevets sur les vaccins serait essentielle pour permettre aux pays les plus pauvres d'y avoir accès.
arthaud-315-2||
arthaud-315-3||
arthaud-126-1||
arthaud-311-10||
# DUPONTAIGNAN
dupontaignan-344-1||Réserver 75 % de la commande publique à des produits fabriqués en France, en privilégiant les PME.
dupontaignan-344-2|e|Baisser de 40 centimes le prix des carburants.
dupontaignan-344-4||Doter chaque nouveau-né français d'un capital de 10 000 euros, bloqué jusqu'à sa retraite et géré par un fonds public inspiré du fonds souverain norvégien.
dupontaignan-344-9|e|Financer la moitié du coût du permis de conduire en échange d'un travail d'intérêt général dans une collectivité.
dupontaignan-345-3||
dupontaignan-345-5||
dupontaignan-345-49|e|
dupontaignan-346-4||
dupontaignan-346-6||Créer 40 000 places de prison nouvelles, dont 20 000 par réhabilitation de casernes désaffectées.
dupontaignan-131-11|e|
dupontaignan-348-1|e|
dupontaignan-348-3|e|
dupontaignan-348-4||
dupontaignan-348-45|e|
dupontaignan-348-64|e|
dupontaignan-349-2||
dupontaignan-349-4|e|
dupontaignan-349-16|e|
dupontaignan-345-4||Lutter contre l'obsolescence programmée : contrôles et sanctions allant jusqu'à l'interdiction du produit sur le sol français.
# PHILIPPOT
philippot-137-4||
philippot-137-6||Garantir l'argent liquide et refuser l'euro numérique.
philippot-350-3||En finir avec les éoliennes sur terre et en mer.
philippot-350-6||
philippot-351-6||Alourdir les peines des pédocriminels et rendre la castration chimique automatique en cas de récidive.
philippot-351-11||
philippot-134-1||
philippot-352-3||
philippot-352-4||
philippot-352-14||
philippot-352-19|e|
philippot-353-1||
philippot-353-4||
philippot-355-1||Inéligibilité à vie et interdiction de toute charge publique pour les élus condamnés définitivement pour corruption.
philippot-355-3||
# ASSELINEAU
asselineau-144-1||
asselineau-144-3||Établir immédiatement un contrôle des changes et des mouvements de capitaux, contre l'évasion fiscale et les délocalisations.
asselineau-316-2||Exempter de TVA les denrées alimentaires vendues en circuit court ou coopératif, et les produits français bio ou de permaculture.
asselineau-316-4||Un moratoire de 5 ans sur la création de zones commerciales en périphérie des villes de moins de 30 000 habitants.
asselineau-316-5||
asselineau-316-6||
asselineau-317-5||
asselineau-140-3||
asselineau-141-1||Le Frexit : sortie unilatérale de l'UE, de l'euro et de l'OTAN en activant l'article 50 du traité sur l'Union européenne.
asselineau-318-1||
asselineau-318-6||Un « plan crèches » pour construire 150 000 places de crèches en 5 ans.
asselineau-320-3||
asselineau-320-4||
asselineau-320-6||
asselineau-320-15||
# KAZIB
kazib-149-1||
kazib-147-1||
kazib-149-3||
kazib-149-4||
kazib-149-6||
kazib-149-7||
kazib-149-12||
kazib-149-18||
kazib-380-4||
kazib-381-1||
kazib-384-1||
kazib-384-3||Élection directe des juges et généralisation des procès avec jurés populaires.
kazib-382-1||
kazib-380-3||
# BRANCO
branco-337-1||Le gouverneur de la Banque de France sera élu, et le circuit du Trésor sera rétabli.
branco-337-5||
branco-337-12||
branco-337-40||
branco-339-1||
branco-339-6||Réaffirmer le droit à l'encellulement individuel, mais adopter un plan pénitentiaire avec des cellules collectives (6 à 12 personnes).
branco-340-3||
branco-340-4||Un référendum proposant un service militaire obligatoire pour tous, avec options civile et militaire.
branco-340-5||Produire 1 million de drones par an d'ici 2032, extensible à 5 millions en cas d'affrontement armé.
branco-343-3||
branco-343-4||
branco-343-23||
branco-341-32||
branco-154-36||
branco-343-16||
# POLONY
polony-158-2||La taxe flottante sur les produits pétroliers : quand les prix de l'essence montent, les taxes baissent.
polony-405-1||Quand l'Union européenne essaye de nous expliquer qu'il faut privatiser nos barrages, c'est non. Et on renationalise EDF.
polony-406-1||
polony-160-1||Comptabiliser autre chose que le temps passé devant les élèves et, en échange, augmenter les salaires des professeurs de 20 à 30 %.
polony-408-4||Quoi qu'il arrive, l'institution soutiendra les professeurs, et aucun parent ne pourra contester la décision d'un professeur.
polony-408-7||
polony-159-1||La priorité française dans la commande publique.
polony-405-2||
# LALANNE
lalanne-161-1||
lalanne-162-1||
lalanne-163-1||
# LABIB
labib-164-1||
labib-385-2||
labib-385-4||Il faut contrôler les marges de Total, Carrefour, Leclerc et des autres entreprises de la grande distribution.
labib-385-6||Suppression de la TVA et des taxes sur les carburants, remplacées par un impôt fortement progressif sur les revenus et les bénéfices des grandes entreprises.
labib-385-7||Annulation de la dette pour mettre fin à la rente des financiers.
labib-386-1||
labib-386-3||Exigeons l'arrêt du fichage des populations et de l'utilisation de technologies de surveillance comme les drones.
# RINER
riner-168-1||
riner-169-1||
# VILLEPIN
villepin-203-3|e|
villepin-209-1||Éteindre tous les privilèges fiscaux et les niches sociales et fiscales, par paliers sur cinq ans, avec une loi d'extinction de « Nuit du Quatre Août ».
villepin-209-2|e|Un big bang fiscal : passer de plus de 400 taxes à seulement neuf impôts.
villepin-219-2||
villepin-222-2|e|Abaisser le droit de vote à 16 ans.
villepin-236-1||Produire 500 000 logements par an, sans toujours construire à neuf.
villepin-253-1||Des bourses d'autonomie-jeunesse de 400 euros par mois pour les 18-25 ans, sur projet d'études ou d'entreprise, remboursables à taux zéro.
villepin-283-1|e|Créer un statut des artistes assurant aux créateurs un revenu garanti de 1 000 euros par mois.
villepin-241-1|e|
villepin-195-1|e|
villepin-266-1|e|
villepin-227-1||Créer un conseil de sécurité européen avec les États membres volontaires, en principe l'Allemagne, l'Espagne, l'Italie et la Pologne.
# MIKOLAJCZAK
mikolajczak-388-2||Une Chambre citoyenne pour l'écologie, avec un droit de veto sur les lois votées, pour obliger à réexaminer une loi contraire à ses orientations.
mikolajczak-388-6||80 % des recettes de la taxe carbone sont redistribués aux ménages sous forme d'un revenu carbone mensuel.
mikolajczak-389-5||
mikolajczak-389-6||Poursuivre les expériences de sécurité sociale de l'alimentation : chaque foyer reçoit chaque mois une somme à dépenser dans des commerces conventionnés.
mikolajczak-389-8||
mikolajczak-389-13||Un président élu au jugement majoritaire, pour un mandat unique de sept ans.
mikolajczak-389-15||
mikolajczak-389-16||
mikolajczak-389-17||
mikolajczak-389-4||
# DUBUISSON
dubuisson-400-7||
dubuisson-400-8||
dubuisson-400-15||Les outre-mer doivent devenir un lieu régulier de travail présidentiel : chaque mois, plus de jours consacrés à un territoire ultramarin.
dubuisson-400-6||Supprimer la TVA supportée sur les achats communaux éligibles.
dubuisson-403-7||
dubuisson-404-2||
# AJOUTS (mesures avec fiche)
reussir-la-renovation-energetique-1|e|
etablir-la-garantie-d-emploi-1||
relancer-la-decouverte-de-l-espace-1||
l-organisation-de-l-etat-au-service-de-la-planification-ecologique-1||Créer des éco-régions pour remplacer les régions actuelles, délimitées selon les caractéristiques écologiques (bassins-versants, façades maritimes, massifs montagneux).
zemmour-35-1|e|
dupontaignan-129-1||
branco-153-1||
rn-1-4|e|
rn-1-5||
rn-7-3||
rn-3-6|e|
rn-20|e|
roussel-45-1||
bertrand-69-1||
labib-165-1||Nous revendiquons la réduction du temps de travail pour toutes et tous sans perte de salaire et l'interdiction des licenciements.
dupontaignan-130-1||
philippot-140-1||
branco-157-1||
roussel-48-1|e|
glucksmann-23-2||
glucksmann-290-1||
glucksmann-290-7||
glucksmann-20-1||
philippe-176-6||
philippe-176-7||
philippe-177-4|e|
philippe-177-5||
attal-321-8|e|Former 200 000 professionnels de la petite enfance d'ici 2030.
attal-321-1||Des taxes à l'importation ciblées sur les produits chinois vendus à perte (acier, voitures électriques, panneaux solaires).
retailleau-30-6||
retailleau-30-9||[Assurance chômage :] le refus d'une troisième offre raisonnable met fin à l'indemnisation. Limiter à six mois et plafonner l'indemnisation des ruptures conventionnelles.
lisnard-75-9||[Avant toute réforme de fond,] la norme de l'âge légal de 65 ans est un impératif national urgent pour des raisons d'équilibre financier.
bertrand-65-1|e|
bertrand-65-6||
villepin-192-1||Fixer un prix au carbone en France, et autant que possible, dans le monde.
dupontaignan-344-7||Retrouver 500 000 emplois en supprimant la directive des travailleurs détachés.
dupontaignan-344-11||
arthaud-311-5||Exigeons l'augmentation des salaires, des retraites et des pensions, le SMIC à 2 200 € et leur indexation sur l'inflation.
philippot-137-2||
philippot-137-3||Baisser l'âge de départ à la retraite. Délivrée de la menace bruxelloise, la France pourra souverainement déterminer les conditions d'accession à la retraite.
asselineau-144-2||
branco-337-4||
branco-337-3||Réforme radicale de la fiscalité de l'héritage : fin des droits de succession pour 90 % des foyers fiscaux, taxation confiscatoire à partir de 100 millions d'euros.
mikolajczak-387-2||L'octroi d'aides publiques aux entreprises est soumis à des conditions : absence de condamnations pour atteintes à l'environnement, fraude fiscale, activités en France, etc.
dubuisson-400-2||Les aides publiques aux entreprises seront supprimées, en contrepartie d'un allègement de charges fiscales et sociales.
'''

# Pièges : la mesure de A ; les distracteurs incluent B, qui propose une idée proche (vérifiée dans les données).
# (id de la mesure, texte réécrit ou '', [3 distracteurs], niveau, explication, [ids des mesures citées])
PIEGES = [
 ('rn-6', "Renationaliser les autoroutes pour baisser de 15 % les péages.", ['LFI', 'ROUSSEL', 'TONDELIER'], 2,
  "Piège : La France insoumise veut aussi revenir sur la privatisation des autoroutes, et Juan Branco exproprier les compagnies d'autoroutes.",
  ['mettre-fin-au-pillage-economique-de-la-nation-1', 'branco-338-18']),
 ('villepin-278-1', "Nationaliser les autoroutes : les reprendre en régie directe à la fin des concessions, entre 2031 et 2036.", ['RN', 'LFI', 'ROUSSEL'], 3,
  "Piège : le RN veut aussi renationaliser les autoroutes, et LFI revenir sur leur privatisation.",
  ['rn-6', 'mettre-fin-au-pillage-economique-de-la-nation-1']),
 ('branco-338-26', '', ['RN', 'DUPONTAIGNAN', 'ZEMMOUR'], 3,
  "Piège : le RN et Nicolas Dupont-Aignan veulent aussi supprimer les ZFE.",
  ['rn-x3-2', 'dupontaignan-345-10']),
 ('asselineau-316-6', "Interdire les élevages en batterie et industriels de type « ferme de 1 000 vaches ».", ['LFI', 'TONDELIER', 'BATHO'], 2,
  "Piège : La France insoumise veut aussi interdire les fermes-usines. Ici, c'est le partisan du Frexit.",
  ['rompre-avec-la-maltraitance-animale-1']),
 ('asselineau-316-5', "Interdire les pesticides dangereux pour la santé humaine et la biodiversité, tels le glyphosate, sans perte de revenus pour les agriculteurs.", ['BATHO', 'TONDELIER', 'LFI'], 2,
  "Piège : Delphine Batho veut aussi retirer immédiatement les pesticides cancérigènes et perturbateurs endocriniens. Ici, c'est l'UPR.",
  ['batho-119-1']),
 ('roussel-51-1', '', ['ZEMMOUR', 'RN', 'RETAILLEAU'], 2,
  "Piège : Éric Zemmour veut aussi une nouvelle génération de réacteurs, et le RN relancer le nucléaire.",
  ['zemmour-39-1', 'rn-12-3']),
 ('branco-338-3', "Construction de 14 EPR 2.", ['ATTAL', 'RETAILLEAU', 'RN'], 3,
  "Piège : Gabriel Attal veut aussi sécuriser un programme de 14 EPR. Le même chiffre, à l'autre bout de l'échiquier.",
  ['attal-322-5']),
 ('zemmour-40-1', '', ['LFI', 'ROUSSEL', 'GLUCKSMANN'], 2,
  "Piège : La France insoumise et Fabien Roussel veulent aussi quitter le commandement intégré de l'OTAN. Éric Zemmour y ajoute plus de budget pour la défense.",
  ['assumer-l-independance-de-la-france-dans-le-monde-1', 'roussel-53-1']),
 ('villepin-193-2', "Rétablir l'Impôt sur la Fortune, suivant un barème proche de celui de 2016, en exonérant les biens professionnels.", ['ROUSSEL', 'LFI', 'TONDELIER'], 2,
  "Piège : Fabien Roussel et La France insoumise veulent aussi rétablir l'ISF.",
  ['roussel-44-1', 'faire-la-revolution-fiscale-3']),
 ('rn-11', '', ['LFI', 'GLUCKSMANN', 'TONDELIER'], 2,
  "Piège : La France insoumise propose aussi le RIC, et Raphaël Glucksmann comme Marine Tondelier la proportionnelle.",
  ['une-republique-de-la-souverainete-populaire-permanente-1', 'glucksmann-295-3', 'tondelier-366-4']),
 ('rn-9-4', '', ['LFI', 'ROUSSEL', 'KAZIB'], 2,
  "Piège : LFI veut la retraite à 60 ans pour 40 annuités, et Fabien Roussel revenir à 60 ans. Le RN, lui, vise les carrières commencées avant 20 ans.",
  ['garantir-une-retraite-digne-1', 'roussel-46-1']),
 ('glucksmann-291-1', "Conforter le rôle du nucléaire, énergie pilotable et décarbonée, en assurant la sûreté des centrales existantes et la construction à temps de nouvelles unités.", ['ATTAL', 'RETAILLEAU', 'ZEMMOUR'], 2,
  "Piège : Gabriel Attal veut un programme de 14 EPR et Bruno Retailleau six EPR2. La gauche n'est pas toute antinucléaire.",
  ['attal-322-5', 'retailleau-356-3']),
 ('asselineau-144-1', '', ['LFI', 'ROUSSEL', 'KAZIB'], 2,
  "Piège : LFI veut le Smic à 1 700 € net et Fabien Roussel à 2 200 € brut. Le Frexiteur François Asselineau promet lui aussi sa hausse.",
  ['augmenter-les-salaires-1', 'roussel-45-3']),
 ('branco-339-5', "Fin du modèle Badinter : peines réelles, exécution des peines courtes.", ['PHILIPPE', 'RN', 'RETAILLEAU'], 3,
  "Piège : Édouard Philippe veut aussi des peines de prison courtes dès la première infraction.",
  ['philippe-177-2']),
 ('branco-154-3', "Accroître la sélection à l'entrée en lycée, conditionnée à un brevet devenu obligatoire et centré sur la maîtrise des fondamentaux.", ['DUPONTAIGNAN', 'RETAILLEAU', 'ZEMMOUR'], 3,
  "Piège : Nicolas Dupont-Aignan veut aussi réserver l'accès au lycée à l'obtention du brevet.",
  ['dupontaignan-348-4']),
 ('branco-154-32', '', ['RETAILLEAU', 'ATTAL', 'LISNARD'], 3,
  "Piège : Bruno Retailleau veut aussi un examen d'entrée en sixième, pour répartir les élèves en groupes de niveau.",
  ['retailleau-359-1']),
 ('branco-154-25', '', ['DUPONTAIGNAN', 'ZEMMOUR', 'RN'], 3,
  "Piège : Nicolas Dupont-Aignan propose exactement la même ligne, mot pour mot.",
  ['dupontaignan-348-31']),
 ('branco-338-2', '', ['RN', 'PHILIPPOT', 'DUPONTAIGNAN'], 3,
  "Piège : le RN, Florian Philippot et Nicolas Dupont-Aignan veulent aussi sortir du marché européen de l'électricité.",
  ['rn-12-4', 'philippot-350-1', 'dupontaignan-131-2']),
 ('branco-340-4', "Un référendum proposant un service militaire obligatoire pour tous, avec options civile et militaire.", ['PHILIPPE', 'RETAILLEAU', 'ZEMMOUR'], 2,
  "Piège : Édouard Philippe veut aussi rétablir un service national obligatoire, avec une option militaire et des options civiles.",
  ['philippe-178-2']),
 ('glucksmann-300-13', '', ['PHILIPPE', 'RETAILLEAU', 'BERTRAND'], 2,
  "Piège : Édouard Philippe veut aussi un service national obligatoire et universel. L'idée d'obliger les jeunes séduit des deux côtés.",
  ['philippe-178-2']),
 ('philippe-6-5', '', ['LISNARD', 'ZEMMOUR', 'RN'], 3,
  "Piège : David Lisnard veut aussi revenir sur l'accord franco-algérien de 1968.",
  ['lisnard-81-1']),
 ('philippe-190-5', '', ['RN', 'ZEMMOUR', 'RETAILLEAU'], 2,
  "Piège : le RN et Bruno Retailleau veulent supprimer le droit du sol partout. Édouard Philippe le vise à Mayotte.",
  ['rn-1-7', 'retailleau-27-1']),
 ('philippe-7-1', '', ['ZEMMOUR', 'RN', 'RETAILLEAU'], 2,
  "Piège : Éric Zemmour veut aussi réduire fortement l'immigration légale, avec des quotas annuels.",
  ['zemmour-35-1']),
 ('attal-323-1', "Instaurer la comparution immédiate pour les mineurs récidivistes.", ['RN', 'ZEMMOUR', 'RETAILLEAU'], 2,
  "Piège : le RN veut aussi permettre la comparution immédiate des mineurs. Gabriel Attal veut finir sa propre loi, interrompue par la dissolution.",
  ['rn-x2-2']),
 ('attal-323-5', "Instaurer la perpétuité réelle pour les auteurs de viols en série et les prédateurs sexuels les plus dangereux.", ['RN', 'ZEMMOUR', 'DUPONTAIGNAN'], 2,
  "Piège : le RN et Nicolas Dupont-Aignan veulent aussi une perpétuité réelle.",
  ['rn-3-7', 'dupontaignan-346-4']),
 ('philippe-177-1', '', ['RN', 'ZEMMOUR', 'DUPONTAIGNAN'], 2,
  "Piège : le RN et Éric Zemmour veulent aussi rétablir les peines planchers.",
  ['rn-3-1', 'zemmour-36-1']),
 ('rn-16', '', ['LFI', 'ROUSSEL', 'GLUCKSMANN'], 2,
  "Piège : LFI et Fabien Roussel veulent aussi taxer la fortune, en rétablissant l'ISF. Le RN, lui, vise la fortune financière, pas l'immobilier.",
  ['faire-la-revolution-fiscale-3', 'roussel-44-1']),
 ('rn-x4-2', '', ['LFI', 'GLUCKSMANN', 'ROUSSEL'], 2,
  "Piège : LFI veut aussi annuler les réformes Macron de l'assurance chômage, et Raphaël Glucksmann l'abroger.",
  ['retablir-une-assurance-chomage-protectrice-1', 'glucksmann-293-18']),
 ('bertrand-334-2', '', ['DUPONTAIGNAN', 'PHILIPPOT', 'ASSELINEAU'], 3,
  "Piège : Nicolas Dupont-Aignan veut aussi relancer un partenariat avec la Russie.",
  ['dupontaignan-131-3']),
 ('philippot-354-9', '', ['TONDELIER', 'LABIB', 'LFI'], 2,
  "Piège : Marine Tondelier veut aussi démanteler Frontex, et Selma Labib s'y opposer. Pour des raisons opposées : Florian Philippot veut quitter l'UE.",
  ['tondelier-89-6', 'labib-386-1']),
 ('philippot-350-12', '', ['TONDELIER', 'BATHO', 'LFI'], 2,
  "Piège : Marine Tondelier vise 100 % de bio à la fin du siècle, et Delphine Batho des aides réservées au bio. Ici, c'est le partisan du Frexit.",
  ['tondelier-362-4', 'batho-328-1']),
 ('dupontaignan-347-5', "Revaloriser l'AAH d'environ 300 euros pour les personnes en situation de handicap lourd, pour l'aligner sur le seuil de pauvreté.", ['LFI', 'TONDELIER', 'GLUCKSMANN'], 2,
  "Piège : LFI veut aussi relever l'AAH, jusqu'au niveau du SMIC, et Marine Tondelier de 250 €.",
  ['lever-les-obstacles-a-l-autonomie-des-personnes-en-situation-de-handicap-1', 'tondelier-366-2']),
 ('rn-13-2', '', ['GLUCKSMANN', 'TONDELIER', 'LFI'], 2,
  "Piège : Raphaël Glucksmann veut aussi imposer des « mesures miroirs » aux produits importés.",
  ['glucksmann-297-3']),
 ('attal-324-6', "S'opposer fermement au traité Mercosur et exiger des clauses miroir dans les accords commerciaux.", ['ROUSSEL', 'LFI', 'DUPONTAIGNAN'], 2,
  "Piège : Fabien Roussel veut aussi rejeter les accords de type UE-Mercosur.",
  ['roussel-53-1']),
 ('glucksmann-295-2', '', ['ATTAL', 'PHILIPPE', 'RETAILLEAU'], 2,
  "Piège : Gabriel Attal veut soumettre cette interdiction au référendum, et Édouard Philippe réécrire la loi. Tout le monde veut éloigner les ados des écrans.",
  ['attal-15-2', 'philippe-184-7']),
 ('riner-169-1', '', ['ATTAL', 'RETAILLEAU', 'PHILIPPE'], 3,
  "Piège : Gabriel Attal et Bruno Retailleau veulent aussi baisser les cotisations pour augmenter le net.",
  ['attal-321-6', 'retailleau-30-1']),
 ('philippot-351-1', "Recréer une police de proximité visible et permanente, avec des unités implantées dans les quartiers sensibles.", ['LFI', 'TONDELIER', 'GLUCKSMANN'], 2,
  "Piège : LFI, Marine Tondelier et Raphaël Glucksmann veulent aussi le retour de la police de proximité.",
  ['une-police-de-proximite-au-service-de-la-surete-des-citoyens-1', 'tondelier-363-1', 'glucksmann-292-1']),
 ('rn-14-1', '', ['ARTHAUD', 'LFI', 'ROUSSEL'], 2,
  "Piège : Nathalie Arthaud veut même imposer la réouverture des maternités fermées.",
  ['arthaud-315-5']),
 ('bertrand-336-4', '', ['LFI', 'GLUCKSMANN', 'TONDELIER'], 2,
  "Piège : LFI veut aussi porter la dépense publique pour la culture à 1 % (du PIB, elle).",
  ['la-bifurcation-dans-les-arts-et-la-culture-pour-un-service-public-du-progres-humain-1']),
 ('lisnard-80-6', '', ['LFI', 'TONDELIER', 'KAZIB'], 2,
  "Piège : LFI veut aussi démanteler Parcoursup, et Marine Tondelier le remplacer. Pas pour le même système : David Lisnard veut une affectation selon les résultats.",
  ['refonder-et-ouvrir-l-enseignement-superieur-1', 'tondelier-365-2']),
 ('villepin-222-2', "Abaisser le droit de vote à 16 ans.", ['LFI', 'GLUCKSMANN', 'TONDELIER'], 3,
  "Piège : LFI et Raphaël Glucksmann veulent aussi le vote à 16 ans.",
  ['une-republique-de-la-souverainete-populaire-permanente-2', 'glucksmann-295-19']),
]

# Explications écrites à la main (sinon : résumé de la fiche, ou rubrique du programme).
EXPL = {
 'polony-160-1': "Des profs payés 20 à 30 % de plus, en comptant tout leur travail et pas seulement les heures de cours.",
 'rn-1-7': "Fin du droit du sol : on ne deviendrait plus Français par la naissance en France, seulement par naturalisation.",
 'rn-3-7': "Une prison à vie sans aucune sortie possible.",
 'dupontaignan-130-1': "Des peines minimales pour toute agression contre policiers, gendarmes, pompiers, enseignants ou soignants.",
 'glucksmann-23-2': "La mixité sociale imposée aussi aux écoles privées sous contrat, financées par l'argent public.",
 'glucksmann-290-1': "Des prix minimums garantis pour que les agriculteurs vivent de leur travail.",
 'philippe-176-6': "Plus de RSA pour les délinquants condamnés, automatiquement.",
 'philippe-176-7': "Les outils de l'antiterrorisme utilisés contre les casseurs.",
 'philippe-177-4': "30 000 places de prison pour les peines courtes.",
 'attal-321-1': "Des taxes ciblées sur l'acier, les voitures électriques et les panneaux solaires chinois vendus à perte.",
 'garantir-le-droit-au-logement-1': "Objectif « zéro sans-abri » en cinq ans. Emmanuel Macron promettait déjà en 2017 de ne plus voir personne dormir dans la rue.",
 'creer-un-etat-d-urgence-sociale-1': "Bloquer les prix des produits de base et chasser la « réduflation », ces paquets qui rétrécissent sans baisser de prix.",
 'faire-la-revolution-fiscale-1': "Passer de 5 à 14 tranches d'impôt sur le revenu : plus de marches, pour faire payer davantage les plus hauts revenus.",
 'un-emploi-stable-pour-chacun-1': "Un plafond de CDD et d'intérim : 10 % dans les PME, 5 % dans les grandes entreprises.",
 'decoloniser-les-mentalites-1': "Un jour férié de plus, le 4 février, en mémoire des victimes de l'esclavage. Rare promesse de campagne qui ajoute un jour de congé.",
 'organiser-la-formation-des-fonctionnaires-au-contact-du-public-et-creer-un-brevet-obligatoire-pour-les-policiers-1': "Un reçu à chaque contrôle d'identité, pour lutter contre les contrôles au faciès.",
 'reconstruire-une-ecole-globale-pour-l-egalite-et-l-emancipation-1': "Cantine, transport, manuels, fournitures : tout gratuit à l'école publique.",
 'addictions-et-drogues-pour-une-strategie-sanitaire-1': "Légaliser le cannabis, mais avec un monopole d'État pour la production et la vente.",
 'une-republique-de-la-souverainete-populaire-permanente-1': "Le RIC, version complète : révoquer un élu, faire ou défaire une loi, changer la Constitution.",
 'une-police-de-proximite-au-service-de-la-surete-des-citoyens-1': "Retour de la police de proximité, et fin des BAC et des BRAV-M.",
 'la-revolution-citoyenne-dans-les-medias-1': "Démanteler les groupes de médias détenus par des milliardaires.",
 'mettre-fin-au-pillage-economique-de-la-nation-1': "Aéroports, autoroutes, Française des jeux : revenir sur les privatisations.",
 'lever-les-obstacles-a-l-autonomie-des-personnes-en-situation-de-handicap-1': "Porter l'allocation aux adultes handicapés au niveau du SMIC.",
 'en-finir-avec-la-souffrance-et-la-mort-au-travail-1': "Objectif : plus aucun mort au travail. Simple à dire, comme beaucoup de « zéro » de campagne.",
 'garantir-une-retraite-digne-1': "Revenir à 60 ans, c'est populaire mais cher : de 50 à 120 milliards par an selon Gilbert Cette, cité par l'Institut Montaigne.",
 'rn-8-3': "Un prêt à taux zéro pour les jeunes familles françaises, qui devient un cadeau au troisième enfant.",
 'rn-15-3': "L'uniforme au primaire et au collège, pour rétablir l'autorité à l'école.",
 'rn-x2-2': "Majorité pénale à 16 ans et comparution immédiate pour les mineurs.",
 'rn-x5-3': "Une carte Vitale biométrique, pour lutter contre la fraude.",
 'rn-x3-2': "Supprimer les zones à faibles émissions, qui interdisent les vieilles voitures dans certaines villes.",
 'philippe-2-1': "250 000 postes de fonctionnaires en moins en cinq ans, l'intelligence artificielle étant censée faire le travail.",
 'philippe-5-4': "Pas d'impôt sur le revenu pour les classes moyennes pendant les trois premières années de l'enfant.",
 'philippe-176-1': "Un « état d'urgence » spécial contre le narcotrafic, sur le modèle de l'antiterrorisme. Le candidat promet des outils « contrôlés » et limités dans le temps.",
 'philippe-176-2': "Des caméras avec intelligence artificielle pour repérer casseurs et criminels. Le bilan de l'essai des JO a été jugé « contrasté ».",
 'philippe-176-5': "Les amendes impayées seraient prises directement sur les aides sociales.",
 'philippe-177-3': "Plus de juge d'application des peines : la peine prononcée serait la peine faite.",
 'philippe-177-6': "Interdire aux magistrats d'être syndiqués.",
 'philippe-178-2': "Le retour d'un service national obligatoire, militaire ou civil, avec 250 000 réservistes.",
 'philippe-180-1': "50 milliards d'impôts en moins pour les entreprises, contre 50 milliards d'aides en moins. Donnant, donnant.",
 'philippe-181-1': "Une « règle d'or » budgétaire dans la Constitution, votée par référendum. Les référendums sont très demandés cette année.",
 'philippe-184-1': "Un « droit de savoir » : les parents pourraient vérifier le passé des adultes qui entourent leur enfant.",
 'philippe-184-2': "Les crimes sur les enfants ne seraient plus jamais trop vieux pour être jugés.",
 'philippe-185-2': "Plus de « frais de notaire » pour le premier achat d'un logement avant 35 ans.",
 'attal-321-2': "Zéro hausse d'impôt et 150 milliards d'économies. Toute la question est : où.",
 'attal-321-3': "Ajouter un étage de capitalisation à la retraite par répartition.",
 'attal-321-4': "Remplacer le gros Code du travail par une « Constitution du travail » d'une cinquantaine de pages.",
 'attal-321-6': "250 € nets de plus par mois au salaire médian, en supprimant des cotisations.",
 'attal-321-9': "Supprimer la limite de 220 heures supplémentaires par an.",
 'attal-322-3': "Un ministère rien que pour l'eau. La campagne aime créer des ministères.",
 'attal-322-5': "14 EPR, au rythme d'un réacteur construit par an.",
 'attal-323-2': "Un délit de « maintien illicite » : les préfets pourraient ordonner l'expulsion directement, sans attendre la justice.",
 'attal-323-9': "Supprimer le juge de l'application des peines et les remises de peine automatiques.",
 'attal-324-1': "Des États-Unis d'Europe, lancés par un référendum dans tous les pays à la fois.",
 'attal-325-1': "Un assistant médical à base d'IA pour chaque Français, qui aide les médecins sans les remplacer.",
 'attal-15-1': "Moins de 20 élèves par classe, comme dans les meilleurs pays d'Europe.",
 'attal-15-2': "Interdire les réseaux sociaux aux moins de 15 ans, mais en demandant d'abord leur avis aux Français.",
 'attal-15-3': "Le retour du certificat d'études : il faudrait le réussir pour entrer au collège, sinon une année « passerelle ».",
 'attal-15-6': "200 € nets de plus par mois pour les profs dès 2027, jusqu'à 500 € en milieu de carrière.",
 'attal-15-12': "La « méthode de Singapour » pour les maths : on part du concret pour aller vers l'abstrait.",
 'attal-9-3': "Une immigration « à points », à la canadienne.",
 'attal-326-1': "Moins d'élus : 350 députés au lieu de 577, et 200 sénateurs au lieu de 348.",
 'attal-326-4': "Si l'administration ne répond pas en deux mois, c'est oui.",
 'attal-326-5': "Une journée de référendum chaque année, avec un questionnaire à choix multiples. Comme ce jeu, mais pour de vrai.",
 'glucksmann-304-1': "Ajouter « écologique » à la liste : indivisible, laïque, démocratique, sociale… et écologique.",
 'glucksmann-298-4': "Un million de pompes à chaleur à 1 € par jour.",
 'glucksmann-292-3': "Sur le cannabis, pas de décision tout de suite : une convention citoyenne en débattra.",
 'glucksmann-25-2': "Partager la protection de la bombe atomique française avec les autres pays de l'Union, mais garder le bouton.",
 'glucksmann-21-1': "Une force européenne pour secourir les bateaux de migrants en détresse.",
 'glucksmann-21-4': "Abroger la loi immigration votée en 2024.",
 'glucksmann-295-1': "Se passer de Google, Apple, Facebook et compagnie en cinq ans, grâce à un fonds européen.",
 'glucksmann-295-4': "Supprimer l'article 16, qui donne au Président des pouvoirs exceptionnels en cas de crise grave.",
 'glucksmann-296-2': "Taxer davantage l'avion, et viser les jets privés et les yachts.",
 'glucksmann-296-3': "Un Livret A au plafond doublé, rémunéré à 2,5 %, pour prêter aux collectivités.",
 'glucksmann-298-2': "Un chèque énergie de 500 € pour six millions de familles dès l'élection, et de 200 € pour dix millions d'autres.",
 'glucksmann-300-9': "Des colonies de vacances pour tous les enfants.",
 'glucksmann-19-2': "Au moins 1 000 € par mois pour les stages de plus de deux mois.",
 'glucksmann-304-3': "Des ministres qui prennent le train plutôt que l'avion. Une promesse que les électeurs pourront vérifier sur le quai.",
 'glucksmann-25-6': "Reconnaître un État palestinien à côté d'Israël.",
 'glucksmann-20-1': "200 milliards d'euros d'argent public sur cinq ans, surtout pour sortir des énergies fossiles.",
 'retailleau-30-1': "30 milliards de cotisations en moins par an, partagés moitié salariés, moitié entreprises.",
 'retailleau-356-1': "Retirer le principe de précaution de la Constitution, par référendum.",
 'retailleau-356-2': "Prévoir dès le départ 80 ans de vie pour les centrales nucléaires.",
 'retailleau-357-1': "Le droit à la sécurité dans la Constitution, au même rang que les libertés.",
 'retailleau-27-1': "Fin du droit du sol : on deviendrait Français par ses parents, ou par décret.",
 'retailleau-358-5': "Des référendums sur tous les sujets. Les référendums sont décidément partout dans cette campagne.",
 'retailleau-358-6': "Si le Conseil constitutionnel censure une loi, le peuple ou le Congrès pourraient avoir le dernier mot.",
 'retailleau-358-9': "Fin de la carte scolaire : les familles choisiraient leur école.",
 'retailleau-359-1': "Un examen d'entrée en sixième, pour répartir les élèves en groupes de niveau.",
 'retailleau-359-2': "Le retour des vraies notes, de 0 à 20.",
 'retailleau-359-3': "Au moins un internat pour élèves difficiles dans chaque académie.",
 'retailleau-26-1': "Titres de séjour et naturalisation plus chers, pour financer les expulsions.",
 'retailleau-360-1': "Il faudrait 2,5 millions de signatures au lieu de près de 5 millions pour un référendum d'initiative partagée.",
 'zemmour-35-2': "La « préférence nationale » pour les aides et pour les marchés publics.",
 'zemmour-38-1': "Pas de coup de pouce au Smic, mais moins de CSG sur les petits salaires.",
 'zemmour-38-2': "Plus de RSA sans activité ou formation.",
 'zemmour-39-1': "Des réacteurs nucléaires neufs, et pas d'éoliennes.",
 'zemmour-34-3': "Deux millions d'immigrés en moins en cinq ans.",
 'zemmour-34-5': "Même en situation régulière, un étranger au chômage depuis six mois serait expulsé.",
 'zemmour-171-1': "800 000 fonctionnaires partant à la retraite non remplacés, sauf profs, militaires, policiers et soignants.",
 'zemmour-42-2': "Rappeler 100 000 médecins retraités, sans impôt sur leurs revenus.",
 'zemmour-172-1': "Plus de surveillants de prison, et des peines qui s'additionnent au lieu de se confondre.",
 'zemmour-35-1': "Des quotas d'immigration annuels « contraignants » et un droit du sol restreint.",
 'roussel-44-1': "Le retour de l'impôt sur la fortune.",
 'roussel-53-1': "Quitter le commandement intégré de l'OTAN et dire non aux accords comme celui avec le Mercosur.",
 'roussel-45-3': "Un Smic à 2 200 € brut, annoncé en meeting à Avion.",
 'roussel-46-2': "Aucune retraite sous le Smic.",
 'bertrand-65-2': "Pas de taxe sur les voitures électriques.",
 'bertrand-65-3': "Heures supplémentaires sans impôt ni charges, comme en 2007.",
 'bertrand-65-4': "Pas de dividendes pour les actionnaires sans un « plus » pour les salariés.",
 'bertrand-332-1': "Le solaire oui, les « satanées éoliennes » non. Le candidat le dit avec ses mots.",
 'bertrand-333-1': "Une majorité pénale à 15 ans : le juge pourrait punir comme pour un adulte.",
 'bertrand-333-2': "Prison automatique pour qui s'en prend à un policier, un gendarme, un pompier ou un maire.",
 'bertrand-333-4': "Les terroristes ne pourraient pas sortir de prison avant 50 ans.",
 'bertrand-333-6': "Donner aux préfets le pouvoir de fermer les mosquées salafistes.",
 'bertrand-334-1': "Le siège de la France au Conseil de sécurité de l'ONU ne se partage pas.",
 'bertrand-72-1': "Chaque élève devrait voir au moins une œuvre ou un spectacle pendant sa scolarité.",
 'bertrand-72-3': "Pas de fermeture de classe à la campagne sans l'accord du maire.",
 'bertrand-68-4': "Supprimer l'aide médicale d'État pour les adultes, sauf soins urgents.",
 'bertrand-336-2': "Un seul mandat de cinq ans pour le Président.",
 'bertrand-336-3': "Un référendum pour les Corses.",
 'bertrand-65-6': "15 % de salariés actionnaires de leur entreprise.",
 'lisnard-75-3': "Des charges « négatives » : l'employeur serait aidé pour embaucher quelqu'un au RSA depuis plus de deux ans.",
 'lisnard-75-7': "Plus de charges pour l'emploi à domicile au niveau du SMIC.",
 'lisnard-75-4': "Une retraite minimale pour tous à 65 ans, et un minimum vieillesse à 1 000 €.",
 'lisnard-367-3': "Autoriser les nouvelles techniques génomiques sur les plantes, et un usage « raisonné » des pesticides.",
 'lisnard-367-4': "Fin de l'interdiction de louer les passoires thermiques, remplacée par un bonus-malus.",
 'lisnard-368-3': "Des policiers municipaux armés, si la commune le veut.",
 'lisnard-368-5': "Interdire les Frères musulmans et le voile à l'université.",
 'lisnard-370-3': "Un « Airbus du médicament » européen.",
 'lisnard-80-4': "Grec, latin et philosophie dès l'école primaire.",
 'lisnard-81-2': "Huit fois moins de titres de séjour délivrés.",
 'lisnard-81-13': "Quitter la Cour européenne des droits de l'homme, en dernier recours.",
 'lisnard-371-4': "Douze ministres seulement. Il faudra choisir.",
 'lisnard-371-6': "Une norme qui arrive, deux qui partent.",
 'tondelier-362-2': "Stop aux « mégabassines », ces grandes réserves d'eau pour l'irrigation.",
 'tondelier-362-3': "110 km/h sur autoroute pour les voitures à essence ou diesel.",
 'tondelier-362-4': "Du bio partout à la fin du siècle. Une échéance que peu d'électeurs pourront vérifier.",
 'tondelier-362-5': "120 000 km de pistes cyclables en 2032.",
 'tondelier-362-6': "Stop au canal Seine-Nord, à l'autoroute A69 et au TGV Lyon-Turin.",
 'tondelier-363-3': "Pas plus de détenus que de places en prison.",
 'tondelier-363-4': "9 000 magistrats de plus en dix ans.",
 'tondelier-363-5': "Légaliser le cannabis.",
 'tondelier-363-6': "Remplacer la « police des polices » par un organisme indépendant.",
 'tondelier-91-6': "Utiliser l'argent russe gelé en Europe pour payer les dégâts de la guerre en Ukraine.",
 'tondelier-364-1': "Interdire les « polluants éternels » (PFAS), tout de suite dans l'assiette, les vêtements et le maquillage.",
 'tondelier-364-4': "Plus de produits ultra-transformés à la cantine.",
 'tondelier-364-6': "Limiter les dépassements d'honoraires des médecins spécialistes.",
 'tondelier-364-15': "Sauver les cafés et les bistrots. Un sujet qui fait consensus au comptoir.",
 'tondelier-365-1': "19 élèves par classe en primaire, 12 dans les quartiers prioritaires.",
 'tondelier-89-6': "Supprimer Frontex, l'agence européenne des frontières, pour une agence qui protège les migrants.",
 'tondelier-366-2': "250 € de plus pour l'allocation aux adultes handicapés.",
 'tondelier-366-5': "Une loi anti-concentration des médias à la norvégienne.",
 'tondelier-366-27': "Le ministre des Cultes deviendrait ministre de la Laïcité.",
 'tondelier-362-8': "Des voitures électriques en location sociale.",
 'tondelier-364-24': "Faciliter la « mort numérique » : ce qu'on fait de nos comptes en ligne après notre décès.",
 'becht-111-1': "10 000 policiers de plus et des centres de rééducation encadrés par des militaires.",
 'becht-111-2': "Toutes les affaires jugées en 18 mois maximum.",
 'becht-112-1': "Un généraliste à moins de 30 minutes, et un rendez-vous en 48 heures.",
 'becht-114-1': "Mieux payer les enseignants et un prêt étudiant garanti par l'État.",
 'becht-115-1': "Sortir du pétrole avec le nucléaire, les renouvelables et les carburants de synthèse.",
 'batho-328-5': "Une « sécurité sociale climatique », pour les victimes des catastrophes.",
 'batho-329-1': "Un ministère pour la sécurité civile et une loi de programmation pour les pompiers.",
 'batho-330-2': "Nutri-Score obligatoire et pub interdite pour les produits nocifs.",
 'batho-330-4': "Un Défenseur de la santé humaine et animale, que chacun pourrait saisir.",
 'batho-330-5': "Des classes vertes pour tous les enfants.",
 'batho-330-6': "Remplacer peu à peu les pubs dans la rue par des œuvres d'art.",
 'batho-331-5': "Une « règle d'or de la constance » : arrêter de changer les règles tout le temps.",
 'arthaud-311-2': "Exproprier sans indemnité les actionnaires, en commençant par le pétrole et l'armement.",
 'arthaud-124-2': "Interdire les licenciements.",
 'arthaud-311-4': "Si l'IA fait une partie du travail, on travaille moins, sans licencier et sans baisse de salaire.",
 'arthaud-311-12': "Plus de TVA : l'impôt ne reposerait que sur les riches et les profits.",
 'arthaud-311-15': "Supprimer le secret commercial et bancaire.",
 'arthaud-313-1': "De l'argent pour la santé et les salaires, pas pour l'armée.",
 'arthaud-314-2': "Retirer les soldats français d'Afrique.",
 'arthaud-315-1': "Lever les brevets sur les vaccins pour les pays pauvres.",
 'arthaud-315-2': "Dépénaliser le cannabis.",
 'arthaud-315-3': "Interdire toute publicité pour l'alcool.",
 'arthaud-311-10': "Faire payer le budget de l'État et la dette par les profits des patrons.",
 'dupontaignan-344-9': "La moitié du permis payée, en échange d'un travail d'intérêt général pour la commune.",
 'dupontaignan-345-3': "Garder au moins 70 % d'électricité nucléaire.",
 'dupontaignan-345-5': "30 % des eaux françaises en aires marines protégées. Une mesure écolo chez un souverainiste.",
 'dupontaignan-345-49': "Le retour aux 90 km/h sur les routes départementales.",
 'dupontaignan-346-4': "Perpétuité réelle, et un référendum sur la peine de mort pour les meurtres d'enfants.",
 'dupontaignan-346-6': "Des prisons dans les casernes vides.",
 'dupontaignan-131-11': "250 Rafale en 2030.",
 'dupontaignan-348-1': "Uniforme, vouvoiement et langage correct à l'école.",
 'dupontaignan-348-3': "Apprendre à lire avec la méthode syllabique, le « b.a.-ba ».",
 'dupontaignan-348-4': "Pas de brevet, pas de lycée.",
 'dupontaignan-348-45': "Le retour des bacs S, ES et L.",
 'dupontaignan-348-64': "Interdire l'écriture inclusive à l'école, sanctions à la clé.",
 'dupontaignan-349-2': "Le retour du septennat, avec un référendum à mi-mandat pour pouvoir renvoyer le Président.",
 'dupontaignan-349-4': "Inscrire l'argent liquide dans la Constitution.",
 'dupontaignan-349-16': "Payer les élus selon leur présence réelle.",
 'dupontaignan-345-4': "Interdire les produits conçus pour tomber en panne trop vite.",
 'dupontaignan-129-1': "Supprimer le droit du sol par référendum, en gardant la naturalisation.",
 'philippot-137-6': "Défendre les pièces et les billets contre l'euro numérique.",
 'philippot-350-3': "Plus d'éoliennes, ni sur terre ni en mer.",
 'philippot-350-6': "Interdire l'abattage rituel sans étourdissement.",
 'philippot-351-6': "Castration chimique automatique pour les pédocriminels récidivistes.",
 'philippot-351-11': "Faire toute la lumière sur le volet français de l'affaire Epstein.",
 'philippot-134-1': "Quitter d'un coup l'UE, l'euro, Schengen, la CEDH, l'OTAN et l'OMS.",
 'philippot-352-3': "La liberté de se faire vacciner ou non, soignants compris.",
 'philippot-352-4': "Quitter l'Organisation mondiale de la santé.",
 'philippot-352-14': "Plus jamais de pass sanitaire.",
 'philippot-352-19': "Pas d'insectes dans nos assiettes.",
 'philippot-353-1': "La moitié du temps de l'école primaire consacrée au français.",
 'philippot-353-4': "Une école sans intelligence artificielle.",
 'philippot-355-1': "Inéligibilité à vie pour les élus condamnés pour corruption.",
 'philippot-355-3': "Changer la Constitution seulement par référendum.",
 'asselineau-316-2': "Zéro TVA sur les produits des circuits courts et sur le bio français.",
 'asselineau-316-4': "Cinq ans sans nouvelle zone commerciale autour des petites villes.",
 'asselineau-317-5': "Perpétuité incompressible pour les terroristes.",
 'asselineau-140-3': "Se rapprocher des BRICS (Brésil, Russie, Inde, Chine, Afrique du Sud).",
 'asselineau-318-1': "Rouvrir 30 000 lits d'hôpital.",
 'asselineau-318-6': "150 000 places de crèche en cinq ans.",
 'asselineau-320-3': "Moins de parlementaires : 500 députés et environ 100 sénateurs.",
 'asselineau-320-4': "Remplacer le Conseil constitutionnel par une Cour de juges professionnels.",
 'asselineau-320-6': "Le retour du septennat, et des députés élus pour quatre ans.",
 'asselineau-320-15': "Plus d'argent public pour les partis politiques.",
 'kazib-147-1': "Retraite à 60 ans, et 55 ans pour les métiers pénibles.",
 'kazib-149-6': "La semaine de 28 heures, sans baisse de salaire. Plus court encore que les 32 heures proposées ailleurs à gauche.",
 'kazib-149-7': "Un revenu étudiant au niveau du SMIC, payé par le patronat.",
 'kazib-149-12': "Faire du ménage, des repas et de la garde des enfants une affaire de toute la société.",
 'kazib-149-18': "Plus de travail de nuit ni le dimanche dans les secteurs non essentiels.",
 'kazib-380-4': "Dissoudre les unités spéciales de la police.",
 'kazib-381-1': "Pas un euro pour la guerre, et démanteler « la machine de guerre française ».",
 'kazib-384-1': "Fin de la Ve République, du Sénat et du Président.",
 'kazib-384-3': "Des juges élus par les citoyens.",
 'kazib-382-1': "IVG, PMA et transitions de genre libres et gratuites.",
 'kazib-380-3': "Amnistier les manifestants et syndicalistes poursuivis.",
 'branco-337-5': "Un Smic « déconcentré », avec un plancher national relevé à 1 500 € net.",
 'branco-337-12': "Les revenus de chacun publiés chaque année, comme en Finlande.",
 'branco-337-40': "Exproprier l'armateur CMA CGM et récupérer des actifs portuaires.",
 'branco-339-1': "La police nationale passerait sous l'autorité des communes.",
 'branco-339-6': "Des cellules de prison collectives, de 6 à 12 personnes.",
 'branco-340-3': "Une Union des pays francophones, sur le modèle du Commonwealth.",
 'branco-340-5': "Un million de drones par an.",
 'branco-343-3': "Fusionner Conseil constitutionnel, Cour de cassation et Conseil d'État en une « Cour des peuples ».",
 'branco-343-4': "Plus de Premier ministre.",
 'branco-343-23': "Interdire les sondages un an avant la présidentielle. Ce jeu reste autorisé.",
 'branco-341-32': "Protections périodiques gratuites pour toutes.",
 'branco-154-36': "Interdire aux chercheurs de publier en langue étrangère, sauf autorisation.",
 'branco-343-16': "Un mandat présidentiel de 7 ans, trois fois au maximum.",
 'branco-153-1': "Le retour de l'ISF, payé en avance sur les droits de succession.",
 'polony-406-1': "Des centres éducatifs fermés « qui fonctionnent réellement ».",
 'polony-408-4': "Les profs auraient toujours le soutien de l'institution face aux parents.",
 'polony-408-7': "Protéger les lanceurs d'alerte et encadrer le passage du public au privé.",
 'polony-405-2': "Ne pas supprimer les normes écologiques, mais les imposer à tout le monde.",
 'lalanne-161-1': "Sortir de l'Union européenne et revenir au franc.",
 'labib-385-6': "Plus de TVA ni de taxes sur l'essence, remplacées par un impôt sur les gros revenus et les gros bénéfices.",
 'labib-385-7': "Annuler la dette publique.",
 'labib-386-1': "Contre Frontex et pour l'ouverture des frontières.",
 'labib-386-3': "Stop aux drones de surveillance et au fichage.",
 'villepin-203-3': "Le CV anonyme obligatoire dans les entreprises de plus de 50 salariés.",
 'villepin-209-1': "Une « nuit du 4 août » fiscale : supprimer les niches comme on a aboli les privilèges en 1789.",
 'villepin-209-2': "De plus de 400 taxes à seulement neuf impôts.",
 'villepin-219-2': "Une agence anti-drogue à l'américaine, sur le modèle de la DEA.",
 'villepin-236-1': "500 000 logements par an, sans forcément construire du neuf.",
 'villepin-253-1': "400 € par mois pour les 18-25 ans, à rembourser sans intérêts.",
 'villepin-283-1': "Un revenu garanti de 1 000 € par mois pour les artistes.",
 'villepin-241-1': "Un rayon bio et local obligatoire dans les supermarchés.",
 'villepin-195-1': "Nommer un « gouvernement provisoire » dès le premier jour.",
 'villepin-266-1': "Autant de filles que de garçons dans les nouvelles formations d'ingénieurs et du numérique.",
 'villepin-227-1': "Un conseil de sécurité européen avec l'Allemagne, l'Espagne, l'Italie et la Pologne.",
 'mikolajczak-388-2': "Une Chambre citoyenne pour l'écologie, avec un droit de veto sur les lois.",
 'mikolajczak-388-6': "L'argent de la taxe carbone reversé aux ménages chaque mois.",
 'mikolajczak-389-5': "Un prix minimum pour l'alcool : 0,50 € pour 10 grammes d'alcool pur.",
 'mikolajczak-389-6': "Une « sécurité sociale de l'alimentation » : une somme chaque mois pour acheter à manger dans des commerces choisis.",
 'mikolajczak-389-8': "Une « heure du territoire » au collège et au lycée.",
 'mikolajczak-389-13': "Un Président élu au « jugement majoritaire », pour sept ans et une seule fois.",
 'mikolajczak-389-15': "Des sénateurs tirés au sort parmi les élus locaux.",
 'mikolajczak-389-16': "Remplacer les départements par 350 « pays ».",
 'mikolajczak-389-17': "Une taxe unique à la place de la taxe d'habitation et de la taxe foncière.",
 'mikolajczak-389-4': "Interdire la pub pour la malbouffe, comme pour le tabac.",
 'dubuisson-400-7': "Des délégations plus petites quand le Président voyage.",
 'dubuisson-400-8': "L'avion gouvernemental seulement en cas d'urgence.",
 'dubuisson-400-15': "Le Président irait travailler chaque mois dans un territoire d'outre-mer.",
 'dubuisson-400-6': "Ne plus faire payer la TVA aux communes sur certains achats.",
 'dubuisson-403-7': "Le retour de la « haute trahison » pour ceux qui représentent la France.",
 'dubuisson-404-2': "Ses soutiens ont signé un engagement écrit d'éthique et de probité.",
 'glucksmann-26-2': "Plus de veto dans l'Union européenne : un pays ne pourrait plus bloquer tous les autres.",
 'rn-20': "55 milliards d'euros pour la défense en 2027.",
 'branco-337-1': "Un gouverneur de la Banque de France élu.",
}


# Choix forcé de la critique / réponse dans la fiche (index), quand le choix automatique tombe à côté.
CRIT = {'attal-321-2': 0, 'retailleau-30-6': 0, 'glucksmann-20-1': 2, 'roussel-52-1': 1, 'rn-9-4': 0,
        'philippe-177-1': 0, 'rn-6': 2}
REP = {'rn-6': -1, 'glucksmann-20-1': 1, 'philippe-177-1': 1, 'rn-9-4': 0, 'attal-321-2': 0}  # -1 : pas de réponse

def niveau_base(mid, e):
    r = rng(mid + 'n').random()
    if e: return 1 if r < 0.7 else 2
    return 1 if r < 0.15 else (2 if r < 0.55 else 3)

def question(mid, texte, choix_p, niveau, enfants, expl, mesures, piege=False):
    p = M[mid]['prog']
    ch = [{'t': nom(p), 'prog': p}] + [{'t': nom(q), 'prog': q} for q in choix_p]
    R = rng(mid + 'o'); R.shuffle(ch)
    bonne = next(i for i, c in enumerate(ch) if c['prog'] == p)
    rev = {'titre': titre(p), 'explication': expl}
    cr = critique(mid, texte, CRIT.get(mid))
    if cr: rev['critique'] = cr
    rp = reponse(mid, cr, REP.get(mid))
    if rp: rev['reponse'] = rp
    rev['source'] = source(mid)
    q = {'manche': 'qui', 'niveau': niveau, 'enfants': enfants, 'q': 'Qui propose ça ?', 'texte': texte,
         'contexte': '', 'choix': ch, 'bonne': bonne, 'revele': rev, 'mesures': mesures, 'prog': p}
    if piege: q['piege'] = True
    return q

def propre(t):
    t = t.strip().replace('’', "'").replace(' ', ' ')
    t = t[0].upper() + t[1:]
    return t

def main():
    out = []
    pieges_ids = {pg[0] for pg in PIEGES}
    vus = set()
    for ligne in SEL.strip().splitlines():
        if not ligne.strip() or ligne.startswith('#'): continue
        mid, e, txt = (ligne.split('|', 2) + ['', ''])[:3]
        assert mid in M, mid
        assert mid not in vus, mid; vus.add(mid)
        if mid in pieges_ids: continue
        p = M[mid]['prog']; enf = e.strip() == 'e'
        texte = propre(txt or M[mid]['t'])
        niv = niveau_base(mid, enf)
        ds = distracteurs(mid, p, niv, enf)
        out.append(question(mid, texte, ds, niv, enf, EXPL.get(mid) or explication_defaut(mid, p), [mid]))
    for mid, txt, ds, niv, expl, cites in PIEGES:
        assert mid in M and all(c in M for c in cites), (mid, cites)
        p = M[mid]['prog']
        texte = propre(txt or M[mid]['t'])
        e = EXPL.get(mid)
        out.append(question(mid, texte, ds, niv, False, (e + ' ' if e else '') + expl, [mid] + cites, piege=True))
    for i, q in enumerate(out, 1):
        q['id'] = f'qui-{i:04d}'
        out[i - 1] = {'id': q.pop('id'), **q}
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lots', 'qui.json')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    json.dump(out, open(dest, 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'questions ->', dest)

if __name__ == '__main__':
    main()
