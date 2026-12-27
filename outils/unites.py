"""Habitants, soldats, monstres, navires : quatre directions, quatre pas. → img/gens.webp"""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from volumes import *
DIR = [(1, 0), (0, 1), (-1, 0), (0, -1)]       # bas droite, bas gauche, haut gauche, haut droite
class U(Sc):
    def __init__(s, d, e=1): super().__init__(7); s.d = DIR[d]; s.e = e
    def w(s, p): f, l, z = p; a, b = s.d; return ((f*a - l*b)*s.e, (f*b + l*a)*s.e, z*s.e)
    def c(s, a, b, r, c, m=UNI): s.caps(s.w(a), s.w(b), r*s.e, c, m)
    def b(s, p, r, c, m=UNI, lum=0): x = s.w(p); f, l, z = (q*s.e for q in r); a = abs(s.d[0]); s.boule(*x, f if a else l, l if a else f, z, c, m, lum)
    def k(s, p, h, r0, r1, c, m=UNI): s.cyl(*s.w(p), h*s.e, r0*s.e, r1*s.e, c, m)
P = '#b87e56'
def homme(s, t, tun, peau=P, chev='#3a2418', bras=True, long=False, h=0):
    q = math.sin(t*math.pi/2)*.07; z = abs(q)*-.12+h
    for i in (-1, 1): s.c((0, i*.03, .2+z), (i*q, i*.03, .03+max(0, -i*q)*.3+h), .021, peau); s.b((i*q+.012, i*.032, .02+h), (.032, .02, .016), '#6a4428')
    s.k((0, 0, (.06 if long else .14)+z), .3 if long else .22, .072 if long else .07, .05, tun); s.b((0, 0, .37+z), (.05, .066, .045), tun); s.k((0, 0, .235+z), .02, .066, .064, '#8a5a34')
    s.b((.004, 0, .475+z), (.04, .037, .047), peau); s.b((-.01, 0, .49+z), (.043, .043, .043), chev)
    if bras:
        for i in (-1, 1): s.c((0, i*.068, .38+z), (-i*q*.8, i*.085, .25+z), .018, peau)
    return z
def citoyen(s, t): homme(s, t, '#ece4d0')
def citoyenne(s, t): z = homme(s, t, '#4a82b0', '#c89068', '#5a3420', long=True); s.b((-.055, 0, .47+z), (.03, .03, .03), '#5a3420')
def ancien(s, t): z = homme(s, t, '#b0504a', chev='#d8d4cc', long=True); s.b((.03, 0, .445+z), (.022, .03, .035), '#d8d4cc')
def porteur(s, t): z = homme(s, t, '#c8a468', bras=False); [s.c((0, i*.068, .38+z), (.0, i*.07, .56+z), .018, P) for i in (-1, 1)]; s.b((0, 0, .62+z), (.09, .09, .1), '#b8623a'); s.k((0, 0, .7+z), .05, .04, .055, '#b8623a')
def pretre(s, t): z = homme(s, t, '#f4ecd8', chev='#e8b850', long=True); s.c((.06, .1, .05), (.06, .1, .62), .01, '#7a5638'); s.b((.06, .1, .64), (.028, .028, .028), '#e8b850')
def soldat(s, t, tun, metal='#d8a848', crin='#c8443a', boucl='#c8443a', embl='#f0d080', frappe=0):
    z = homme(s, t, tun, bras=False); s.k((0, 0, .23+z), .15, .066, .072, metal); s.b((0, 0, .485+z), (.052, .05, .062), metal)
    for i in range(6): a = i*.42-.6; s.b((-.055*math.sin(a+.7)+.0, 0, .55+z+.012*math.cos(a)), (.028, .012, .03), crin)
    s.b((.055, .062, .3+z), (.03, .1, .105), boucl); s.b((.082, .062, .3+z), (.012, .04, .042), embl)
    if frappe: s.c((0, -.07, .39+z), (.12, -.09, .42+z), .02, P); s.c((-.16, -.09, .44+z), (.52, -.09, .4+z), .009, '#6a4a30'); s.c((.5, -.09, .4+z), (.58, -.09, .395+z), .014, '#e8e0d0')
    else: s.c((0, -.07, .39+z), (.05, -.1, .33+z), .02, P); s.c((.05, -.105, .04+z), (.05, -.105, .76+z), .009, '#6a4a30'); s.k((.05, -.105, .75+z), .07, .018, .002, '#e8e0d0')
