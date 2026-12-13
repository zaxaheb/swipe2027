# Construit le jeu : site/jeu.html (le quiz) et site/jeu_revue.html (la page de relecture, non liée depuis l'app).
# Questions : data/jeu/questions.json (écrit par data/jeu/assembler.py) ; à défaut data/jeu/exemple.json (questions de démonstration).
# Candidats : data/jeu/commun.py (mêmes règles que l'app, candidats retirés exclus), couleurs comme dans l'app.
# Usage : python3 build_jeu.py   (appelé aussi à la fin de build.py)
import json, os, sys

H = os.path.dirname(os.path.abspath(__file__))
DJ = os.path.join(H, '..', 'data', 'jeu')
MANCHES = {'qui', 'tir', 'defends', 'prix', 'mystere', 'promet'}
GRAD = {'LFI': '#2f7d5b,#174a37', 'RN': '#1f3a9e,#0d1b4f'}   # comme GR0 dans template.html ; les autres viennent de autres_candidats.json


def candidats():
    sys.path.insert(0, DJ)
    from commun import charger
    progs = json.load(open(os.path.join(H, '..', 'data', 'programme', 'autres_candidats.json')))['progs']
    out = {}
    for k, c in charger()['candidats'].items():
        g = GRAD.get(k) or ((progs.get(k) or {}).get('grad') or ['#555555,#222222'])[0]
        out[k] = {'cand': c['cand'], 'nom': c['nom'], 'grad': g}
    return out


def verifier(Q, C):
    """Vérifications légères : le vrai contrôle est fait par assembler.py. On écarte seulement ce qui casserait l'écran."""
    ok, vus = [], set()
    for q in Q:
        pb = []
        if q.get('manche') not in MANCHES: pb.append('manche inconnue')
        if not q.get('id') or q['id'] in vus: pb.append('id absent ou en double')
        if not (q.get('revele') or {}).get('titre'): pb.append('revele.titre manquant')
        m = q.get('manche')
        if m in ('qui', 'tir', 'defends', 'mystere'):
            ch = q.get('choix') or []
            if not (2 <= len(ch) <= 4) or not isinstance(q.get('bonne'), int) or not 0 <= q['bonne'] < len(ch): pb.append('choix ou bonne invalides')
        if m in ('prix', 'promet') and not isinstance(q.get('nombre'), (int, float)): pb.append('nombre manquant')
        if m == 'mystere' and not q.get('indices'): pb.append('indices manquants')
        if m != 'mystere' and not q.get('texte'): pb.append('texte manquant')
        if pb:
            print('  jeu : question écartée', q.get('id'), ':', ', '.join(pb)); continue
        vus.add(q['id']); ok.append(q)
        for c in q.get('choix') or []:
            if c.get('prog') and c['prog'] not in C: print('  jeu : candidat inconnu (pas de couleur)', c['prog'], 'dans', q['id'])
    return ok


def build():
    src = os.path.join(DJ, 'questions.json')
    if not os.path.exists(src): src = os.path.join(DJ, 'exemple.json')
    C = candidats()
    Q = verifier(json.load(open(src)), C)
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    for tpl, out in (('jeu_template.html', 'jeu.html'), ('jeu_revue_template.html', 'jeu_revue.html')):
        h = open(os.path.join(H, tpl)).read()
        assert '/*__QUESTIONS__*/null' in h and '/*__CANDIDATS__*/null' in h, tpl + ' : marqueurs absents'
        h = h.replace('/*__QUESTIONS__*/null', J(Q)).replace('/*__CANDIDATS__*/null', J(C))
        open(os.path.join(H, out), 'w').write(h)
    par = {}
    for q in Q: par[q['manche']] = par.get(q['manche'], 0) + 1
    print('jeu.html + jeu_revue.html |', len(Q), 'questions depuis', os.path.basename(src), '|', ', '.join(f'{k}:{v}' for k, v in sorted(par.items())))


if __name__ == '__main__':
    build()
