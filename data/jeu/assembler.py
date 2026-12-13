# Fusionne les lots de questions (data/jeu/lots/*.json), vérifie le format et les fuites, écrit data/jeu/questions.json.
# Les questions écartées à la relecture (export de site/jeu_revue.html collé dans data/jeu/revue.json : {id: {ok, note}})
# sont retirées. Usage : python3 data/jeu/assembler.py   (puis cd site && python3 build.py)
import json, os, glob, sys, collections, unicodedata, re
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from commun import charger

MANCHES = {'qui', 'tir', 'defends', 'prix', 'mystere', 'promet'}
FAMILLES = {"Gauche radicale (LFI, extrême gauche)", "Gauche (PS, écologistes, PCF)", "Centre et gouvernement",
            "Droite (LR et alliés)", "Extrême droite (RN, Reconquête)", "Économistes et think tanks",
            "Juristes et institutions", "Syndicats, patronat, associations"}

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '').lower() if unicodedata.category(c) != 'Mn')

def verifier(q, d):
    e = []
    for k in ('id', 'manche', 'niveau', 'q', 'revele', 'mesures'):
        if k not in q: e.append('champ manquant : ' + k)
    if e: return e
    m = q['manche']
    if m not in MANCHES: e.append('manche inconnue')
    if q['niveau'] not in (1, 2, 3): e.append('niveau')
    src = (q['revele'].get('source') or {}).get('url', '')
    if not src.startswith('http'): e.append('source sans url')
    if not q['mesures'] or any(i not in d['mesures'] for i in q['mesures']): e.append('mesure inconnue')
    if m in ('qui', 'tir', 'defends', 'mystere'):
        c = q.get('choix') or []
        if not (2 <= len(c) <= 4) or not isinstance(q.get('bonne'), int) or not 0 <= q['bonne'] < len(c): e.append('choix / bonne')
        elif len({x['t'] for x in c}) != len(c): e.append('choix en double')
        if m in ('qui', 'mystere') and any(x.get('prog') not in d['candidats'] for x in c): e.append('choix : candidat inconnu ou retiré')
        if m == 'tir' and any(x['t'] not in FAMILLES for x in c): e.append('famille inconnue')
    if 'bonnes' in q and (not isinstance(q['bonnes'], list) or q.get('bonne') not in q['bonnes'] or any(not 0 <= i < len(q.get('choix') or []) for i in q['bonnes'])): e.append('bonnes')
    if m == 'mystere' and len(q.get('indices') or []) != 5: e.append('5 indices')
    if m in ('prix', 'promet'):
        if not all(isinstance(q.get(k), (int, float)) for k in ('nombre', 'min', 'max')) or not q['min'] <= q['nombre'] <= q['max']: e.append('nombre / bornes')
    # fuite : le nom du candidat à trouver dans le texte lu
    if m in ('qui', 'mystere') and not e:
        P = q['choix'][q['bonne']]['prog']; c = d['candidats'][P]
        lu = norm(q.get('texte', '') + ' ' + ' '.join(q.get('indices') or []))
        nom = norm(c['cand'].split()[-1])
        if re.search(r'\b' + re.escape(nom) + r'\b', lu): e.append('fuite : ' + c['cand'])
    return e

def main():
    d = charger()
    revue = json.load(open(os.path.join(H, 'revue.json'))) if os.path.exists(os.path.join(H, 'revue.json')) else {}
    Q, err, vus = [], collections.Counter(), set()
    for f in sorted(glob.glob(os.path.join(H, 'lots', '*.json'))):
        for q in json.load(open(f)):
            pb = verifier(q, d)
            if q.get('id') in vus: pb.append('id en double')
            if pb:
                for p in pb: err[os.path.basename(f) + ' · ' + p] += 1
                continue
            if revue.get(q['id'], {}).get('ok') is False: err['écartée à la relecture'] += 1; continue
            vus.add(q['id']); Q.append(q)
            if '—' in q.get('revele', {}).get('explication', '') + q.get('q', ''): err['(gardée) tiret cadratin dans q ou explication'] += 1
    json.dump(Q, open(os.path.join(H, 'questions.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(Q), 'questions gardées')
    for m in sorted(MANCHES):
        qs = [q for q in Q if q['manche'] == m]
        print(f"  {m:8} {len(qs):4}  famille {sum(q.get('enfants', False) for q in qs):3}  niveaux {dict(sorted(collections.Counter(q['niveau'] for q in qs).items()))}")
    par = collections.Counter(q.get('prog') or '—' for q in Q)
    print('  par candidat :', ', '.join(f'{k} {v}' for k, v in par.most_common()))
    print('  avec critique :', sum(bool(q['revele'].get('critique')) for q in Q), '· avec réponse :', sum(bool(q['revele'].get('reponse')) for q in Q))
    if err:
        print('Écartées :')
        for k, v in err.most_common(): print(f'  {v:4}  {k}')

if __name__ == '__main__':
    main()