def hoplite(s, t): soldat(s, t, '#c8443a')
def ennemi(s, t): soldat(s, t, '#4a3a5a', '#8a8490', '#2a2030', '#5a3a72', '#c8b8d8')
def archer(s, t, frappe=0):
    z = homme(s, t, '#5a8a4a', bras=False); s.b((-.02, 0, .5+z), (.05, .05, .05), '#7a5638'); s.c((-.07, -.03, .22+z), (-.09, .05, .44+z), .026, '#8a5a34'); s.c((0, .07, .38+z), (.13, .07, .36+z), .018, P); s.c((0, -.07, .38+z), ((-.02 if frappe else .08), -.02, .36+z), .018, P)
    for i in range(6): a, b = -1.2+i*.4, -.8+i*.4; s.c((.1+.07*math.cos(a), .07, .36+z+.2*math.sin(a)), (.1+.07*math.cos(b), .07, .36+z+.2*math.sin(b)), .009, '#6a4428')
def pirate(s, t, frappe=0):
    z = homme(s, t, '#3a3a48', bras=False, chev='#a8383a'); s.k((0, 0, .235+z), .03, .068, .066, '#a8383a'); s.b((.032, 0, .45+z), (.02, .03, .03), '#2a1a14'); s.c((0, .07, .38+z), (.07, .09, .28+z), .018, P); s.b((.08, .09, .28+z), (.02, .065, .07), '#7a5638')
    if frappe: s.c((0, -.07, .39+z), (.1, -.09, .44+z), .02, P); s.c((.1, -.09, .44+z), (.28, -.09, .4+z), .014, '#d8dce0')
    else: s.c((0, -.07, .39+z), (.04, -.1, .28+z), .02, P); s.c((.04, -.1, .28+z), (.1, -.11, .48+z), .014, '#d8dce0')
def cheval(s, t, c='#8a5a38', cr='#2e1c14'):
    q = math.sin(t*math.pi/2)*.1
    for f, l, k in ((.17, .05, 1), (.17, -.05, -1), (-.17, .05, -1), (-.17, -.05, 1)): s.c((f, l, .28), (f+k*q*.5, l, .15), .028, c); s.c((f+k*q*.5, l, .15), (f+k*q, l, .02+max(0, k*q)*.4), .018, c)
    s.b((0, 0, .34), (.25, .085, .1), c); s.b((.16, 0, .36), (.11, .08, .1), c); s.b((-.17, 0, .36), (.1, .085, .1), c); s.c((.2, 0, .4), (.33, 0, .57), .05, c); s.c((.33, 0, .58), (.45, 0, .5), .034, c)
    for i in range(6): s.b((.17+i*.027, 0, .47+i*.034), (.03, .014, .035), cr)
    s.c((-.26, 0, .37), (-.34, 0, .16), .026, cr)
def cavalier(s, t, frappe=0):
    cheval(s, t); z = .24
    for i in (-1, 1): s.c((0, i*.05, .4), (.06, i*.1, .24), .024, P)
    s.k((0, 0, .4), .2, .06, .07, '#3c6a94'); s.b((0, 0, .6), (.05, .066, .04), '#3c6a94'); s.b((0, 0, .71), (.05, .05, .06), '#d8a848'); s.c((-.05, 0, .58), (-.16, 0, .4), .045, '#c8443a'); s.b((.0, 0, .775), (.05, .012, .025), '#e8e0d0')
    if frappe: s.c((0, -.07, .62), (.1, -.1, .6), .02, P); s.c((-.2, -.11, .66), (.55, -.11, .5), .01, '#6a4a30')
    else: s.c((0, -.07, .62), (.06, -.11, .54), .02, P); s.c((.02, -.115, .3), (.1, -.115, 1.0), .01, '#6a4a30')
    s.c((0, .07, .62), (.12, .03, .5), .018, P)
