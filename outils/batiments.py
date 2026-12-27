"""Tous les bâtiments et le décor. python3 outils/batiments.py [noms…] → img/cite.webp, img/ombres.webp (puis lancer unites.py)"""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from volumes import *
T, OC, MB, PI, BO, HU, BL, RO = '#b4583c', '#d9b27c', '#efe6d2', '#c4b494', '#7a5638', '#e8d8b4', '#3c6a94', '#a8402e'
F = {}
def bat(n, *k):
    def d(f):
        for q in (k or (f.__name__,)): F[q] = (n, f, q)
        return f
    return d
def sols(s, n, c='#c8b48c', m=DALLE, h=.03, r=.06): s.boite(0, 0, 0, n-r, n-r, h, c, m)
def gens(s, x, y, z=0, c='#e8e0cc', h=.21): s.cyl(x, y, z, h*.72, .045, .028, c); s.boule(x, y, z+h*.86, .032, .032, .04, '#b07a54'); s.boule(x, y-.004, z+h*.9, .034, .034, .035, '#3a2418')
def corps(s, x, y, w, d, h, mur, toit, axe='x', ht=.22, z=0, m=CREPI, deb=.12, base=None, mt=TUILE):
    s.boite(x, y, z, w, d, h, mur, m)
    if base: s.boite(x, y, z, w+.02, d+.02, h*.28, base, m)
    if axe == 'x': s.fronton(x, y, z+h, w, d, ht, mur, 'x', m)
    else: s.fronton(x, y, z+h, w, d, ht, mur, 'y', m)
    s.toit(x, y, z+h, w+deb, d+deb, ht*(1+deb/(d if axe == 'x' else w))-.0, toit, axe, mt)
def muret(s, x0, y0, x1, y1, h=.16, e=.07, c='#d8c49c', m=CREPI): s.boite((x0+x1)/2, (y0+y1)/2, 0, abs(x1-x0)+e, abs(y1-y0)+e, h, c, m)
def temple(s, x, y, z, w, d, nx, ny, hc, r, toit, frise, axe='x', cella=True, marches=3):
    for i in range(marches): s.boite(x, y, z+i*.055, w+.12*(marches-i), d+.12*(marches-i), .056, '#dccfb2' if i % 2 else '#e6dabf', MARBRE)
    z += marches*.055
    if cella: s.boite(x, y, z, w*.66, d*.56, hc, '#e8d6b2', PIERRE); s.porte(x+w*.33, y, z, '+x', d*.2, hc*.72, '#5a3420')
    for i in range(nx):
        for j in (-1, 1): s.colonne(x-w/2+r*1.4+i*(w-r*2.8)/(nx-1), y+j*(d/2-r*1.4), z, hc, r)
    for j in range(1, ny-1):
        for i in (-1, 1): s.colonne(x+i*(w/2-r*1.4), y-d/2+r*1.4+j*(d-r*2.8)/(ny-1), z, hc, r)
    z += hc; s.boite(x, y, z, w, d, .06, MB, MARBRE); s.boite(x, y, z+.06, w-.01, d-.01, .07, frise, UNI); s.boite(x, y, z+.13, w+.05, d+.05, .035, MB, MARBRE)
    for k in range(int(w/.14)): s.boite(x-w/2+.07+k*.14, y+d/2, z+.06, .045, .02, .07, MB)
    for k in range(int(d/.14)): s.boite(x+w/2, y-d/2+.07+k*.14, z+.06, .02, .045, .07, MB)
    z += .165; ht = d*.24; s.fronton(x, y, z, w, d, ht, '#e9dcc0'); s.fronton(x+.006, y, z+.035, w, d*.78, ht*.72, frise, m=UNI); s.toit(x, y, z+.005, w-.03, d+.1, ht*1.1, toit)
    s.boule(x+w/2, y, z+ht+.07, .04, .04, .06, '#e8b850'); s.boule(x-w/2, y, z+ht+.07, .04, .04, .06, '#e8b850')
    return z+ht
def feu(s, x, y, z, e=1):
    s.cyl(x, y, z, .12*e, .04*e, .11*e, '#6a4a34')
    for dx, dy, h, r, c, l in ((0, 0, .26, .07, '#ff8a2c', 1.0), (.04, .02, .17, .05, '#ff9a3c', 1.05), (-.03, .04, .15, .05, '#ff7a24', 1.0), (.03, .05, .13, .035, '#ffd878', 1.3)): s.boule(x+dx*e, y+dy*e, z+.13*e, r*e, r*e, r*.8*e, c, PLAT, l); s.cyl(x+dx*e, y+dy*e, z+.14*e, h*e, r*.96*e, .002, c, PLAT, l)
def etal(s, x, y, c, a='x', z=.03):
    w, d = (.5, .3) if a == 'x' else (.3, .5)
    for i in (-1, 1):
        for j in (-1, 1): s.cyl(x+i*w*.45, y+j*d*.45, z, .32, .014, .014, BO)
    s.boite(x, y, z, w*.86, d*.8, .13, '#94683f', BOIS); s.pente(x, y, z+.3, w+.06, d+.08, 0, .1, c, '+y' if a == 'x' else '+x', UNI)
    for k in range(5): s.boule(x+s.r.uniform(-w, w)*.34, y+s.r.uniform(-d, d)*.3, z+.15, .034, .034, .034, s.r.choice(['#c8482c', '#e0a83c', '#7a8a34', '#8a5a9a']))
def aigle(s, x, y, z, e=1., c='#d8a848'):
    s.boule(x, y, z+.16*e, .075*e, .065*e, .14*e, c); s.boule(x+.03*e, y, z+.33*e, .045*e, .04*e, .05*e, c); s.caps((x+.06*e, y, z+.33*e), (x+.1*e, y, z+.305*e), .015*e, '#f0d080')
    for j in (-1, 1):
        for k in range(6): s.caps((x-.01*e, y+j*.05*e, z+(.23-.012*k)*e), (x-(.02+.02*k)*e, y+j*(.36-.035*k)*e, z+(.46-.075*k)*e), (.026-.001*k)*e, c)
    for k in (-1, 0, 1): s.caps((x-.05*e, y, z+.08*e), (x-.17*e, y+k*.05*e, z-.0*e), .02*e, c)
# ---------- cité
@bat(3)
def foyer(s, k):
    s.boite(0, 0, 0, 2.86, 2.86, .06, '#b8a884', DALLE)
    for i in range(3): s.cyl(0, 0, .06+i*.07, .07, 1.05-.2*i, 1.05-.2*i, '#d8ccae' if i % 2 else '#e4d8bc', PIERRE)
    s.cyl(0, 0, .27, .12, .3, .3, MB, MARBRE); s.cyl(0, 0, .39, .95, .17, .13, MB, MARBRE); s.cyl(0, 0, 1.34, .06, .14, .22, MB, MARBRE); s.boite(0, 0, 1.4, .42, .42, .07, MB, MARBRE); aigle(s, 0, 0, 1.47, 1.5)
    for a in (-1, 1): feu(s, 1.12, a*1.12, .06, 1.25); s.arbre(-1.08, a*1.08, .05, .42, .25, '#7a8a56')
    feu(s, -.0, 1.12, .06, 1.)
@bat(2)
def m0(s, k):
    s.boite(0, 0, 0, 1.86, 1.86, .025, '#a88c5c', TERRE)
    for i in (-1, 1):
        for j in (-1, 1): s.cyl(i*.78, j*.78, 0, .3, .022, .016, BO)
    s.boite(.1, .3, .02, .5, .16, .1, '#8a6440', BOIS); s.boite(.1, .28, .12, .4, .14, .06, '#9a744c', BOIS)
    for i in range(7): s.boite(-.4+s.r.random()*.3, -.4+s.r.random()*.3, .02, .13, .1, .07, PI, PIERRE, s.r.random()*90)
