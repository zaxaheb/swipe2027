# Chargement commun des données pour le jeu (mêmes règles que site/build.py).
# Usage dans un script :  import sys; sys.path.insert(0, 'data/jeu'); from commun import charger
#   d = charger()  ->  d['mesures'] (id -> mesure), d['fiches'] (id -> fiche, seulement celles que l'app affiche),
#                      d['candidats'] (code -> infos, candidats retirés exclus), d['sujets'], d['taxonomie']
import json, os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'

def _j(p):
    return json.load(open(D + p))

def charger():
    p = _j('programme/aec_programme_2027.json')
    secs = p['sections']; idx = {s['url']: i for i, s in enumerate(secs)}
    S = [{**{k: s[k] for k in ('partie', 'chapitre', 'section', 'intro', 'url')}, 'prog': 'LFI'} for s in secs]
    Mz = [{'id': m['id'], 's': idx[m['sec']], 'cle': m['cle'], 't': m['texte'], 'sous': m['sous'], 'page': m['page']} for m in p['mesures']]
    for f in ('rn_programme.json', 'autres_candidats.json'):
        x = _j('programme/' + f); off = len(S)
        S += x['sections']; Mz += [{**m, 's': m['s'] + off} for m in x['mesures']]
    progs = _j('programme/autres_candidats.json')['progs']
    cand = {'LFI': {'nom': 'La France insoumise', 'cand': 'Jean-Luc Mélenchon'},
            'RN': {'nom': 'Rassemblement national', 'cand': 'Marine Le Pen'}}
    retires = set()
    for k, x in progs.items():
        if x.get('retrait'): retires.add(k); continue
        cand[k] = {'nom': x['nom'], 'cand': x['cand']}
    ids = {m['id'] for m in Mz}
    fi = _j('fiches.json')
    auto = _j('fiches_auto.json'); fi = {**{k: v for k, v in auto.items() if k in ids}, **fi}
    cw = {k: v for k, v in _j('fiches_cowork.json').items() if k in ids}
    main = _j('fiches.json')
    for k, fv in cw.items():
        if k in main:
            if not main[k].get('logique') and fv.get('logique'): fi[k] = {**main[k], 'logique': fv['logique']}
        else: fi[k] = fv
    mesures = {}
    for m in Mz:
        sec = S[m['s']]; P = sec['prog']
        if P in retires: continue
        mesures[m['id']] = {'id': m['id'], 'prog': P, 't': m['t'], 'sous': m['sous'], 'cle': bool(m['cle']),
                            'section': sec['section'], 'chapitre': sec['chapitre'],
                            'url': m.get('src') or (sec['url'] + ('#' + m['id'] if P == 'LFI' else ''))}
    fiches = {k: v for k, v in fi.items() if k in mesures}
    return {'mesures': mesures, 'fiches': fiches, 'candidats': cand,
            'sujets': _j('sujets.json')['mesures'], 'taxonomie': _j('sujets_taxonomie.json')['sujets']}

if __name__ == '__main__':
    d = charger()
    print(len(d['mesures']), 'mesures ;', len(d['fiches']), 'fiches ;', len(d['candidats']), 'candidats en lice')
