"""Atelier de volumes : on décrit un bâtiment avec des boîtes, toits, colonnes ; trace.c le peint.
Repère : 1 = une case, x vers le bas à droite de l'écran, y vers le bas à gauche, z vers le haut."""
import math, os, subprocess, random
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); BIN = '/tmp/trace_aigle'
def compile_():
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(D + '/trace.c'): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-w', '-o', BIN, D + '/trace.c', '-lm'])
UNI, TUILE, PIERRE, BOIS, CHAMP, MARBRE, FEUILLE, PAILLE, ROCHE, DALLE, CREPI, TERRE, PLAT = range(13)
def lin(c):
    c = c.lstrip('#'); return [(int(c[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
S = 128 / math.sqrt(2)          # 128 pixels par case en largeur
class Sc:
    def __init__(s, graine=1): s.p = []; s.r = random.Random(graine); s.pts = []; s.o = (0, 0, 0); s.swap = False
    def _t(s, t, m, c, lum, corps, coins):
        s.p.append(f'{t} {m} ' + ' '.join(f'{x:.4f}' for x in lin(c)) + f' {lum} ' + corps); s.pts += coins
    def convexe(s, P, plans, c, m=UNI, lum=0):
        """P sommets, plans (nx,ny,nz,d)"""
        if s.swap: P = [(y, x, z) for x, y, z in P]; plans = [(b, a, e, d) for a, b, e, d in plans]
        P = [(x + s.o[0], y + s.o[1], z + s.o[2]) for x, y, z in P]; q = []
        for a, b, e, d in plans:
            n = math.sqrt(a*a + b*b + e*e); d = d + a*s.o[0] + b*s.o[1] + e*s.o[2]; q.append(f'{a/n:.6f} {b/n:.6f} {e/n:.6f} {d/n:.6f}')
        g = [sum(p[i] for p in P) / len(P) for i in range(3)]; R = max(math.dist(g, p) for p in P) + .001
        s._t(0, m, c, lum, f'{g[0]:.5f} {g[1]:.5f} {g[2]:.5f} {R:.5f} {len(q)} ' + ' '.join(q), P)
    def boite(s, x, y, z, w, d, h, c, m=UNI, a=0, lum=0):
        """x, y centre ; z base ; w selon x, d selon y ; a angle en degrés"""
        k, q = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(x + i*w/2*k - j*d/2*q, y + i*w/2*q + j*d/2*k, z + l*h) for i in (-1, 1) for j in (-1, 1) for l in (0, 1)]
        u = x*k + y*q; t = -x*q + y*k
        s.convexe(P, [(k, q, 0, u + w/2), (-k, -q, 0, -u + w/2), (-q, k, 0, t + d/2), (q, -k, 0, -t + d/2), (0, 0, 1, z + h), (0, 0, -1, -z)], c, m, lum)
    def toit(s, x, y, z, w, d, h, c, axe='x', m=TUILE, ep=.045):
        """toit à deux pans ; faîte selon l'axe ; ep épaisseur"""
        L, l = (w/2, d/2) if axe == 'x' else (d/2, w/2)
        def p(a, b, e): return (x + a, y + b, z + e) if axe == 'x' else (x + b, y + a, z + e)
        def pl(a, b, e, dd): return (a, b, e, dd + a*x + b*y + e*z) if axe == 'x' else (b, a, e, dd + b*x + a*y + e*z)
        P = [p(i*L, j*l, 0) for i in (-1, 1) for j in (-1, 1)] + [p(i*L, 0, h + ep) for i in (-1, 1)] + [p(i*L, j*l, ep) for i in (-1, 1) for j in (-1, 1)]
        s.convexe(P, [pl(1, 0, 0, L), pl(-1, 0, 0, L), pl(0, h, l, (h + ep)*l), pl(0, -h, l, (h + ep)*l), pl(0, 1, 0, l), pl(0, -1, 0, l), pl(0, 0, -1, 0)], c, m)
    def fronton(s, x, y, z, w, d, h, c, axe='x', m=MARBRE):
        s.toit(x, y, z, w, d, h, c, axe, m, ep=0)
    def croupe(s, x, y, z, w, d, h, c, m=TUILE, f=0.0):
        """toit à quatre pans"""
        a, b = w/2, d/2; k = min(a, b)*(1-f)
        P = [(x+i*a, y+j*b, z) for i in (-1, 1) for j in (-1, 1)] + [(x+i*(a-k), y+j*(b-k), z+h) for i in (-1, 1) for j in (-1, 1)]
        s.convexe(P, [(h, 0, k, h*(x+a)+k*z), (-h, 0, k, h*(a-x)+k*z), (0, h, k, h*(y+b)+k*z), (0, -h, k, h*(b-y)+k*z), (0, 0, 1, z+h), (0, 0, -1, -z)], c, m)
    def pente(s, x, y, z, w, d, h0, h1, c, sens='+x', m=TUILE):
        """toit à une pente : h0 côté bas, h1 côté haut ; sens = où il descend"""
        a, b = w/2, d/2; e = .05; X = sens[1] == 'x'; g = 1 if sens[0] == '+' else -1; l = a if X else b; H = h1-h0
        zz = lambda i, j: z + h0 + H*(1-(i if X else j)*g)/2
        P = [(x+i*a, y+j*b, zz(i, j)-t*e) for i in (-1, 1) for j in (-1, 1) for t in (0, 1)]; n = (g*H/(2*l), 0, 1) if X else (0, g*H/(2*l), 1); dd = z+h0+H/2 + n[0]*x + n[1]*y
        s.convexe(P, [(*n, dd), (-n[0], -n[1], -1, -dd+e), (1, 0, 0, x+a), (-1, 0, 0, a-x), (0, 1, 0, y+b), (0, -1, 0, b-y)], c, m)
    def boule(s, x, y, z, rx, ry, rz, c, m=UNI, lum=0):
        if s.swap: x, y, rx, ry = y, x, ry, rx
        x += s.o[0]; y += s.o[1]; z += s.o[2]; s._t(1, m, c, lum, f'{x:.5f} {y:.5f} {z:.5f} {rx:.5f} {ry:.5f} {rz:.5f}', [(x+i*rx, y+j*ry, z+k*rz) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    def cyl(s, x, y, z, h, r0, r1, c, m=UNI, lum=0):
        if s.swap: x, y = y, x
        x += s.o[0]; y += s.o[1]; z += s.o[2]; r = max(r0, r1); s._t(2, m, c, lum, f'{x:.5f} {y:.5f} {z:.5f} {z+h:.5f} {r0:.5f} {r1:.5f}', [(x+i*r, y+j*r, z+k*h) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)])
    def caps(s, a, b, r, c, m=UNI):
        if s.swap: a = (a[1], a[0], a[2]); b = (b[1], b[0], b[2])
        a = [a[i]+s.o[i] for i in range(3)]; b = [b[i]+s.o[i] for i in range(3)]; s._t(3, m, c, 0, ' '.join(f'{q:.5f}' for q in (*a, *b, r)), [tuple(p[i]+k*r for i in range(3)) for p in (a, b) for k in (-1, 1)])
    # --- pièces toutes faites
    def colonne(s, x, y, z, h, r, c='#efe6d2', cap='#efe6d2'):
        s.boite(x, y, z, r*2.7, r*2.7, h*.05, cap, MARBRE); s.cyl(x, y, z+h*.05, h*.86, r, r*.82, c, MARBRE); s.cyl(x, y, z+h*.89, h*.05, r*.85, r*1.3, cap, MARBRE); s.boite(x, y, z+h*.94, r*2.9, r*2.9, h*.06, cap, MARBRE)
    def porte(s, x, y, z, face, w=.16, h=.3, c='#4a2c1c', cadre='#e6d8b8'):
        """face : '+x' ou '+y', posée sur le mur"""
        if face == '+x': s.boite(x, y, z, .03, w+.06, h+.04, cadre); s.boite(x+.012, y, z, .03, w, h, c, BOIS)
        else: s.boite(x, y, z, w+.06, .03, h+.04, cadre); s.boite(x, y+.012, z, w, .03, h, c, BOIS)
    def fen(s, x, y, z, face, w=.09, h=.11, c='#2a2228'):
        if face == '+x': s.boite(x, y, z, .02, w, h, c, PLAT)
        else: s.boite(x, y, z, w, .02, h, c, PLAT)
    def jarre(s, x, y, z=0, e=1, c='#b8623a'):
        s.boule(x, y, z+.075*e, .048*e, .048*e, .075*e, c); s.cyl(x, y, z+.13*e, .05*e, .02*e, .03*e, c)
    def arbre(s, x, y, z=0, h=.5, r=.24, c='#5c7434', tr='#5a4230', n=46, plat=1.):
        s.caps((x, y, z), (x+s.r.uniform(-.04, .04), y+s.r.uniform(-.04, .04), z+h), r*.16, tr, BOIS)
        for _ in range(n):
            a, b = s.r.uniform(0, 6.283), s.r.uniform(-1, 1); k = s.r.random()**.45*r; q = math.sqrt(1-b*b); e = r*s.r.uniform(.24, .42)
            s.boule(x+k*q*math.cos(a), y+k*q*math.sin(a), z+h+b*k*plat, e, e, e*.85, c, FEUILLE)
    def cypres(s, x, y, z=0, h=1., r=.13, c='#3c5836'):
        s.cyl(x, y, z, .14, .03, .03, '#4a3828', BOIS)
        for i in range(90):
            t = s.r.random()**1.2; a = s.r.uniform(0, 6.283); R = r*(max(.05, 1-abs(t-.3)/.72)**.8)*.7; e = r*.42*(1-t*.55); s.boule(x+R*math.cos(a), y+R*math.sin(a), z+.12+t*(h-.16), e, e, e*1.5, c, FEUILLE)
    def buisson(s, x, y, z=0, r=.12, c='#6a7a3a', n=9):
        for _ in range(n): a = s.r.uniform(0, 6.283); k = s.r.random()*r*.7; e = r*s.r.uniform(.35, .6); s.boule(x+k*math.cos(a), y+k*math.sin(a), z+e*.6+s.r.random()*r*.4, e, e, e*.9, c, FEUILLE)
    def statue(s, x, y, z, h, c='#f0e8d6', m=MARBRE, bras=True):
        q = h
        s.boite(x, y, z, q*.42, q*.42, q*.2, '#cfc2a6', MARBRE); z += q*.2; s.cyl(x, y, z, q*.42, q*.13, q*.1, c, m); s.boule(x, y, z+q*.5, q*.12, q*.12, q*.16, c, m); s.boule(x, y, z+q*.73, q*.07, q*.07, q*.085, c, m)
        if bras: s.caps((x, y+q*.1, z+q*.58), (x+q*.04, y+q*.24, z+q*.8), q*.035, c, m); s.caps((x, y-q*.1, z+q*.58), (x+q*.06, y-q*.18, z+q*.36), q*.035, c, m)
    def rendu(s, marge=4, n=None):
        """renvoie image, ombre, ancre (pixel du centre au sol)"""
        compile_(); q = math.sqrt(.5); X = [(x-y)*q*S for x, y, z in s.pts]; Y = [(-(x+y)*q*.5 + z*.8660254)*S for x, y, z in s.pts]
        X += [(x-y)*q*S for x, y in s.sol(n)] if n else []; Y += [-(x+y)*q*.5*S for x, y in s.sol(n)] if n else []
        zm = max(p[2] for p in s.pts); g, d, h, b = -min(X)+marge, max(X)+marge+zm*60, max(Y)+marge+zm*14, -min(Y)+marge
        g, d, h, b = (2*math.ceil(v/2) for v in (g, d, h, b)); W, H = g+d, h+b
        r = subprocess.run([BIN], input=(f'{W} {H} {S} {g} {h} {len(s.p)}\n' + '\n'.join(s.p)).encode(), capture_output=True); assert r.returncode == 0 and len(r.stdout) == W*H*5, (r.returncode, len(r.stdout), W, H)
        a = np.frombuffer(r.stdout, np.uint8); im = Image.fromarray(a[:W*H*4].reshape(H, W, 4), 'RGBA'); om = Image.fromarray(a[W*H*4:].reshape(H, W), 'L'); return im, om, (g, h)
    @staticmethod
    def sol(n): return [(i*n/2, j*n/2) for i in (-1, 1) for j in (-1, 1)]