@bat(2, 'm1a', 'm1b')
def m1(s, k):
    s.swap = k[-1] == 'b'; s.boite(0, 0, 0, 1.84, 1.84, .02, '#a88c5c', TERRE)
    s.cyl(-.22, -.2, 0, .36, .52, .5, '#b8966a', CREPI); s.cyl(-.22, -.2, .34, .56, .64, .03, '#c8a45c', PAILLE); s.boite(.28, -.2, 0, .06, .22, .3, '#3a2418', BOIS); s.boite(-.22, .29, 0, .22, .06, .3, '#3a2418', BOIS)
    feu(s, .48, .5, .0, .8); s.jarre(.66, -.5, 0, 1.2); s.jarre(-.6, .66); s.buisson(.7, .1, 0, .12)
    for i in range(6): s.caps((-.75+i*.03, .5, .03+.03*(i % 2)), (-.45+i*.03, .72, .03+.03*(i % 2)), .025, BO, BOIS)
@bat(2, 'm2a', 'm2b')
def m2(s, k):
    s.swap = k[-1] == 'b'; s.boite(0, 0, 0, 1.86, 1.86, .02, '#b09464', TERRE)
    corps(s, -.18, -.28, 1.3, .98, .5, '#d2ab78', '#c49c50', 'x', .34, mt=PAILLE, deb=.22); s.porte(-.02, .21, 0, '+y', .2, .34, cadre='#8a6440'); s.fen(-.5, .21, .24, '+y'); s.fen(.47, -.3, .24, '+x', .11, .12)
    for i in range(7): s.cyl(-.8+i*.2, .82, 0, .16, .018, .018, BO)
    s.caps((-.8, .82, .12), (.4, .82, .12), .014, BO); s.jarre(.6, .3, 0, 1.3); s.jarre(.7, .48, 0, 1.); s.arbre(.62, .72, 0, .34, .2, '#7a8a50'); s.jarre(-.6, .4)
@bat(2, 'm3a', 'm3b')
def m3(s, k):
    s.swap = k[-1] == 'b'; s.boite(0, 0, 0, 1.88, 1.88, .025, '#bca478', TERRE)
    corps(s, -.38, -.2, .95, 1.36, .62, '#e6d0a2', T, 'y', .24, base='#c08a5c'); corps(s, .42, -.48, .78, .8, .44, '#dcc08e', '#a8543a', 'x', .2, base='#b8845a')
    s.porte(.42, -.075, 0, '+y', .18, .32); s.fen(-.6, .485, .34, '+y'); s.fen(-.2, .485, .34, '+y'); s.fen(.815, -.5, .24, '+x', .12, .13); s.porte(.1, .2, 0, '+x', .18, .34)
    muret(s, .12, .84, .84, .84); muret(s, .84, .1, .84, .84); s.arbre(.56, .5, 0, .4, .24, '#74884c'); s.jarre(.25, .66, 0, 1.2); s.jarre(-.76, .66, 0, 1.2); s.buisson(-.5, .72, 0, .13)
@bat(2)
def m4(s, k):
    s.boite(0, 0, 0, 1.9, 1.9, .03, '#c4b08a', DALLE)
    corps(s, -.5, -.02, .8, 1.76, .82, '#efe0be', T, 'y', .22, base='#a84c34'); corps(s, .42, -.56, .98, .72, .56, '#ead6ae', '#b05a3e', 'x', .2, base='#a84c34')
    for i in range(3): s.colonne(.06+i*.36, -.08, .03, .44, .035)
    s.pente(.42, -.14, .47, .98, .2, 0, .05, '#b05a3e', '+y')
    for y in (-.5, .1, .6): s.fen(-.09, y, .48, '+x', .12, .16)
    s.fen(-.7, .87, .5, '+y', .12, .16); s.fen(-.32, .87, .5, '+y', .12, .16); s.porte(-.5, .865, .02, '+y', .18, .34); s.fen(.92, -.56, .28, '+x', .13, .15)
    muret(s, -.06, .88, .88, .88, .2, c='#e8d6b0'); muret(s, .88, -.1, .88, .88, .2, c='#e8d6b0'); s.arbre(.5, .46, .02, .42, .25, '#6c8848'); s.cyl(.12, .55, .03, .12, .11, .11, PI, PIERRE); s.cyl(.12, .55, .13, .025, .085, .085, '#4a8a9a', PLAT); s.jarre(.72, .72, .03, 1.2)
@bat(2)
def m5(s, k):
    s.boite(0, 0, 0, 1.92, 1.92, .05, '#d0c09c', DALLE)
    corps(s, -.52, 0, .8, 1.8, 1.02, '#f2e6c8', T, 'y', .22, .05, base='#7a3a4c'); corps(s, .42, -.58, 1.02, .7, .82, '#efe0bc', T, 'x', .2, .05, base='#7a3a4c')
    s.boite(-.1, .38, .5, .12, 1.0, .05, BO, BOIS); 
    for i in range(4): s.colonne(.0+i*.3, -.1, .05, .5, .035)
    for j in range(4): s.colonne(.0, .1+j*.24, .05, .5, .035)
    s.boite(.45, -.13, .55, 1.0, .2, .06, MB, MARBRE); s.boite(-.02, .4, .55, .2, 1.0, .06, MB, MARBRE)
    for y in (-.55, -.05, .45): s.fen(-.11, y, .74, '+x', .13, .17)
    for x in (-.72, -.34): s.fen(x, .905, .7, '+y', .13, .17)
    s.porte(-.52, .905, .05, '+y', .22, .42, '#6a2c24'); s.fen(.93, -.6, .56, '+x', .14, .17); s.boite(.5, .42, .05, .42, .42, .05, MB, MARBRE); s.boite(.5, .42, .09, .34, .34, .02, '#4a94a4', PLAT); s.buisson(.82, .8, .05, .13); s.buisson(.2, .82, .05, .1, '#7a8a44'); s.cypres(.82, .1, .05, .72, .1); s.jarre(-.86, .93, .0, 1.)
@bat(2)
def m6(s, k):
    s.boite(0, 0, 0, 1.94, 1.94, .08, '#dccfae', DALLE)
    for x, w in ((-.62, .6), (.62, .6)): corps(s, x, -.1, w, 1.66, 1.0, '#f6ecd4', '#a84a38', 'y', .18, .08, base='#34506e')
    corps(s, 0, -.6, 1.7, .7, 1.24, '#f6ecd4', '#a84a38', 'x', .22, .08, base='#34506e')
    for i in range(4): s.colonne(-.24+i*.16, .7, .08, .62, .034)
    s.boite(0, .62, .7, .72, .26, .06, MB, MARBRE); s.fronton(0, .62, .76, .72, .26, .14, MB, 'y'); s.boite(0, .69, .7, .6, .02, .1, '#3c6a94')
    for x in (-.72, -.5, .5, .72): s.fen(x, .735, .72, '+y', .1, .18)
    for y in (-.6, -.2, .2, .55): s.fen(.925, y, .72, '+x', .12, .18)
    s.boite(0, .12, .08, .5, .5, .05, MB, MARBRE); s.boite(0, .12, .13, .4, .4, .015, '#4a9ab0', PLAT); s.statue(0, .12, .12, .34)
    for x in (-.9, .9): s.cypres(x, .88, .0, .75, .1)
    s.buisson(-.55, .9, .08, .1); s.buisson(.55, .9, .08, .1)