def minotaure(s, t, frappe=0):
    q = math.sin(t*math.pi/2)*.14; c = '#7a4a34'
    for i in (-1, 1): s.c((0, i*.1, .42), (i*q*.6+.05, i*.11, .24), .075, c, FEUILLE); s.c((i*q*.6+.05, i*.11, .24), (i*q, i*.11, .05), .045, '#4a2c20', FEUILLE); s.b((i*q+.03, i*.11, .035), (.06, .05, .035), '#241814')
    s.b((0, 0, .5), (.13, .16, .12), '#a8402e'); s.b((.0, 0, .68), (.15, .2, .17), '#a06a4a'); s.b((.02, 0, .82), (.14, .25, .12), '#a06a4a'); s.b((.1, 0, .98), (.11, .1, .1), c, FEUILLE); s.b((.21, 0, .94), (.08, .065, .06), '#4a2c20'); [s.b((.17, i*.055, 1.01), (.02, .018, .018), '#ff6a3c', PLAT, 1.1) for i in (-1, 1)]
    for i in (-1, 1): s.c((.08, i*.08, 1.05), (.1, i*.2, 1.08), .03, '#e8dcc0'); s.c((.1, i*.2, 1.08), (.14, i*.25, 1.2), .02, '#e8dcc0')
    s.c((0, .23, .84), (.1-q, .3, .6), .065, '#a06a4a'); s.c((.1-q, .3, .6), (.2-q, .27, .45), .05, '#a06a4a')
    if frappe: s.c((0, -.23, .84), (.05, -.3, 1.1), .065, '#a06a4a'); s.c((.05, -.3, 1.1), (.1, -.26, 1.3), .05, '#a06a4a'); s.c((-.15, -.26, 1.2), (.4, -.26, 1.4), .02, '#5a3a24'); s.b((.38, -.26, 1.4), (.05, .04, .2), '#b8bcc4')
    else: s.c((0, -.23, .84), (.08+q, -.32, .6), .065, '#a06a4a'); s.c((.08+q, -.32, .6), (.22, -.3, .55), .05, '#a06a4a'); s.c((.22, -.3, .2), (.22, -.3, 1.15), .02, '#5a3a24'); s.b((.22, -.3, 1.05), (.17, .03, .13), '#b8bcc4')
def cyclope(s, t, frappe=0):
    q = math.sin(t*math.pi/2)*.13; c = '#8a9a7a'
    for i in (-1, 1): s.c((0, i*.12, .4), (i*q, i*.13, .08), .085, c); s.b((i*q+.05, i*.13, .05), (.11, .07, .05), c)
    s.b((0, 0, .46), (.18, .2, .13), '#6a4a34', FEUILLE); s.b((.03, 0, .68), (.2, .23, .22), c); s.b((0, 0, .88), (.16, .27, .12), c); s.b((.03, 0, 1.08), (.13, .13, .15), c); s.b((.14, 0, 1.11), (.035, .06, .05), '#f8f0dc', PLAT); s.b((.172, 0, 1.11), (.012, .026, .03), '#c03028', PLAT); s.b((.13, 0, 1.0), (.04, .06, .02), '#3a2020')
    s.c((0, .25, .9), (.08-q, .34, .62), .07, c); s.c((.08-q, .34, .62), (.2-q, .3, .42), .06, c)
    if frappe: s.c((0, -.25, .9), (.05, -.32, 1.2), .07, c); s.c((.05, -.32, 1.2), (.1, -.3, 1.36), .055, c); s.c((.1, -.3, 1.36), (-.2, -.3, 1.6), .075, '#6a4428', BOIS)
    else: s.c((0, -.25, .9), (.08+q, -.35, .64), .07, c); s.c((.08+q, -.35, .64), (.22, -.33, .55), .055, c); s.c((.22, -.33, .5), (.4, -.36, .95), .07, '#6a4428', BOIS)
