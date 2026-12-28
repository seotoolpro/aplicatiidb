"""Clasamentul manual din build/top.txt: aplicațiile cele mai folosite urcă primele în categoria lor.
Se aplică peste popularitatea calculată (pop maxim calculat e ~16; clasamentul ia 16.3–21.5)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'top.txt')

def load():
    R = {}
    for l in open(F, encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#' or ':' not in l: continue
        c, ids = l.split(':', 1)
        R[c.strip()] = ids.split()
    return R

def apply(apps):
    R = load(); by = {a['i']: a for a in apps}; n = 0
    for c, ids in R.items():
        for r, i in enumerate(ids):
            a = by.get(i)
            if not a or a['c'] != c: print('TOP: lipsește sau altă categorie:', c, i); continue
            a['pop'] = round(21.5 - r * 0.2 + min(a['pop'], 16) * 0.001, 3); n += 1
    return n