@bat(1)
def fontaine(s, k):
    s.boite(0, 0, 0, .92, .92, .05, '#cbb990', DALLE); s.boite(0, 0, .05, .66, .66, .16, '#dccdaa', PIERRE); s.boite(0, 0, .19, .54, .54, .03, '#58b0c4', PLAT); s.boite(-.27, 0, .05, .16, .66, .55, '#e4d6b4', PIERRE); s.fronton(-.27, 0, .6, .2, .72, .12, MB); s.toit(-.27, 0, .605, .2, .78, .13, T)
    for j in (-.15, .15): s.boule(-.17, j, .38, .04, .05, .05, '#b88a3c'); s.caps((-.13, j, .37), (-.04, j, .22), .013, '#a8e0ea', PLAT)
    s.jarre(.36, .38, .05, 1.1)
@bat(1)
def veille(s, k):
    s.boite(0, 0, 0, .9, .9, .03, '#a89470', TERRE); s.boite(0, 0, .02, .52, .52, .85, '#c8b48c', PIERRE); s.porte(.26, 0, .02, '+x', .16, .3); s.boite(0, 0, .87, .7, .7, .05, BO, BOIS)
    for i in (-1, 1):
        for j in (-1, 1): s.cyl(i*.3, j*.3, .92, .3, .02, .02, BO)
    for a in (-.33, .33): s.boite(a, 0, .92, .03, .68, .1, '#94683f', BOIS); s.boite(0, a, .92, .68, .03, .1, '#94683f', BOIS)
    s.croupe(0, 0, 1.2, .82, .82, .22, T); s.cyl(.36, -.36, 0, .16, .07, .08, '#8a6440', BOIS); s.cyl(.36, .34, 0, .16, .07, .08, '#8a6440', BOIS); gens(s, .1, .12, .92, '#b84a34')