def hydre(s, t, frappe=0):
    c = '#3e7a6a'; s.b((-.1, 0, .2), (.34, .22, .2), c, FEUILLE); 
    for i in range(6): a = t*math.pi/2+i*.8; s.b((-.4-i*.09, math.sin(a)*.06, .12-i*.015), (.1, .1-.013*i, .09-.012*i), c, FEUILLE)
    for i in (-1, 1): s.c((.1, i*.2, .16), (.18+math.sin(t*math.pi/2)*i*.06, i*.27, .03), .06, c)
    for n, l in enumerate((-.3, -.15, 0, .15, .3)):
        w = math.sin(t*math.pi/2+n*1.3)*.05; h = .82-abs(l)*.6+w; f = .3-abs(l)*.3+(.16 if frappe and n % 2 == 0 else 0)
        s.c((.08, l*.4, .28), (.0, l*.8, .5), .065, c, FEUILLE); s.c((.0, l*.8, .5), (.08, l+w, h), .05, c, FEUILLE); s.c((.08, l+w, h), (f, l+w, h+.02), .055, '#52907c', FEUILLE); s.b((f-.05, l+w, h+.05), (.02, .05, .018), '#ffb03c', PLAT, 1.1); s.b((f+.03, l+w, h-.02), (.04, .03, .015), '#c03a3a')
def conv(s, P, pl, c, m=UNI):
    a, b = s.d; s.convexe([s.w(p) for p in P], [(f*a-l*b, f*b+l*a, z, d*s.e) for f, l, z, d in pl], c, m)
def coque(s, c, L, l, voile, v2, rames):
    def fuseau(L, l, z0, z1, c, m, ev=.5):
        pl = [(0, 0, 1, z1), (0, 0, -1, -z0)]
        for k in range(8):
            for i in (-1, 1): a = (k+.5)/8*math.pi; N = (math.cos(a)*l*1.0, i*math.sin(a)*L, -ev*l*L/.3*.35); d = math.hypot(N[0]*L, N[1]*l); pl.append((*N, d+N[2]*z1))
        conv(s, [(i*L*1.1, j*l*1.1, z) for i in (-1, 1) for j in (-1, 1) for z in (z0, z1)], pl, c, m)
    fuseau(L, l, 0, .24, c, BOIS); fuseau(L*1.01, l*1.05, .21, .26, '#d8b070', UNI, 0); fuseau(L*.86, l*.8, .22, .265, '#9a744c', BOIS, 0)
    for p, q, r in (((L*.9, 0, .16), (L*1.12, 0, .42), .05), ((L*1.12, 0, .42), (L*1.1, 0, .58), .035), ((-L*.9, 0, .16), (-L*1.12, 0, .48), .05), ((-L*1.12, 0, .48), (-L*.98, 0, .7), .032), ((-L*.98, 0, .7), (-L*.86, 0, .68), .025)): s.c(p, q, r, c)
    for i in (-1, 1): s.b((L*.88, i*l*.44, .17), (.06, .03, .045), '#f4ecd8', PLAT); s.b((L*.9, i*l*.5, .17), (.028, .02, .025), '#201820', PLAT)
    s.c((0, 0, .1), (0, 0, 1.4), .025, '#6a4a30'); s.c((0, -.5, 1.26), (0, .5, 1.26), .02, '#6a4a30')
    for i in range(6):
        z = .5+i*.125; f = .03+.13*math.sin((i+.5)/6*math.pi)
        for j in range(4): y = -.345+j*.23; conv(s, [(f-.02, y-.115, z), (f+.02, y+.115, z+.13), (f-.02, y+.115, z), (f+.02, y-.115, z+.13)], [(1, 0, 0, f+.02), (-1, 0, 0, .02-f), (0, 1, 0, y+.116), (0, -1, 0, .116-y), (0, 0, 1, z+.127), (0, 0, -1, -z)], voile if j % 2 else v2)
    if rames:
        for i in range(7): f = -L*.6+i*L*.2; [s.c((f, k*l*.8, .24), (f-.1, k*(l+.34), .0), .012, '#c8a878') for k in (-1, 1)]
    s.k((-L*.6, 0, .26), .15, .04, .05, '#4a7aa8'); s.b((-L*.6, 0, .46), (.035, .035, .04), P)