@bat(2)
def medecin(s, k):
    sols(s, 2, '#d0c2a0'); corps(s, -.3, -.2, 1.1, 1.3, .72, '#f2ead6', '#4e8a80', 'x', .3, .03, base='#4e8a80'); s.porte(.255, -.2, .03, '+x', .2, .4)
    for j in (-.68, .28): s.colonne(.5, j, .03, .68, .05)
    s.pente(.42, -.2, .7, .44, 1.3, 0, .1, '#4e8a80', '+x'); s.fen(-.5, .455, .4, '+y'); s.fen(-.1, .455, .4, '+y')
    s.cyl(.55, .68, .03, .1, .16, .16, MB, MARBRE); s.caps((.55, .68, .1), (.55, .68, .62), .022, BO)
    for i in range(16): a = i*.85; s.caps((.55+.06*math.cos(a), .68+.06*math.sin(a), .14+i*.028), (.55+.06*math.cos(a+.85), .68+.06*math.sin(a+.85), .168+i*.028), .018, '#6a9a4a')
    for i in range(8): s.buisson(-.8+(i % 4)*.24, .66+(i//4)*.2, .03, .08, s.r.choice(['#7a9a4a', '#8a7aa8', '#6a8a3a']), 5)
@bat(1)
def statue(s, k):
    s.boite(0, 0, 0, .88, .88, .04, '#cfc09c', DALLE); s.statue(0, 0, .04, .95)
    for i in (-1, 1):
        for j in (-1, 1): s.buisson(i*.33, j*.33, .04, .09, '#64824a', 7)
@bat(1)
def jardin(s, k):
    s.boite(0, 0, 0, .94, .94, .03, '#7c8a48', TERRE); s.boite(0, 0, .02, .94, .16, .02, '#d8c8a0', DALLE); s.boite(0, 0, .021, .16, .94, .02, '#d8c8a0', DALLE); s.cypres(-.28, -.28, 0, .9, .12); s.arbre(.28, -.27, 0, .34, .2, '#5e8442')
    for q in range(26): i, j = s.r.choice([(-1, 1), (1, 1), (1, -1)]); s.boule(i*.28+s.r.uniform(-.14, .14), j*.28+s.r.uniform(-.14, .14), .05, .028, .028, .03, s.r.choice(['#d8506a', '#e8c04c', '#e8e0e8', '#9a5ab0']))
    s.cyl(0, 0, .03, .1, .1, .12, MB, MARBRE); s.cyl(0, 0, .125, .012, .1, .1, '#58b0c4', PLAT)
@bat(3)
def ferme(s, k):
    s.boite(0, 0, 0, 2.94, 2.94, .03, '#96703f', TERRE)
    for y, c in ((.95, '#d8b048'), (.0, '#c89c3c')): s.boite(.0, y, .03, 2.7, .82, .1, c, CHAMP)
    s.boite(.72, -.96, .03, 1.24, .8, .04, '#7a8a3c', CHAMP)
    for i in range(420): x = s.r.uniform(-1.33, 1.33); y = round(s.r.uniform(-.4, 1.34)/.143)*.143; (abs(y-.47) > .07) and s.caps((x, y, .1), (x+s.r.uniform(-.02, .02), y+s.r.uniform(-.02, .02), .2+s.r.random()*.05), .013, s.r.choice(['#ecc862', '#e0b44c', '#d0a03c']))
    corps(s, -.8, -.95, .95, .72, .46, '#d8b684', '#c49c50', 'x', .28, mt=PAILLE, deb=.16); s.porte(-.7, -.585, 0, '+y', .2, .32, cadre='#8a6440'); s.boule(.05, -.62, .1, .19, .19, .2, '#d8b454', PAILLE); gens(s, .4, .47, .03, '#c8a070'); gens(s, -.7, .47, .03, '#a86a4a')
@bat(3)
def oliveraie(s, k):
    s.boite(0, 0, 0, 2.92, 2.92, .02, '#a88a54', TERRE)
    for i in range(3):
        for j in range(3):
            if (i, j) != (0, 0): s.arbre(-1+i*.98+s.r.uniform(-.08, .08), -1+j*.98+s.r.uniform(-.08, .08), .0, .4, .3, s.r.choice(['#8a9a6a', '#7e9060', '#94a074']), '#6a5440', 50, .8)
    corps(s, -.98, -.98, .7, .7, .42, '#dcc08e', T, 'x', .2); s.porte(-.95, -.625, 0, '+y', .16, .3); s.boite(.5, .5, .02, .26, .2, .1, '#8a6440', BOIS); gens(s, .2, .55, 0, '#d0b080'); gens(s, -.4, .1, 0, '#8a9a5a')
def mouton(s, x, y, a=0): 
    dx, dy = math.cos(a), math.sin(a); s.boule(x, y, .12, .085, .085, .07, '#efe8d8', FEUILLE); s.boule(x+dx*.09, y+dy*.09, .15, .035, .035, .035, '#4a3a30')
    for i in (-1, 1): s.cyl(x+i*.04, y+i*.02, 0, .08, .012, .012, '#4a3a30')
@bat(3)
def bergerie(s, k):
    s.boite(0, 0, 0, 2.92, 2.92, .02, '#8c9450', TERRE); corps(s, -.85, -.85, 1.06, 1.06, .46, '#c8a070', '#b8924c', 'y', .32, mt=PAILLE, deb=.18); s.porte(-.31, -.8, 0, '+x', .3, .32, cadre='#8a6440')
    for a in range(12):
        t = -1.38+a*.25
        for x, y in ((t, 1.38), (1.38, t)): s.cyl(x, y, 0, .2, .018, .018, BO)
    for z in (.08, .16): s.caps((-1.38, 1.38, z), (1.38, 1.38, z), .014, BO); s.caps((1.38, -1.38, z), (1.38, 1.38, z), .014, BO)
    for x, y in ((.3, .4), (.6, .1), (.75, .75), (-.1, .9), (.2, .85), (-.6, .6), (1., .3), (.5, -.5), (.95, -.8)): mouton(s, x, y, s.r.random()*6)
    s.boite(-.8, 1.0, 0, .5, .16, .1, BO, BOIS); gens(s, -.2, .35, 0, '#7a8a9a', .24); s.arbre(1.05, -1.1, 0, .45, .28, '#6a8444')
@bat(2)
def pecherie(s, k):
    s.boite(0, 0, 0, 1.9, 1.9, .05, '#a8895c', BOIS)
    corps(s, -.45, -.4, .86, .9, .44, '#c8b48c', '#6a7a84', 'y', .24, .05, m=BOIS); s.porte(-.45, .06, .05, '+y', .2, .32)
    for i in range(3): s.cyl(.3+i*.28, -.6, .05, .42, .016, .016, BO)
    s.caps((.3, -.6, .45), (.86, -.6, .45), .012, BO)
    for i in range(18): x = .3+s.r.random()*.56; s.caps((x, -.6, .44), (x+s.r.uniform(-.06, .06), -.58, .15), .007, '#6a7a6a')
    s.boule(.35, .45, .09, .46, .17, .1, '#8a5a38', BOIS); s.boule(.35, .45, .13, .4, .125, .08, '#5a3a24', BOIS); s.caps((.1, .45, .1), (.1, .45, .5), .014, BO); s.jarre(-.7, .4, .05); s.jarre(-.55, .5, .05); s.boite(-.2, .7, .05, .3, .22, .1, '#94683f', BOIS)
    for i in range(6): s.boule(-.2+s.r.uniform(-.1, .1), .7+s.r.uniform(-.06, .06), .17, .05, .02, .018, '#a8c0c8')
@bat(2)
def bucheron(s, k):
    s.boite(0, 0, 0, 1.88, 1.88, .02, '#9a7c4c', TERRE); corps(s, -.4, -.45, .9, .8, .46, '#8a6440', '#6a7040', 'x', .28, m=BOIS, mt=PAILLE, deb=.18); s.porte(-.4, -.045, 0, '+y', .2, .32, cadre=BO)
    for a, z in ((0, .07), (.15, .07), (.3, .07), (.075, .2), (.225, .2), (.15, .33)): s.caps((-.05, .45+a, z), (.8, .45+a, z), .068, '#8a5e3a', BOIS); s.boule(.86, .45+a, z, .016, .055, .055, '#d8ac74')
    s.cyl(.55, -.35, 0, .14, .1, .09, '#a8784a', BOIS); s.caps((.55, -.35, .14), (.68, -.28, .4), .014, BO); s.boite(.55, -.35, .13, .1, .03, .08, '#b88a4c'); s.cyl(-.6, .5, 0, .12, .09, .08, '#a8784a', BOIS); gens(s, .62, -.1, 0, '#8a6a4a', .24)
@bat(2)
def carriere(s, k):
    s.boite(0, 0, 0, 1.9, 1.9, .02, '#c8bca0', TERRE); s.boite(-.4, -.4, 0, 1.0, 1.0, .5, '#e6dfce', ROCHE); s.boite(-.55, -.55, .4, .7, .7, .45, '#efe8d8', ROCHE); s.boite(.1, -.62, 0, .7, .5, .28, '#e0d8c4', ROCHE)
    for x, y, a in ((.55, .15, 10), (.3, .55, -20), (.7, .6, 40), (-.3, .66, 5)): s.boite(x, y, .02, .3, .2, .18, '#f4eee0', MARBRE, a)
    s.caps((.0, .35, 0), (.2, .05, 1.15), .03, BO, BOIS); s.caps((.38, .2, 0), (.2, .05, 1.15), .03, BO, BOIS); s.caps((.2, .05, 1.1), (.55, .15, .24), .008, '#4a3828'); gens(s, .1, .72, 0, '#c8a878', .24); gens(s, -.05, -.02, .5, '#a87a5a', .24)
@bat(2)
def mine(s, k):
    s.boite(0, 0, 0, 1.9, 1.9, .02, '#8a7458', TERRE)
    for x, y, r, h in ((-.42, -.48, .56, .95), (-.62, .05, .36, .55), (.2, -.62, .4, .62), (-.16, -.12, .4, .6)): roche(s, x, y, r, h, '#8a7460')
    s.boite(.12, .02, 0, .12, .42, .42, '#1c1410', PLAT)
    for j in (-.2, .24): s.boite(.18, j, 0, .08, .07, .44, BO, BOIS)
    s.boite(.18, .02, .44, .1, .56, .07, BO, BOIS); s.boite(.6, .3, .06, .34, .24, .16, '#7a5638', BOIS)
    for i in range(16): s.boule(.6+s.r.uniform(-.13, .13), .3+s.r.uniform(-.09, .09), .23, .045, .045, .04, s.r.choice(['#4a9a84', '#5aac8c', '#9a6a4a']), ROCHE)
    for i in range(12): s.boule(-.35+s.r.uniform(-.25, .25), .65+s.r.uniform(-.15, .15), .05, .06, .06, .05, s.r.choice(['#4a9a84', '#7a6a58']), ROCHE)
    gens(s, .72, -.3, 0, '#a8846a', .24)
def atelier(s, mur, toit, base): 
    s.boite(0, 0, 0, 1.9, 1.9, .03, '#b8a074', DALLE); corps(s, -.35, -.35, 1.1, 1.1, .6, mur, toit, 'x', .28, .03, base=base); s.porte(.205, -.35, .03, '+x', .26, .4); s.fen(-.6, .205, .34, '+y', .13); s.fen(-.15, .205, .34, '+y', .13)
@bat(2)
def pressoir(s, k):
    atelier(s, '#e0c896', '#8a7a3a', '#7a7a3c'); s.cyl(.5, .5, .03, .16, .32, .32, PI, PIERRE); s.cyl(.5, .5, .18, .02, .26, .26, '#6a7034', PLAT); s.boule(.5, .5, .3, .1, .2, .17, '#b8a888', PIERRE); s.caps((.5, .1, .3), (.5, .95, .3), .02, BO)
    for x, y in ((-.7, .5), (-.52, .56), (-.34, .5), (-.6, .72), (-.4, .74), (-.2, .7)): s.jarre(x, y, .03, 1.35, '#c06a3c')
@bat(2)
def tisserand(s, k):
    atelier(s, '#e8d2aa', '#a8543e', '#7a4a6a')
    for i, c in enumerate(['#b0384a', '#3c6aa0', '#e0b048']): x = -.6+i*.42; s.cyl(x-.15, .62, .03, .5, .014, .014, BO); s.cyl(x+.15, .62, .03, .5, .014, .014, BO); s.caps((x-.15, .62, .52), (x+.15, .62, .52), .014, BO); s.boite(x, .62, .15, .24, .025, .36, c)
    s.cyl(.6, .4, .03, .16, .15, .16, '#8a6440', BOIS); s.boule(.6, .4, .19, .14, .14, .07, '#efe8d8', FEUILLE); s.cyl(.66, .76, .03, .14, .12, .13, '#7a5638', BOIS); s.cyl(.66, .76, .16, .015, .1, .1, '#8a3a7a', PLAT)
@bat(2)
def bronzier(s, k):
    atelier(s, '#cfae80', '#7a4634', '#5a3a34'); s.boule(.5, .52, .02, .28, .28, .42, '#a86a48', CREPI); s.boite(.5, .78, .06, .18, .1, .16, '#ff9a3c', PLAT, 0, 1.); s.cyl(.5, .52, .38, .2, .09, .07, '#8a5a40', CREPI); s.cyl(-.2, -.35, .7, .5, .1, .08, '#8a5a40', CREPI)
    s.cyl(-.3, .6, .03, .14, .07, .07, BO, BOIS); s.boite(-.3, .6, .17, .2, .1, .06, '#6a5a50')
    for i in range(3): s.boule(-.8+i*.16, .42, .2, .1, .03, .1, '#d89a44')
    gens(s, -.1, .74, .03, '#7a4a3a', .25)
@bat(3)
def grenier(s, k):
    sols(s, 3, '#c0aa7c')
    for i, y in enumerate((-.92, .0, .92)):
        for q in range(5): s.cyl(-1.1+q*.55, y+.25, .03, .16, .05, .05, PI, PIERRE); s.cyl(-1.1+q*.55, y-.25, .03, .16, .05, .05, PI, PIERRE)
        s.boite(-.1, y, .19, 2.4, .66, .5, '#e6cf9e', CREPI); s.boite(-.1, y, .19, 2.42, .68, .1, '#b8784c', CREPI); s.fronton(-.1, y, .69, 2.4, .66, .22, '#e6cf9e', m=CREPI); s.toit(-.1, y, .69, 2.52, .8, .26, '#b8623e'); s.porte(1.1, y, .19, '+x', .22, .36)
        for x in (-.9, -.35, .2, .75): s.fen(x, y+.335, .5, '+y', .1, .07)
    for i in range(7): s.boule(1.32, -.6+i*.2+s.r.uniform(-.03, .03), .1, .085, .085, .09, '#d8b878', PAILLE)
@bat(3)
def entrepot(s, k):
    sols(s, 3, '#b8a47c'); corps(s, -.5, -.5, 1.8, 1.8, .74, '#d8c090', T, 'x', .42, .03, base='#8a6a4a'); s.porte(.405, -.5, .03, '+x', .5, .56, '#6a4a30')
    for x in (-1.1, -.6, -.1): s.fen(x, .405, .5, '+y', .14, .1)
    def caisse(x, y, z=.03, e=.24): s.boite(x, y, z, e, e, e*.85, s.r.choice(['#9a7044', '#a87c4c', '#8a6238']), BOIS, s.r.uniform(-8, 8))
    for x, y, z in ((.85, -.9, .03), (1.12, -.9, .03), (.98, -.88, .24), (.85, -.6, .03), (1.15, -.2, .03), (-1.1, .8, .03), (-.8, .82, .03), (-.95, .82, .24), (-1.1, 1.1, .03)): caisse(x, y, z)
    for i in range(12): s.jarre(-.35+(i % 6)*.17, .85+(i//6)*.18, .03, 1.2, s.r.choice(['#c06a3c', '#b8623a', '#d08a58']))
    for i in range(3): s.boite(.95, .6+i*.02, .03+i*.12, .5, .3, .12, '#f0e8d8', MARBRE)
    for a, z in ((0, .09), (.15, .09), (.075, .21)): s.caps((.6, 1.08+a, z), (1.25, 1.08+a, z), .065, '#8a5e3a', BOIS)
@bat(3)
def agora(s, k):
    sols(s, 3, '#d8c8a4', DALLE, .05)
    s.boite(-1.05, 0, .05, .6, 2.7, .78, '#efe0bc', CREPI); s.boite(-1.1, 0, .05, .72, 2.72, .2, BL)
    s.boite(0, -1.05, .05, 2.7, .6, .78, '#efe0bc', CREPI)
    for i in range(8): s.colonne(-.5+i*.24+.12, -.5, .05, .7, .04); s.colonne(-.5, -.38+i*.24, .05, .7, .04)
    s.toit(-.92, .0, .83, 1.0, 2.78, .3, T, 'y'); s.toit(.0, -.92, .83, 2.78, 1.0, .3, T, 'x'); s.fronton(-.92, 0, .83, .9, 2.72, .27, '#efe0bc', 'y'); s.fronton(0, -.92, .83, 2.72, .9, .27, '#efe0bc')
    for x, y, c, a in ((.1, .15, '#c8483c', 'x'), (.75, .1, '#e0b04c', 'x'), (1.15, .7, '#4a7aa8', 'y'), (.1, .75, '#e8e0d0', 'x'), (.6, 1.12, '#5a9a7a', 'x')): etal(s, x, y, c, a, .05)
    for x, y, c in ((.45, .5, '#e8e0cc'), (.6, .62, '#b84a5a'), (.2, 1.15, '#5a8ab0'), (1.2, .2, '#d8b060'), (-.2, .5, '#e8e0cc'), (1.05, 1.2, '#8a6a9a')): gens(s, x, y, .05, c)
@bat(3)
def port(s, k):
    s.boite(0, 0, 0, 2.94, 2.94, .08, '#c8b890', PIERRE); s.boite(-.75, -.75, .08, 1.2, 1.2, .6, '#e6d2a6', CREPI); s.boite(-.75, -.75, .08, 1.22, 1.22, .16, BL); s.croupe(-.75, -.75, .68, 1.4, 1.4, .42, T); s.porte(-.7, -.145, .08, '+y', .26, .42); s.fen(-.145, -.75, .42, '+x', .2, .14)
    for i in range(5): s.cyl(-1.3+i*.65, 1.38, .0, .26, .05, .05, BO, BOIS); s.cyl(1.38, -1.3+i*.65, .0, .26, .05, .05, BO, BOIS)
    s.caps((.55, .3, .08), (.55, .3, 1.15), .045, BO, BOIS); s.caps((.55, .3, 1.1), (1.25, 1.0, 1.35), .03, BO, BOIS); s.caps((1.25, 1.0, 1.35), (1.25, 1.0, .5), .008, '#4a3828'); s.boite(1.25, 1.0, .3, .24, .24, .2, '#a87c4c', BOIS)
    for i in range(10): s.jarre(-1.1+(i % 5)*.17, .4+(i//5)*.18, .08, 1.2, s.r.choice(['#c06a3c', '#d08a58']))
    for x, y in ((.9, -.9), (1.15, -.85), (1., -.6), (-.2, 1.), (.05, 1.05)): s.boite(x, y, .08, .24, .24, .2, s.r.choice(['#9a7044', '#a87c4c']), BOIS, s.r.uniform(-9, 9))
    gens(s, .2, .8, .08, '#4a7aa8'); gens(s, .9, .2, .08, '#c8a070'); gens(s, -.9, 1., .08, '#b84a5a')
@bat(2)
def autel(s, k):
    sols(s, 2, '#d4c6a4', DALLE, .05)
    for i in range(4): s.boite(0, 0, .05+i*.08, 1.4-.26*i, 1.4-.26*i, .08, '#e6dabf' if i % 2 else '#d8caa8', PIERRE)
    s.boite(0, 0, .37, .44, .44, .24, MB, MARBRE); s.boite(0, 0, .59, .5, .5, .04, '#e0b050'); feu(s, 0, 0, .62, 1.5)
    for i in (-1, 1):
        for j in (-1, 1): s.colonne(i*.8, j*.8, .05, .72, .055); aigle(s, i*.8, j*.8, .77, .62)
def temple_(s, toit, frise, symb):
    s.boite(0, 0, 0, 2.94, 2.94, .04, '#cdbd98', DALLE); temple(s, -.18, -.12, .04, 2.2, 1.56, 6, 4, .78, .068, toit, frise); feu(s, 1.2, .95, .04, 1.2); feu(s, 1.2, -1.15, .04, 1.2); s.cyl(.0, 1.18, .04, .12, .2, .2, MB, MARBRE); symb(s, .0, 1.18, .16)
def sy_ble(s, x, y, z):
    for i in range(9): a = i*.7; s.caps((x, y, z), (x+.1*math.cos(a), y+.1*math.sin(a), z+.42), .012, '#e8b850'); s.boule(x+.1*math.cos(a), y+.1*math.sin(a), z+.46, .025, .025, .06, '#f0c860')
def sy_trident(s, x, y, z):
    c = '#d8a848'; s.caps((x, y, z), (x, y, z+.72), .02, c)
    s.caps((x-.13, y, z+.5), (x+.13, y, z+.5), .02, c)
    for i in (-1, 1): s.caps((x+i*.13, y, z+.5), (x+i*.13, y, z+.7), .02, c)
def sy_chouette(s, x, y, z): s.boule(x, y, z+.17, .11, .1, .17, '#f0e6cc', MARBRE); s.boule(x, y, z+.37, .1, .1, .09, '#f0e6cc', MARBRE); [s.boule(x+.05*i, y+.09, z+.38, .035, .02, .035, '#e0a840') or s.boule(x+.05*i, y+.105, z+.38, .014, .012, .014, '#201820') for i in (-1, 1)]
def sy_casque(s, x, y, z): s.caps((x-.16, y, z), (x-.16, y, z+.8), .015, BO); s.cyl(x-.16, y, z+.78, .12, .03, .002, '#d8a848'); s.boule(x+.03, y+.03, z+.2, .17, .05, .17, '#c8443a'); s.boule(x+.03, y+.05, z+.2, .06, .05, .06, '#e8b850'); s.boule(x+.03, y, z+.46, .09, .09, .1, '#d8a848'); [s.boule(x+.03+q*.03-.09, y, z+.57-abs(q-3)*.012, .025, .02, .05, '#c8443a') for q in range(7)]
def sy_lyre(s, x, y, z):
    c = '#e8b850'; s.boule(x, y, z+.1, .13, .06, .1, c)
    for i in (-1, 1): s.caps((x+i*.1, y, z+.12), (x+i*.15, y, z+.32), .02, c); s.caps((x+i*.15, y, z+.32), (x+i*.09, y, z+.48), .02, c)
    s.caps((x-.13, y, z+.44), (x+.13, y, z+.44), .016, c)
    for i in range(4): s.caps((x-.05+i*.033, y, z+.12), (x-.05+i*.033, y, z+.44), .005, '#f8f0e0')
def sy_raisin(s, x, y, z): s.cyl(x, y, z, .2, .06, .13, '#d8a848'); [s.boule(x+math.cos(i*2.4)*(.1-.02*(i//6)), y+math.sin(i*2.4)*(.1-.02*(i//6)), z+.22+.055*(i//6), .042, .042, .042, '#7a3a8a') for i in range(24)]; s.boule(x, y, z+.46, .05, .05, .03, '#6a8a3a')
for n, a in dict(t_demeter=('#b8923c', '#6a7a34', sy_ble), t_poseidon=('#3e7a8c', '#2c5a84', sy_trident), t_athena=('#7a8088', '#54708c', sy_chouette), t_ares=('#8a2e2a', '#7a2420', sy_casque), t_apollon=('#d89a3c', '#c8742c', sy_lyre), t_dionysos=('#7a4478', '#5e3064', sy_raisin)).items(): F[n] = (3, lambda s, k, a=a: temple_(s, *a), n)
@bat(3)
def theatre(s, k):
    s.boite(0, 0, 0, 2.94, 2.94, .03, '#b8a47c', TERRE); N = 6
    for i in range(N):
        R = 1.42-.17*i; h = .92-.14*i
        for q in range(15):      # gradins en demi-cercle, ouverts vers le bas de l'écran
            a = math.radians(135+q*180/14); x, y = .22+R*math.cos(a)*.97, .22+R*math.sin(a)*.97; s.boite(x, y, .03, .19, R*.235+.02, h, '#e6d8b4' if (i+q//5) % 2 else '#dccca4', PIERRE, math.degrees(a))
    s.cyl(.22, .22, .03, .02, .42, .42, '#d8b888', DALLE); s.boite(.86, .86, .03, .3, 1.5, .24, '#d8c49c', PIERRE, 45); s.boite(1.0, 1.0, .03, .16, 1.3, .52, '#e8d6b0', PIERRE, 45)
    for j in range(5): t = -.52+j*.26; s.colonne(.83-t*.707, .83+t*.707, .27, .36, .03)
    s.boite(.88, .88, .62, .3, 1.36, .05, MB, MARBRE, 45)
    for x, y, c in ((.2, .3, '#e8e0cc'), (.36, .16, '#b84a5a')): gens(s, x, y, .05, c)
    for q in range(26): i = s.r.randrange(1, 5); a = math.radians(150+s.r.random()*150); R = 1.42-.17*i; gens(s, .22+R*math.cos(a), .22+R*math.sin(a), .93-.14*i, s.r.choice(['#e8e0cc', '#b84a5a', '#5a8ab0', '#d8b060', '#7a9a6a']), .17)
@bat(3)
def gymnase(s, k):
    sols(s, 3, '#d4c49c', DALLE, .05); s.boite(.05, .05, .05, 1.7, 1.7, .012, '#d8b478', TERRE)
    s.boite(-1.2, 0, .05, .36, 2.76, .66, '#efe0bc', CREPI); s.boite(0, -1.2, .05, 2.76, .36, .66, '#efe0bc', CREPI)
    for i in range(9): t = -.86+i*.27; s.colonne(t, -.9, .05, .6, .036); s.colonne(-.9, t, .05, .6, .036); s.colonne(t, 1.3, .05, .6, .036); s.colonne(1.3, t, .05, .6, .036)
    s.pente(-1.08, 0, .7, .72, 2.86, 0, .2, T, '+x'); s.pente(0, -1.08, .7, 2.86, .72, 0, .2, T, '+y'); s.boite(.2, 1.3, .65, 2.4, .13, .07, MB, MARBRE); s.boite(1.3, .2, .65, .13, 2.4, .07, MB, MARBRE)
    s.statue(.75, -.5, .05, .6, '#c88a44', UNI)
    for x, y in ((0, .1), (.14, .16), (.5, .6), (-.4, .7), (.8, .3)): s.cyl(x, y, .06, .17, .035, .04, '#b87a50'); s.boule(x, y, .27, .034, .034, .04, '#a86a44'); s.caps((x, y, .2), (x+.09, y+.05, .24), .014, '#b87a50')
@bat(3)
def caserne(s, k):
    s.boite(0, 0, 0, 2.94, 2.94, .04, '#b89c6c', TERRE)
    corps(s, -1.05, 0, .72, 2.7, .7, '#d0b484', '#8a3a30', 'y', .24, .04, base='#7a2c28'); corps(s, .3, -1.05, 2.1, .72, .7, '#d0b484', '#8a3a30', 'x', .24, .04, base='#7a2c28')
    for y in (-.4, .2, .8): s.fen(-.68, y, .4, '+x', .1, .12)
    for x in (.0, .5, 1.0): s.fen(x, -.68, .4, '+y', .1, .12)
    s.boite(1.18, 1.18, .04, .46, .46, 1.0, '#c4a878', PIERRE); s.croupe(1.18, 1.18, 1.04, .62, .62, .26, '#8a3a30'); muret(s, -.6, 1.36, .9, 1.36, .3, .1, '#c4a878', PIERRE); muret(s, 1.36, -.6, 1.36, .9, .3, .1, '#c4a878', PIERRE)
    for i in range(5): x = -.4+i*.24; s.boule(x, 1.43, .2, .09, .03, .09, '#c8443a'); s.boule(x, 1.455, .2, .035, .02, .035, '#e8c060')
    for x, y in ((.0, .1), (.3, .1), (.6, .1), (.0, .45), (.3, .45), (.6, .45)): hoplite(s, x, y, .04, '#c8443a')
    s.cyl(-.4, -.2, .04, .4, .03, .03, BO); s.boule(-.4, -.2, .4, .09, .09, .14, '#c8a45c', PAILLE)
def hoplite(s, x, y, z, c, h=.27, lance=True):
    s.cyl(x, y, z, h*.35, .02, .035, '#b07a54'); s.cyl(x, y, z+h*.3, h*.42, .05, .042, c); s.boule(x, y, z+h*.85, .036, .036, .043, '#d8a848'); s.boule(x-.01, y, z+h*1.02, .045, .013, .025, '#e8e0d0'); s.boule(x+.045, y+.035, z+h*.52, .035, .062, .065, '#c89040')
    if lance: s.caps((x+.01, y-.06, z), (x+.01, y-.06, z+h*1.55), .008, '#5a3a24')
@bat(1)
def tour(s, k):
    s.boite(0, 0, 0, .96, .96, .12, '#b8a47c', PIERRE); s.boite(0, 0, .1, .82, .82, 1.35, '#cdb98e', PIERRE); s.boite(0, 0, 1.42, .96, .96, .1, '#d8c69c', PIERRE)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j: s.boite(i*.39, j*.39, 1.52, .18, .18, .16, '#d8c69c', PIERRE)
    s.fen(.41, 0, .9, '+x', .07, .2); s.fen(0, .41, .9, '+y', .07, .2); s.porte(0, .41, .1, '+y', .2, .32); hoplite(s, .1, .1, 1.52, '#4a7aa8')
@bat(1)
def mur(s, k):
    s.boite(0, 0, 0, 1, 1, .62, '#c8b48a', PIERRE); s.boite(0, 0, .62, 1, 1, .03, '#d4c298', DALLE)
    for i in (-1, 1):
        for j in (-1, 0, 1): s.boite(i*.44, j*.34, .65, .12, .19, .13, '#d4c298', PIERRE); s.boite(j*.34, i*.44, .65, .19, .12, .13, '#d4c298', PIERRE)
@bat(4)
def w_temple(s, k):
    s.boite(0, 0, 0, 3.94, 3.94, .06, '#cdbd98', DALLE); s.boite(-.1, -.1, .06, 3.6, 2.9, .22, '#dccfb2', PIERRE); temple(s, -.1, -.1, .28, 3.1, 2.3, 9, 6, 1.15, .09, '#c8a050', '#2c5a94', marches=4)
    for x in (-1.3, -.4, .5, 1.4): feu(s, x, 1.65, .06, 1.5); 
    s.statue(1.72, 1.7, .06, .7); s.statue(1.72, -1.75, .06, .7)
@bat(4)
def w_colosse(s, k):
    s.boite(0, 0, 0, 3.94, 3.94, .08, '#cdbd98', DALLE)
    for i in range(3): s.boite(0, 0, .08+i*.16, 2.4-.4*i, 2.4-.4*i, .16, '#e6dabf' if i % 2 else '#d8caa8', PIERRE)
    c = '#c88a3c'; z = .56
    for j in (-1, 1): s.caps((0, j*.2, z+.1), (0, j*.17, z+1.05), .13, c); s.boule(.08, j*.2, z+.06, .2, .1, .08, c); s.caps((0, j*.17, z+.6), (0, j*.15, z+1.2), .15, c)
    s.cyl(0, 0, z+.95, .5, .36, .27, '#d49a48'); s.boule(0, 0, z+1.62, .25, .32, .36, c); s.boule(0, 0, z+1.86, .2, .37, .17, c); s.cyl(0, 0, z+1.95, .2, .1, .09, c); s.boule(0, 0, z+2.26, .155, .15, .19, c)
    s.caps((0, .36, z+1.88), (-.05, .66, z+2.02), .09, c); s.caps((-.05, .66, z+2.02), (-.02, .7, z+2.42), .075, c)
    for i, (p, q) in enumerate((((-.02, .35, z+2.62), (-.02, .62, z+2.44)), ((-.02, .62, z+2.44), (-.02, .74, z+2.56)), ((-.02, .74, z+2.56), (-.02, 1.05, z+2.32)))): s.caps(p, q, .035, '#ffe08a', PLAT)
    s.caps((0, -.36, z+1.88), (.02, -.55, z+1.45), .09, c); s.caps((.02, -.55, z+1.45), (.16, -.42, z+1.1), .07, c); s.boite(-.1, -.44, z+.2, .16, .3, 1.1, '#a8402e')
    s.boule(.07, 0, z+2.16, .12, .13, .15, '#b87a34', FEUILLE); s.boule(-.03, 0, z+2.32, .16, .16, .13, '#b87a34', FEUILLE); s.cyl(0, 0, z+2.3, .05, .165, .165, '#f0c860')
    for i in (-1, 1):
        for j in (-1, 1): s.cypres(i*1.6, j*1.6, .08, 1., .15)
@bat(4)
def w_phare(s, k):
    s.boite(0, 0, 0, 3.94, 3.94, .1, '#c8b890', PIERRE); s.boite(0, 0, .1, 2.8, 2.8, .4, '#d8c8a0', PIERRE); s.boite(0, 0, .5, 1.5, 1.5, 1.5, '#ece2ca', PIERRE); s.boite(0, 0, 2.0, 1.66, 1.66, .1, MB, MARBRE); s.cyl(0, 0, 2.1, 1.0, .55, .5, '#efe6d0', PIERRE); s.cyl(0, 0, 3.1, .08, .6, .6, MB, MARBRE)
    for i in range(8): a = i*math.pi/4; s.colonne(.42*math.cos(a), .42*math.sin(a), 3.18, .5, .04)
    s.cyl(0, 0, 3.68, .06, .52, .52, MB, MARBRE); s.cyl(0, 0, 3.74, .3, .5, .04, '#c8a050'); feu(s, 0, 0, 3.2, 2.4)
    for z in (.8, 1.3): s.fen(.75, -.3, z, '+x', .12, .24); s.fen(.75, .3, z, '+x', .12, .24); s.fen(-.3, .75, z, '+y', .12, .24); s.fen(.3, .75, z, '+y', .12, .24)
    s.porte(0, 1.4, .1, '+y', .36, .34); 
    for i in range(6): s.jarre(-1.6+i*.2, 1.7, .1, 1.3)
@bat(4)
def w_biblio(s, k):
    s.boite(0, 0, 0, 3.94, 3.94, .08, '#d4c49c', DALLE); s.boite(-1.35, 0, .08, .9, 3.5, 1.05, '#efe0bc', CREPI); s.boite(-1.35, 0, .08, .92, 3.52, .25, '#7a3a4c'); s.boite(0, -1.35, .08, 3.5, .9, 1.05, '#efe0bc', CREPI)
    for i in range(10): t = -.68+i*.27; s.colonne(t, -.62, .08, .9, .05); s.colonne(-.62, t, .08, .9, .05)
    s.toit(-1.2, 0, 1.13, 1.35, 3.62, .36, '#4e8a80', 'y'); s.toit(0, -1.2, 1.13, 3.62, 1.35, .36, '#4e8a80'); s.fronton(-1.2, 0, 1.13, 1.2, 3.52, .32, '#efe0bc', 'y'); s.fronton(0, -1.2, 1.13, 3.52, 1.2, .32, '#efe0bc')
    s.cyl(-1.2, -1.2, 1.1, .7, .72, .72, '#efe6d0', PIERRE); s.boule(-1.2, -1.2, 1.8, .72, .72, .55, '#c8a050', UNI); s.boite(.55, .55, .08, 1.0, 1.0, .06, MB, MARBRE); s.boite(.55, .55, .14, .84, .84, .015, '#4a9ab0', PLAT); s.statue(.55, .55, .12, .75)
    for x, y in ((1.6, .3), (1.6, 1.5), (.3, 1.6), (1.0, 1.7)): s.cypres(x, y, .08, .9, .13)
    for x, y, c in ((0, .6, '#e8e0cc'), (.1, 1.2, '#5a8ab0'), (1.3, 1., '#b84a5a'), (.0, .72, '#d8b060')): gens(s, x, y, .08, c, .24)
@bat(4)
def chantier(s, k):
    s.boite(0, 0, 0, 3.9, 3.9, .03, '#b89c6c', TERRE); s.boite(-.2, -.2, .03, 2.8, 2.6, .24, '#dccfb2', PIERRE)
    for i, h in enumerate((.9, .7, .45, .3)): s.cyl(-1.3+i*.7, .85, .27, h, .12, .11, MB, MARBRE)
    for i in range(3): s.cyl(-1.3+i*.7, -1.1, .27, .9, .12, .11, MB, MARBRE)
    for x in (-1.6, -.5, .6):
        for y in (1.1, 1.4): s.cyl(x, y, 0, 1.4, .025, .025, BO)
    for z in (.6, 1.2): s.boite(-.5, 1.25, z, 2.4, .36, .035, '#94683f', BOIS)
    s.caps((1.2, -.6, 0), (.9, 0, 2.2), .05, BO, BOIS); s.caps((1.4, .5, 0), (.9, 0, 2.2), .05, BO, BOIS); s.caps((.9, 0, 2.15), (.9, 0, .8), .01, '#4a3828'); s.boite(.9, 0, .55, .4, .3, .25, '#f4eee0', MARBRE)
    for i in range(8): s.boite(1.0+s.r.random()*.7, .9+s.r.random()*.8, .03, .36, .24, .2, '#f0e8d8', MARBRE, s.r.random()*90)
    for x, y in ((.2, 1.7), (1.6, .2), (-.4, 0), (-1.7, .2)): gens(s, x, y, .03, s.r.choice(['#c8a878', '#a87a5a']), .25)
@bat(1)
def ruine(s, k):
    s.boite(0, 0, 0, .9, .9, .015, '#5a4a40', TERRE)
    for i in range(16): s.boite(s.r.uniform(-.34, .34), s.r.uniform(-.34, .34), 0, s.r.uniform(.08, .24), s.r.uniform(.08, .2), s.r.uniform(.05, .2), s.r.choice(['#8a7a64', '#6a5a4c', '#4a3c34', '#a05a40']), PIERRE, s.r.random()*90)
    s.caps((-.3, -.1, .1), (.2, .15, .34), .03, '#2e2420', BOIS); s.caps((.25, -.3, .05), (.1, .2, .26), .026, '#2e2420', BOIS)
# ---------- nature
@bat(1)
def pin(s, k):
    for x, y, h, r in ((-.2, -.18, .72, .3), (.24, .2, .55, .24)): s.arbre(x, y, 0, h, r, '#4c6a34', '#6a4c34', 44, .62)
@bat(1)
def chene(s, k):
    for x, y, h, r in ((.18, -.2, .42, .27), (-.22, .1, .5, .3), (.2, .28, .32, .2)): s.arbre(x, y, 0, h, r, s.r.choice(['#5c7a34', '#6a8438', '#547030']), n=40)
@bat(1)
def cypres(s, k): s.cypres(-.18, .1, 0, 1.15, .15); s.cypres(.22, -.16, 0, .85, .13); s.buisson(.2, .28, 0, .14)
@bat(1)
def garrigue(s, k):
    for i in range(7): s.buisson(s.r.uniform(-.36, .36), s.r.uniform(-.36, .36), 0, s.r.uniform(.07, .14), s.r.choice(['#7a8444', '#8a8a4c', '#9a7a9a', '#6a7c3c']), 7)
    s.boule(.1, -.2, 0, .12, .1, .08, '#a89c88', ROCHE)
def roche(s, x, y, r, h, c, n=26):
    pl = [(0, 0, -1, 0)]
    for i in range(n):
        a = i*2.399963+s.r.uniform(-.3, .3); e = s.r.uniform(-.05, .95)**1.3 if i % 4 else s.r.uniform(.5, .98); e = e.real; k = math.sqrt(max(0, 1-e*e)); N = (k*math.cos(a), k*math.sin(a), e*r/h*1.1+.02); q = s.r.uniform(.78, 1.02)
        d = q*math.sqrt((N[0]*r)**2+(N[1]*r)**2+(N[2]*h)**2); pl.append((*N, d+N[0]*x+N[1]*y))
    s.convexe([(x+i*r, y+j*r, k*h) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)], pl, c, ROCHE)
def pics(s, L, c):
    for x, y, r, h in L:
        roche(s, x, y, r, h, c)
        for q in range(3): a = s.r.uniform(-.6, 2.2); roche(s, x+math.cos(a)*r*.75, y+math.sin(a)*r*.75, r*.42, h*s.r.uniform(.25, .5), c, 18)
@bat(1)
def roc1(s, k): pics(s, ((-.1, -.1, .42, .95), (.25, .2, .3, .5), (-.3, .28, .26, .4)), '#a09480')
@bat(1)
def roc2(s, k): pics(s, ((.05, -.12, .45, .62), (-.25, .2, .3, .42), (.3, .26, .22, .28)), '#a89a84'); s.buisson(.05, .36, 0, .1)
@bat(1)
def roc3(s, k): pics(s, ((0, 0, .5, 1.35), (.3, .1, .3, .7), (-.28, .22, .3, .75)), '#988c7a')
@bat(1)
def cuivre(s, k):
    pics(s, ((-.05, -.08, .4, .6), (.24, .24, .25, .36)), '#8a7460')
    for i in range(26): a, b = s.r.uniform(-.5, 2.2), s.r.uniform(.15, .9); s.boule(-.05+.4*math.cos(a)*math.cos(b), -.08+.38*math.sin(a)*math.cos(b), .56*math.sin(b), .05, .05, .045, s.r.choice(['#4aa88c', '#5cc0a0', '#3a8a78']), ROCHE)
if __name__ == '__main__':
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = '/tmp/aigle_rendus'; os.makedirs(C, exist_ok=True); compile_(); veut = sys.argv[1:]
    def fait(q):
        n, f, k = F[q]; ch = f'{C}/{q}'
        if (veut and q not in veut and '*' not in veut or not veut) and os.path.exists(ch + '.json'): return
        s = Sc(sum(map(ord, q))); f(s, k); im, om, a = s.rendu(n=n); im.save(ch + '.png'); om.save(ch + '_o.png'); json.dump([n, *a], open(ch + '.json', 'w'))
    with ThreadPoolExecutor(2) as x: list(x.map(fait, F))
    # atlas : ligne par ligne, du plus haut au plus bas
    L = []
    for q in F: im = Image.open(f'{C}/{q}.png'); L.append((q, im, Image.open(f'{C}/{q}_o.png'), json.load(open(f'{C}/{q}.json'))))
    L.sort(key=lambda t: -t[1].height); W = 2048; x = y = h = 0; pos = {}
    for q, im, om, j in L:
        if x + im.width > W: x = 0; y += h + 2; h = 0
        pos[q] = [x, y, im.width, im.height, j[1], j[2], j[0]]; x += im.width + 2; x += x % 2; h = max(h, im.height); h += h % 2
    H = y + h; A = Image.new('RGBA', (W, H)); O = Image.new('L', (W, H))
    for q, im, om, j in L: A.paste(im, pos[q][:2]); O.paste(om, pos[q][:2])
    O = O.resize((W//2, H//2), Image.BOX); o = Image.new('RGBA', O.size, (18, 14, 44, 0)); o.putalpha(O.point(lambda v: int(v*.62)))
    A.save(R + '/img/cite.webp', quality=88, method=6, alpha_quality=95); o.save(R + '/img/ombres.webp', quality=70, method=6, alpha_quality=70)
    json.dump(pos, open('/tmp/aigle_rendus/pos.json', 'w')); print(W, H, {f: os.path.getsize(R + '/img/' + f)//1024 for f in ('cite.webp', 'ombres.webp')})