def marchand(s, t): coque(s, '#8a5a38', .72, .27, '#f0e6cc', '#e4d6b4', 0); [s.b((.2+i*.12, j*.08, .27), (.045, .045, .07), '#c06a3c') for i in range(3) for j in (-1, 1)]
def voilenoire(s, t): coque(s, '#3a2c28', .95, .24, '#2a2430', '#8a2c34', 1)
# nom: (fonction, échelle, pas, a une pose de frappe)
L = dict(citoyen=(citoyen, 1, 4, 0), citoyenne=(citoyenne, 1, 4, 0), ancien=(ancien, 1, 4, 0), porteur=(porteur, 1, 4, 0), pretre=(pretre, 1, 4, 0), hoplite=(hoplite, 1.05, 4, 1), archer=(archer, 1.05, 4, 1), cavalier=(cavalier, 1.02, 4, 1), ennemi=(ennemi, 1.05, 4, 1), pirate=(pirate, 1.05, 4, 1), minotaure=(minotaure, 1.25, 4, 1), cyclope=(cyclope, 1.45, 4, 1), hydre=(hydre, 1.6, 4, 1), marchand=(marchand, 1.35, 1, 0), voilenoire=(voilenoire, 1.45, 1, 0))
if __name__ == '__main__':
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); compile_(); J = [(n, d, i) for n in L for d in range(4) for i in range(L[n][2]+L[n][3])]
    def fait(j):
        n, d, i = j; f, e, k, fr = L[n]; s = U(d, e)
        if i >= k:
            if f is hoplite: soldat(s, 0, '#c8443a', frappe=1)
            elif f is ennemi: soldat(s, 0, '#4a3a5a', '#8a8490', '#2a2030', '#5a3a72', '#c8b8d8', 1)
            else: f(s, 0, 1)
        else: f(s, i if k > 1 else 0)
        im, om, a = s.rendu(marge=2); B = Image.new('RGBA', im.size, (18, 14, 44, 0)); B.putalpha(om.point(lambda v: int(v*.55))); B.alpha_composite(im); return j, B, a
    with ThreadPoolExecutor(2) as x: T = list(x.map(fait, J))
    W, x, y, y2, h, pos, C = 2048, 0, 0, 0, 0, {}, []
    for (n, d, i), im, a in sorted(T, key=lambda t: -t[1].height):
        bb = im.getbbox(); im = im.crop(bb); a = (a[0]-bb[0], a[1]-bb[1])
        if x+im.width > W: x = 0; y += h+2; h = 0
        C.append((im, x, y)); pos.setdefault(n, [[None]*(L[n][2]+L[n][3]) for _ in range(4)])[d][i] = [x, y, im.width, im.height, *a]; x += im.width+2; h = max(h, im.height)
    A = Image.new('RGBA', (W, y+h)); [A.paste(i, (x, y)) for i, x, y in C]; A.save(R+'/img/gens.webp', quality=90, method=6, alpha_quality=95); A.save('/tmp/gens.png')
    b = json.load(open('/tmp/aigle_rendus/pos.json')); open(R+'/js/atlas.js', 'w').write('/* Produit par outils/batiments.py puis outils/unites.py : ne pas modifier. */\nvar ATLAS = ' + json.dumps({'cite': b, 'gens': pos}, separators=(',', ':')) + ';\n'); print(A.size, os.path.getsize(R+'/img/gens.webp')//1024)
