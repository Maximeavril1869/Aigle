/* Aigle : règles pures de la cité (aucun affichage). Un pas = 1/10 s ; un mois = 80 pas. */
var Regles = (function () {
  'use strict';
  const N = 48, MOIS = 80, NN = N * N;
  const MOISN = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  const HERBE = 0, FERTILE = 1, FORET = 2, ROCHE = 3, EAU = 4, CUIVRE = 5;
  const AGES = ['Âge des hameaux', 'Âge archaïque', 'Âge classique', 'Âge d’or'];
  /* biens : nom, prix */
  const BIENS = { vivres: ['Vivres', 3], bois: ['Bois', 5], olives: ['Olives', 4], huile: ['Huile', 11], laine: ['Laine', 5], etoffe: ['Étoffe', 14], marbre: ['Marbre', 13], cuivre: ['Cuivre', 7], bronze: ['Bronze', 19] };
  /* bâtiments : n nom, t taille, c prix, o ouvriers, a âge, g groupe, e entretien, p portée du service, fait [bien, lot, par mois], prend bien, d description */
  const B = {
    foyer: { n: 'Nid de l’aigle', t: 3, c: 0, o: 0, a: 9, g: '', e: 0, d: 'L’aigle de Zeus s’est posé ici. Garde un peu de tout.' },
    route: { n: 'Route', t: 1, c: 2, o: 0, a: 0, g: 'cite', e: 0, trace: 1, d: 'Tout passe par elle : ouvriers, porteurs, services.' },
    maison: { n: 'Maison', t: 2, c: 20, o: 0, a: 0, g: 'cite', e: 0, multi: 1, d: 'Contre une route. Elle s’embellit toute seule quand ses habitants sont servis.' },
    fontaine: { n: 'Fontaine', t: 1, c: 40, o: 2, a: 0, g: 'cite', e: .5, p: 13, d: 'Eau pour les maisons, en suivant les routes.' },
    agora: { n: 'Agora', t: 3, c: 90, o: 6, a: 0, g: 'cite', e: 1, p: 16, d: 'Distribue vivres, huile et étoffe aux maisons.' },
    veille: { n: 'Tour de guet', t: 1, c: 45, o: 3, a: 0, g: 'cite', e: .8, p: 18, d: 'Ses guetteurs éteignent les feux avant qu’ils prennent.' },
    medecin: { n: 'Maison d’Asclépios', t: 2, c: 150, o: 6, a: 1, g: 'cite', e: 2, p: 18, d: 'Soigne le quartier et arrête les épidémies.' },
    jardin: { n: 'Jardin', t: 1, c: 12, o: 0, a: 0, g: 'cite', e: .1, beau: 2, multi: 1, d: 'Embellit les maisons à trois cases autour.' },
    statue: { n: 'Statue', t: 1, c: 45, o: 0, a: 1, g: 'cite', e: .2, beau: 5, d: 'Embellit nettement les maisons voisines.' },
    ferme: { n: 'Champ de blé', t: 3, c: 60, o: 10, a: 0, g: 'terre', e: .5, fait: ['vivres', 8, 16], sol: 1, d: 'Sur terre fertile (vert sombre).' },
    pecherie: { n: 'Pêcherie', t: 2, c: 60, o: 6, a: 0, g: 'terre', e: .5, fait: ['vivres', 5, 10], cote: 1, d: 'Au bord de l’eau.' },
    bucheron: { n: 'Bûcherons', t: 2, c: 50, o: 6, a: 0, g: 'terre', e: .5, fait: ['bois', 3, 6], pres: FORET, d: 'Près d’une forêt.' },
    oliveraie: { n: 'Oliveraie', t: 3, c: 80, o: 8, a: 1, g: 'terre', e: .5, fait: ['olives', 4, 7], sol: 1, d: 'Sur terre fertile. Les olives vont au pressoir.' },
    bergerie: { n: 'Bergerie', t: 3, c: 80, o: 7, a: 1, g: 'terre', e: .5, fait: ['laine', 3, 6], d: 'La laine va chez le tisserand.' },
    carriere: { n: 'Carrière de marbre', t: 2, c: 120, o: 10, a: 1, g: 'terre', e: 1, fait: ['marbre', 2, 4], pres: ROCHE, d: 'Contre la roche.' },
    mine: { n: 'Mine de cuivre', t: 2, c: 130, o: 10, a: 1, g: 'terre', e: 1, fait: ['cuivre', 2, 4], pres: CUIVRE, d: 'Contre un filon vert.' },
    grenier: { n: 'Grenier', t: 3, c: 100, o: 4, a: 0, g: 'metier', e: 1, cap: ['vivres', 260], d: 'Garde 260 vivres.' },
    entrepot: { n: 'Entrepôt', t: 3, c: 90, o: 4, a: 0, g: 'metier', e: 1, cap: ['*', 80], d: 'Garde 80 de chaque marchandise.' },
    pressoir: { n: 'Pressoir', t: 2, c: 110, o: 6, a: 1, g: 'metier', e: 1, prend: 'olives', fait: ['huile', 4, 7], d: 'Olives en huile.' },
    tisserand: { n: 'Tisserand', t: 2, c: 120, o: 6, a: 1, g: 'metier', e: 1, prend: 'laine', fait: ['etoffe', 3, 6], d: 'Laine en étoffe.' },
    bronzier: { n: 'Bronzier', t: 2, c: 150, o: 7, a: 1, g: 'metier', e: 1.5, prend: 'cuivre', fait: ['bronze', 2, 4], d: 'Cuivre en bronze, pour les armes.' },
    port: { n: 'Port', t: 3, c: 200, o: 8, a: 1, g: 'metier', e: 2, cote: 1, d: 'Ouvre le commerce avec les autres cités.' },
    autel: { n: 'Autel de Zeus', t: 2, c: 70, o: 2, a: 0, g: 'dieux', e: .5, p: 16, dieu: 'zeus', d: 'Fait monter la fumée jusqu’à Zeus.' },
    theatre: { n: 'Théâtre', t: 3, c: 320, o: 8, a: 2, g: 'dieux', e: 4, p: 20, d: 'Culture. Demandé par les belles demeures.' },
    gymnase: { n: 'Gymnase', t: 3, c: 420, o: 8, a: 3, g: 'dieux', e: 5, p: 20, d: 'Culture, et des athlètes pour les Jeux.' },
    caserne: { n: 'Caserne', t: 3, c: 220, o: 6, a: 1, g: 'guerre', e: 2, d: 'Forme et loge deux troupes.' },
    mur: { n: 'Rempart', t: 1, c: 9, o: 0, a: 1, g: 'guerre', e: .05, trace: 1, d: 'Arrête l’ennemi. Posé sur une route, il devient une porte.' },
    tour: { n: 'Tour de défense', t: 1, c: 110, o: 2, a: 1, g: 'guerre', e: 1, d: 'Tire sur l’ennemi à six cases.' },
    w_temple: { n: 'Grand Temple', t: 4, c: 600, o: 20, a: 2, g: 'merveille', e: 0, w: { marbre: 160, bois: 60 }, d: 'Achevé : tous les dieux sont mieux disposés.' },
    w_phare: { n: 'Phare', t: 4, c: 600, o: 20, a: 3, g: 'merveille', e: 0, w: { marbre: 180, bois: 80 }, d: 'Achevé : les navires chargent moitié plus.' },
    w_colosse: { n: 'Colosse', t: 4, c: 700, o: 20, a: 3, g: 'merveille', e: 0, w: { marbre: 80, bronze: 120 }, d: 'Achevé : l’ennemi arrive un quart moins nombreux.' },
    w_biblio: { n: 'Bibliothèque', t: 4, c: 700, o: 20, a: 3, g: 'merveille', e: 0, w: { marbre: 150, bois: 60, etoffe: 60 }, d: 'Achevée : une quatrième carte à chaque augure.' }
  };
  /* dieux : nom, temple, présent permanent, miracle, colère */
  const DIEUX = {
    zeus: { n: 'Zeus', bien: 'Protège la cité tant que son autel fume.', mir: 'Foudre', mird: 'Frappe la troupe ennemie la plus forte.', col: 'La foudre met le feu.' },
    demeter: { n: 'Déméter', a: 1, bien: 'Champs, oliveraies et bergeries : +30 %.', mir: 'Moisson', mird: 'Remplit greniers et réserves de vivres.', col: 'Les récoltes pourrissent.' },
    poseidon: { n: 'Poséidon', a: 1, bien: 'Pêche +40 %, navires +30 %.', mir: 'Raz-de-marée', mird: 'Noie tous les ennemis venus de la mer et ceux près des côtes.', col: 'La tempête ferme le port et la pêche.' },
    athena: { n: 'Athéna', a: 2, bien: 'Ateliers +25 %, tours deux fois plus fortes.', mir: 'Égide', mird: 'Troupes et bâtiments intouchables pendant deux mois.', col: 'Les ateliers s’arrêtent.' },
    ares: { n: 'Arès', a: 2, bien: 'Troupes : attaque +35 %, formation deux fois plus rapide.', mir: 'Fureur', mird: 'Chaque troupe ennemie perd la moitié de ses hommes.', col: 'Une troupe se débande.' },
    apollon: { n: 'Apollon', a: 3, bien: 'Médecins et théâtres portent deux fois plus loin.', mir: 'Lumière', mird: 'Éteint les feux, chasse la peste, réjouit la cité.', col: 'Une épidémie se déclare.' },
    dionysos: { n: 'Dionysos', a: 3, bien: 'Impôts +20 %, humeur +8.', mir: 'Grande fête', mird: 'Trois mois de liesse, des étrangers viennent s’installer.', col: 'L’ivresse vide les ateliers.' }
  };
  for (const k in DIEUX) if (k !== 'zeus') B['t_' + k] = { n: 'Temple de ' + DIEUX[k].n, t: 3, c: 240, o: 6, a: DIEUX[k].a, g: 'dieux', e: 3, p: 20, dieu: k, d: DIEUX[k].bien };
  B.t_demeter.n = 'Temple de Déméter'; B.t_athena.n = 'Temple d’Athéna'; B.t_ares.n = 'Temple d’Arès'; B.t_apollon.n = 'Temple d’Apollon';
  const CHOIXDIEUX = { 1: ['demeter', 'poseidon'], 2: ['athena', 'ares'], 3: ['apollon', 'dionysos'] };
  const NIV = ['Terrain', 'Cabane', 'Maison de terre', 'Maison', 'Maison à cour', 'Demeure', 'Palais'], CAP = [4, 10, 18, 28, 40, 54, 70], IMP = [0, .11, .15, .2, .26, .33, .42];
  const TR = { hoplite: { n: 'Hoplites', s: 9, pv: 12, at: 3, r: 1.3, v: .075, a: 1, dr: 100, bien: ['bronze', 8] }, archer: { n: 'Archers', s: 9, pv: 7, at: 2.1, r: 5.2, v: .085, a: 1, dr: 60, bien: ['bois', 8] }, cavalier: { n: 'Cavaliers', s: 6, pv: 17, at: 4.6, r: 1.4, v: .15, a: 2, dr: 170, bien: ['bronze', 8] },
    pirate: { n: 'Pirates', s: 9, pv: 7, at: 2, r: 1.2, v: .075 }, ennemi: { n: 'Hoplites ennemis', s: 9, pv: 10, at: 2.6, r: 1.3, v: .065 }, minotaure: { n: 'Minotaure', s: 1, pv: 190, at: 17, r: 1.4, v: .07, b: 1 }, cyclope: { n: 'Cyclope', s: 1, pv: 300, at: 21, r: 1.5, v: .05, b: 1 }, hydre: { n: 'Hydre', s: 1, pv: 420, at: 24, r: 1.7, v: .045, b: 1 } };
  const DIF = [{ n: 'Paisible', dr: 1800, r: .6, d: .8 }, { n: 'Juste', dr: 1400, r: 1, d: 1 }, { n: 'Rude', dr: 1100, r: 1.4, d: 1.25 }];

  let E = null, T = null, occ = null, cov = null, deg = null, sale = true, dernier = null;
  const ix = (x, y) => y * N + x, dans = (x, y) => x >= 0 && y >= 0 && x < N && y < N;
  function suite(s) { s.g = (s.g + 0x6d2b79f5) | 0; let t = Math.imul(s.g ^ (s.g >>> 15), 1 | s.g); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  const al = () => suite(E), des = (a, b) => a + Math.floor(al() * (b - a + 1)), un = (l) => l[Math.floor(al() * l.length)];

  /* ---------- carte ---------- */
  function carte(graine, type) {
    for (let essai = 0; essai < 80; essai++) {
      const s = { g: (graine * 7919 + essai * 104729) | 0 }, al = () => suite(s), P = []; for (let i = 0; i < 5; i++) P.push(Array.from({ length: 81 }, al));
      const br = (k, x, y) => { let v = 0, a = 1, q = 0; for (let o = 0, f = 6 / N; o < 3; o++, f *= 2, a /= 2) { const X = x * f, Y = y * f, i = Math.floor(X), j = Math.floor(Y), u = X - i, w = Y - j, h = (a, b) => P[k][((a + o * 3) % 9) * 9 + ((b + o * 5) % 9)], U = u * u * (3 - 2 * u), W = w * w * (3 - 2 * w); v += a * ((h(i, j) * (1 - U) + h(i + 1, j) * U) * (1 - W) + (h(i, j + 1) * (1 - U) + h(i + 1, j + 1) * U) * W); q += a; } return v / q; };
      const t = new Uint8Array(NN), a0 = al() * 6.283, c = N / 2 - .5;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const u = (x - c) / c, w = (y - c) / c, d = Math.hypot(u, w); let mer;
        if (type === 'ile') mer = d + (br(0, x, y) - .5) * .9 - .92; else if (type === 'golfe') mer = (u * Math.cos(a0) + w * Math.sin(a0)) * .9 - Math.abs(-u * Math.sin(a0) + w * Math.cos(a0)) * .75 + (br(0, x, y) - .5) * .8 - .28; else mer = u * Math.cos(a0) + w * Math.sin(a0) + (br(0, x, y) - .5) * .9 - .66;
        const r = br(1, x, y), f = br(2, x, y), g = br(3, x, y); t[ix(x, y)] = mer > 0 ? EAU : r > .665 && d > .22 ? ROCHE : f > .605 ? FERTILE : g > .585 && d > .16 ? FORET : HERBE;
      }
      for (let k = 0; k < 2; k++) { const o = t.slice(); for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) { const i = ix(x, y); let e = 0; for (const d of [1, -1, N, -N]) if (o[i + d] === EAU) e++; if (o[i] === EAU && e < 2) t[i] = HERBE; if (o[i] !== EAU && e > 2) t[i] = EAU; } }
      /* point de départ : terrain libre, sols et forêt à portée */
      let best = null, bs = -1; const cpt = (x, y, R) => { const n = [0, 0, 0, 0, 0, 0]; for (let j = y - R; j <= y + R; j++) for (let i = x - R; i <= x + R; i++) if (dans(i, j)) n[t[ix(i, j)]]++; return n; };
      for (let y = 10; y < N - 10; y += 1) for (let x = 10; x < N - 10; x += 1) { const p = cpt(x, y, 4); if (p[3] + p[4] || p[0] < 40) continue; const g = cpt(x, y, 11); const n = Math.min(110, g[1]) + Math.min(60, g[2]) + Math.min(24, g[3]) * 2 + Math.min(20, g[4]) * 2 - Math.max(0, g[4] - 130) - Math.hypot(x - c, y - c); if (n > bs) { bs = n; best = [x, y]; } }
      if (!best) continue; const [X, Y] = best, g = cpt(X, Y, 12); if (g[1] < 55 || g[2] < 24 || g[3] < 9 || g[4] < 14) continue;
      for (let y = Y - 2; y <= Y + 2; y++) for (let x = X - 2; x <= X + 2; x++) if (t[ix(x, y)] !== HERBE) t[ix(x, y)] = HERBE;
      /* terre d'un seul tenant depuis le départ */
      const vu = new Uint8Array(NN), F = [ix(X, Y)]; vu[F[0]] = 1; while (F.length) { const i = F.pop(), x = i % N, y = i / N | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (dans(x + a, y + b)) { const k = ix(x + a, y + b); if (!vu[k] && t[k] !== EAU && t[k] !== ROCHE) { vu[k] = 1; F.push(k); } } }
      /* filons de cuivre : roches accessibles */
      const R = []; for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) if (t[ix(x, y)] === ROCHE && [1, -1, N, -N].some((d) => vu[ix(x, y) + d])) R.push([Math.hypot(x - X, y - Y), ix(x, y)]); R.sort((a, b) => a[0] - b[0]); if (R.length < 12) continue;
      const cu = R[Math.min(R.length - 1, 7 + Math.floor(al() * 6))][1]; let n = 0; for (const [, i] of R) if (Math.hypot(i % N - cu % N, (i / N | 0) - (cu / N | 0)) < 2.6 && n < 6) { t[i] = CUIVRE; n++; } if (n < 2) continue;
      let ac = 0; for (let i = 0; i < NN; i++) if (vu[i]) ac++; if (ac < 700) continue; return { t, x: X - 1, y: Y - 1 };
    } return carte(graine + 1, type === 'golfe' ? 'cote' : type);
  }

  /* ---------- partie ---------- */
  const VILLES = ['Corinthe', 'Sparte', 'Argos', 'Thèbes', 'Éphèse', 'Milet', 'Rhodes', 'Mégare', 'Syracuse', 'Samos', 'Naxos', 'Delphes'];
  function neuve(o) {
    const D = DIF[o.dif == null ? 1 : o.dif], c = carte(o.graine, o.type || 'cote');
    E = { v: 1, id: o.id || 'x', nom: o.nom || 'Aétopolis', graine: o.graine, type: o.type || 'cote', dif: o.dif == null ? 1 : o.dif, mission: o.mission || '', g: (o.graine * 31 + 17) | 0, t: 0, m: 0, dr: o.dr || D.dr, st: { vivres: 80, bois: 20, olives: 0, huile: 0, laine: 0, etoffe: 0, marbre: 0, cuivre: 0, bronze: 0 }, b: [], nb: 1, r: [], coupe: [], ch: [], age: 0, ageMax: o.ageMax == null ? 3 : o.ageMax, dieux: { zeus: { f: 50, cd: 0 } }, gr: [], ng: 1, hum: 60, taxe: 2, com: {}, v5: [], aug: {}, gloire: 0, jn: [], cr: {}, file: [], px: { raid: 30, aug: 36, ev: 8, jeux: 48, monstre: 40 }, pop: 0, cpt: { raids: 0, monstres: 0, vente: 0, batis: 0, perdus: 0, jeux: 0, feux: 0 }, bil: {}, fetecd: 0, liesse: 0, dette: 0, fini: 0, son: o.son == null ? 1 : o.son };
    const n = VILLES.slice(); for (let i = 0; i < 5; i++) { const v = n.splice(Math.floor(al() * n.length), 1)[0], g = Object.keys(BIENS).filter((k) => k !== 'olives'); const tire = (k) => { const r = []; while (r.length < k) r.push(g.splice(Math.floor(al() * g.length), 1)[0]); return r; }; E.v5.push({ n: v, rel: des(40, 60), f: 24 + i * 16 + des(0, 8), vend: tire(2), achete: tire(3), route: 0, soumis: 0 }); }
    for (const k in BIENS) E.com[k] = [0, 40];
    T = c.t; prepare(); pose('foyer', c.x, c.y, 1); for (let i = -1; i < 4; i++) for (const [x, y] of [[c.x + i, c.y - 1], [c.x + i, c.y + 3], [c.x - 1, c.y + i], [c.x + 3, c.y + i]]) if (libre(x, y)) route(x, y, 1); dernier = null; services(); return E;
  }
  function prepare() { occ = new Int32Array(NN); deg = new Uint8Array(NN); for (const i of E.r) deg[i] = 1; for (const b of E.b) marque(b, b.i); for (const i of E.coupe) if (T[i] === FORET) T[i] = HERBE; sale = true; }
  function charge(o) { E = o; T = carte(E.graine, E.type).t; prepare(); dernier = null; services(); return E; }
  function sauve() { return JSON.stringify(E, (k, v) => typeof v === 'number' && !Number.isInteger(v) ? Math.round(v * 1000) / 1000 : v); }
  function marque(b, v) { const t = B[b.k].t; for (let y = b.y; y < b.y + t; y++) for (let x = b.x; x < b.x + t; x++) occ[ix(x, y)] = v; }
  const parId = (i) => E.b.find((b) => b.i === i), en = (x, y) => dans(x, y) && occ[ix(x, y)] ? parId(occ[ix(x, y)]) : null;
  const libre = (x, y) => dans(x, y) && !occ[ix(x, y)] && T[ix(x, y)] !== EAU && T[ix(x, y)] !== ROCHE && T[ix(x, y)] !== CUIVRE;
  function dit(t, g, x, y) { E.jn.push({ t, g: g || 0, m: E.m, x, y, n: (E.jn.length ? E.jn[E.jn.length - 1].n : 0) + 1 }); if (E.jn.length > 40) E.jn.shift(); }
  const aug = (k) => E.aug[k] || 0, faveur = (k) => E.dieux[k] ? E.dieux[k].f : 0, aDieu = (k) => !!E.dieux[k] && E.dieux[k].f >= 30, acheve = (k) => E.b.some((b) => b.k === k && b.av >= 100);

  /* ---------- construire ---------- */
  function autour(x, y, t) { const L = []; for (let i = 0; i < t; i++) L.push([x + i, y - 1], [x + i, y + t], [x - 1, y + i], [x + t, y + i]); return L.filter(([a, b]) => dans(a, b)); }
  function prix(k, x, y) { let c = B[k].c; if (k === 'mur' && aug('murs')) c = Math.ceil(c / 2); if (B[k].g === 'dieux' && aug('piete')) c = Math.round(c * .75); if (x != null) { const t = B[k].t; for (let j = y; j < y + t; j++) for (let i = x; i < x + t; i++) if (dans(i, j) && T[ix(i, j)] === FORET) c += 2; } return c; }
  function ouvert(k) { const q = B[k]; if (q.a > E.age) return AGES[q.a] || 'plus tard'; if (q.dieu && !E.dieux[q.dieu]) return 'autre dieu choisi'; return ''; }
  function peut(k, x, y) {
    const q = B[k], t = q.t; if (ouvert(k)) return ouvert(k);
    if (q.g === 'merveille' && E.b.some((b) => b.k === k)) return 'Déjà bâtie';
    for (let j = y; j < y + t; j++) for (let i = x; i < x + t; i++) { if (!dans(i, j)) return 'Hors de la carte'; const c = ix(i, j); if (occ[c]) return 'Place occupée'; if (T[c] === EAU) return 'Dans l’eau'; if (T[c] === ROCHE || T[c] === CUIVRE) return 'Sur la roche'; if (deg[c] && k !== 'mur' && k !== 'route') return 'Sur une route'; if (deg[c] && k === 'route') return 'Déjà une route'; }
    if (q.sol && fertile(x, y) < 5) return 'Terre trop pauvre'; if (q.cote && autour(x, y, t).filter(([a, b]) => T[ix(a, b)] === EAU).length < 2) return 'Pas au bord de l’eau';
    if (q.pres) { let n = 0; const R = q.pres === FORET ? 3 : 1; for (let j = y - R; j < y + t + R; j++) for (let i = x - R; i < x + t + R; i++) if (dans(i, j) && T[ix(i, j)] === q.pres) n++; if (n < (q.pres === FORET ? 4 : 1)) return q.pres === FORET ? 'Trop loin de la forêt' : q.pres === ROCHE ? 'Pas contre la roche' : 'Pas contre un filon'; }
    if (E.dr < prix(k, x, y)) return 'Trop cher'; return '';
  }
  function fertile(x, y) { let n = 0; for (let j = y; j < y + 3; j++) for (let i = x; i < x + 3; i++) if (dans(i, j) && T[ix(i, j)] === FERTILE) n++; return n; }
  function defriche(x, y) { const c = ix(x, y); if (T[c] === FORET) { T[c] = HERBE; E.coupe.push(c); return c; } return -1; }
  function route(x, y, gratuit) { const c = ix(x, y); if (!gratuit) E.dr -= prix('route', x, y); defriche(x, y); if (deg[c]) return; deg[c] = 1; E.r.push(c); sale = true; }
  function pose(k, x, y, gratuit) {
    if (!gratuit) { const r = peut(k, x, y); if (r) return null; } if (k === 'route') { route(x, y, gratuit); return { k, x, y }; }
    const q = B[k]; if (!gratuit) E.dr -= prix(k, x, y); for (let j = y; j < y + q.t; j++) for (let i = x; i < x + q.t; i++) defriche(i, j);
    const b = { i: E.nb++, k, x, y, o: 0, pv: q.t * q.t * 40 * (k === 'mur' ? 5 : k === 'tour' ? 4 : 1) }; if (k === 'maison') { b.n = 0; b.h = 0; } if (q.fait) { b.p = 0; b.q = 0; if (q.sol) b.s = Math.min(1, fertileMem(x, y) / 9 + .12); } if (q.g === 'merveille') { b.av = 0; b.w = {}; }
    E.b.push(b); marque(b, b.i); sale = true; E.cpt.batis++; return b;
  }
  const fertileMem = (x, y) => fertile(x, y);
  /* pose de plusieurs éléments d'un coup, annulable */
  function bati(k, L) { const dr = E.dr, f = []; for (const [x, y] of L) { const b = pose(k, x, y); if (b) f.push(b.i ? b.i : ix(x, y)); } if (f.length) dernier = { k, f, dr: dr - E.dr, t: E.t }; services(); emploi(); return f.length; }
  function annule() { if (!dernier || E.t - dernier.t > 300) return false; const d = dernier; dernier = null; if (d.k === 'route') { for (const c of d.f) if (deg[c]) { deg[c] = 0; E.r = E.r.filter((q) => q !== c); } } else for (const i of d.f) { const b = parId(i); if (b) retire(b); } E.dr += d.dr; sale = true; services(); return true; }
  function retire(b) { marque(b, 0); E.b = E.b.filter((q) => q !== b); E.pop = compte(); sale = true; }
  function demolit(x, y) { const b = en(x, y); if (b) { if (b.k === 'foyer') return 'L’aigle ne partira pas'; retire(b); E.dr += Math.round(B[b.k].c * .25); services(); return ''; } const c = ix(x, y); if (deg[c]) { deg[c] = 0; E.r = E.r.filter((q) => q !== c); sale = true; services(); return ''; } if (T[c] === FORET) { if (E.dr < 2) return 'Trop cher'; E.dr -= 2; defriche(x, y); return ''; } return 'Rien à raser ici'; }
  function ruine(b, pq) { const t = B[b.k].t; retire(b); for (let j = b.y; j < b.y + t; j++) for (let i = b.x; i < b.x + t; i++) if (!deg[ix(i, j)]) (E.ru = E.ru || []).push([i, j, E.m]); E.cpt.perdus++; dit(B[b.k].n + ' : ' + pq, 1, b.x, b.y); services(); }
  /* tracé en L */
  function trace(x0, y0, x1, y1) { const L = [], dx = Math.sign(x1 - x0), dy = Math.sign(y1 - y0), h = Math.abs(x1 - x0) >= Math.abs(y1 - y0); let x = x0, y = y0; L.push([x, y]); if (h) { while (x !== x1) L.push([x += dx, y]); while (y !== y1) L.push([x, y += dy]); } else { while (y !== y1) L.push([x, y += dy]); while (x !== x1) L.push([x += dx, y]); } return L; }

  /* ---------- services le long des routes ---------- */
  function actif(b) { const o = B[b.k].o; return !b.off && !b.feu && (o === 0 || b.o >= Math.max(1, o * .34)); }
  function portee(k) { let p = B[k].p; if (!p) return 0; if ((k === 'medecin' || k === 'theatre') && aDieu('apollon')) p *= 2; return Math.round(p * (1 + .2 * aug('sandales'))); }
  function nappe(b, p) { const D = new Int16Array(NN).fill(-1), F = []; for (const [x, y] of autour(b.x, b.y, B[b.k].t)) { const c = ix(x, y); if (deg[c] && D[c] < 0) { D[c] = 0; F.push(c); } } for (let q = 0; q < F.length; q++) { const c = F[q]; if (D[c] >= p) continue; const x = c % N; for (const d of [1, -1, N, -N]) { const e = c + d; if (e < 0 || e >= NN || (d === 1 && x === N - 1) || (d === -1 && x === 0)) continue; if (deg[e] && D[e] < 0) { D[e] = D[c] + 1; F.push(e); } } } return D; }
  function services() {
    sale = false; cov = {}; const beau = new Float32Array(NN);
    for (const b of E.b) { const q = B[b.k]; if (q.p && actif(b)) { const D = nappe(b, portee(b.k)), k = q.dieu || b.k; const C = cov[k] || (cov[k] = new Uint8Array(NN)); for (let i = 0; i < NN; i++) if (D[i] >= 0) C[i] = 1; } const v = q.beau || (q.dieu ? 3 : b.av >= 100 ? 8 : b.k === 'foyer' ? 3 : ['ferme', 'theatre', 'agora', 'maison'].includes(b.k) ? 0 : q.g === 'metier' || q.g === 'terre' || q.g === 'guerre' ? -1 : 0); if (v) for (let y = b.y - 3; y < b.y + q.t + 3; y++) for (let x = b.x - 3; x < b.x + q.t + 3; x++) if (dans(x, y)) beau[ix(x, y)] += v; }
    for (const b of E.b) { const t = B[b.k].t, R = autour(b.x, b.y, t).map(([x, y]) => ix(x, y)).filter((c) => deg[c]); b.rt = R.length ? 1 : 0; b.s_ = {}; for (const k in cov) if (R.some((c) => cov[k][c])) b.s_[k] = 1; if (b.k === 'maison') { let m = 0; for (let y = b.y; y < b.y + 2; y++) for (let x = b.x; x < b.x + 2; x++) m = Math.max(m, beau[ix(x, y)]); b.be = m; } }
  }
  /* ce qui manque à une maison pour le niveau n */
  function manque(b, n) {
    const s = b.s_ || {}, L = []; if (n >= 1 && !b.rt) L.push('une route contre elle'); if (n >= 2 && !s.fontaine) L.push('une fontaine'); if (n >= 3) { if (!s.agora) L.push('une agora'); else if (E.st.vivres <= 0) L.push('des vivres'); }
    if (n >= 4) { if (!s.zeus) L.push('un autel de Zeus'); if (E.st.huile <= 0) L.push('de l’huile'); }
    if (n >= 5) { if (!s.medecin) L.push('une maison d’Asclépios'); if (!s.theatre) L.push('un théâtre'); if (E.st.etoffe <= 0) L.push('de l’étoffe'); }
    if (n >= 6) { if (!s.gymnase) L.push('un gymnase'); if (!Object.keys(E.dieux).some((k) => k !== 'zeus' && s[k])) L.push('le temple d’un dieu'); if (b.be < 6) L.push('un quartier plus beau (jardins, statues)'); }
    return L;
  }
  const compte = () => E.b.reduce((s, b) => s + (b.h || 0), 0);
  const PRIO = ['fontaine', 'ferme', 'pecherie', 'agora', 'grenier', 'veille', 'autel', 'entrepot', 'bucheron', 'caserne', 'tour', 'medecin', 't_', 'oliveraie', 'pressoir', 'port', 'bergerie', 'tisserand', 'carriere', 'mine', 'bronzier', 'theatre', 'gymnase', 'w_'];
  const rang = (k) => { const i = PRIO.findIndex((p) => k.startsWith(p)); return i < 0 ? 50 : i; };
  function emploi() { let l = Math.floor(E.pop * (.45 + .05 * aug('labeur'))); if (E.cr.ivresse) l = Math.floor(l * .6); const L = E.b.filter((b) => B[b.k].o && !(b.av >= 100)).sort((a, b) => rang(a.k) - rang(b.k) || a.i - b.i); E.bras = l; E.besoin = 0; for (const b of L) { const o = B[b.k].o; const v = b.off || !b.rt ? 0 : Math.min(o, l); if (!b.off) E.besoin += o; if ((b.o >= o * .34) !== (v >= o * .34)) sale = true; b.o = v; l -= v; } E.libres = l; }
  function capacite(g) { let c = g === 'vivres' ? 120 : 40; for (const b of E.b) { const q = B[b.k].cap; if (q && actif(b) && (q[0] === g || (q[0] === '*' && g !== 'vivres'))) c += q[1]; } return Math.round(c * (1 + .5 * aug('jarres'))); }
  function ajoute(g, n) { const c = capacite(g), v = Math.max(0, Math.min(n, c - E.st[g])); E.st[g] += v; return v; }

  /* ---------- production et porteurs ---------- */
  function rendement(b) {
    const q = B[b.k]; if (!actif(b) || !b.rt) return 0; let r = b.o / q.o; if (b.s) r *= b.s;
    if (['ferme', 'oliveraie', 'bergerie'].includes(b.k)) { if (aDieu('demeter')) r *= 1.3; r *= 1 + .15 * aug('charrue'); if (E.cr.secheresse) r *= .4; } if (b.k === 'pecherie') { if (aDieu('poseidon')) r *= 1.4; r *= 1 + .25 * aug('filets'); if (E.cr.tempete) r = 0; }
    if (q.g === 'metier') { if (aDieu('athena')) r *= 1.25; r *= 1 + .2 * aug('outils'); if (E.cr.panne) r = 0; } if (b.k === 'carriere' || b.k === 'mine') r *= 1 + .3 * aug('pics'); if (E.hum < 25) r *= .6; return r;
  }
  function chemin(b, bien) { /* route la plus courte vers un dépôt */
    const D = nappe(b, 200); let m = null, md = 1e9; for (const c of E.b) { const q = B[c.k].cap; if (c.k !== 'foyer' && !(q && actif(c) && (q[0] === bien || (q[0] === '*' && bien !== 'vivres')))) continue; for (const [x, y] of autour(c.x, c.y, B[c.k].t)) { const d = D[ix(x, y)]; if (d >= 0 && d < md) { md = d; m = ix(x, y); } } }
    if (m == null) return null; const P = [m]; while (D[m] > 0) { const x = m % N; for (const d of [1, -1, N, -N]) { const e = m + d; if (e < 0 || e >= NN || (d === 1 && x === N - 1) || (d === -1 && x === 0)) continue; if (D[e] === D[m] - 1) { m = e; P.push(m); break; } } } return P.reverse();
  }
  function produit() {
    for (const b of E.b) {
      const q = B[b.k]; if (!q.fait) continue; const [g, lot, mo] = q.fait;
      if (b.q > 0) { if (E.t % 20 === b.i % 20 && b.rt) { if (E.st[g] >= capacite(g)) { b.pl = 1; continue; } const P = chemin(b, g); if (P) { E.ch.push({ g, q: b.q, P, p: 0 }); b.q = 0; b.pl = 0; } else b.pl = 2; } if (b.p >= 1) continue; }
      if (b.p < 1) { if (q.prend && b.p === 0) { if (E.st[q.prend] < lot) { b.att = 1; continue; } if (rendement(b) <= 0) continue; E.st[q.prend] -= lot; b.att = 0; } b.p += rendement(b) * mo / lot / MOIS; }
      if (b.p >= 1 && !b.q) { b.p = 0; b.q = lot; }
    }
    for (const c of E.ch) { c.p += .13; if (c.p >= c.P.length - 1) { ajoute(c.g, c.q); c.fin = 1; } } if (E.ch.some((c) => c.fin)) E.ch = E.ch.filter((c) => !c.fin);
  }

  /* ---------- le mois ---------- */
  function mois() {
    E.m++; const D = DIF[E.dif], bil = { impots: 0, ventes: 0, achats: 0, salaires: 0, entretien: 0, tribut: 0 }; emploi(); if (sale) services();
    /* maisons */
    let pop = compte(), cap = 0, ser = {}; const M = E.b.filter((b) => b.k === 'maison'); const faim = E.st.vivres <= 0;
    for (const b of M) { let n = 0; while (n < 6 && !manque(b, n + 1).length) n++; if (n > b.n) { b.mu = (b.mu || 0) + 1; if (b.mu >= 2 || b.n === 0) { b.n++; b.mu = 0; b.neuf = E.t; } } else if (n < b.n) { b.mu = (b.mu || 0) - 1; if (b.mu <= -3) { b.n--; b.mu = 0; } } else b.mu = 0; cap += CAP[b.n]; if (b.h > CAP[b.n]) b.h = Math.max(CAP[b.n], b.h - 4); for (const k in b.s_) ser[k] = (ser[k] || 0) + 1; }
    const part = (k) => M.length ? (ser[k] || 0) / M.length : 0; E.part = {}; for (const k in ser) E.part[k] = part(k);
    /* faim et arrivées */
    E.st.vivres = Math.max(0, E.st.vivres - pop / 10 * (1 - .1 * aug('frugal'))); if (faim && pop > 20) { for (const b of M) if (al() < .5) b.h = Math.max(0, b.h - Math.ceil(b.h * .08)); if (E.m % 3 === 0) dit('Les greniers sont vides, des familles partent.', 1); }
    if (E.hum > 38 && !faim && !E.cr.peste) { let n = Math.ceil((6 + pop * .05) * (E.hum - 30) / 40 * (1 + .3 * aug('renom')) * (E.liesse ? 1.6 : 1)); for (const b of M.slice().sort((a, b) => a.h / CAP[a.n] - b.h / CAP[b.n])) { if (!n) break; if (!b.rt) continue; const v = Math.min(n, CAP[b.n] - b.h, 6); if (v > 0) { b.h += v; n -= v; b.arr = E.t; } } }
    if (E.hum < 24) for (const b of M) if (al() < .3) b.h = Math.max(0, b.h - 2);
    /* consommation des biens fins */
    let h4 = 0, h5 = 0; for (const b of M) { if (b.n >= 4) h4 += b.h; if (b.n >= 5) h5 += b.h; } E.st.huile = Math.max(0, E.st.huile - h4 / 70); E.st.etoffe = Math.max(0, E.st.etoffe - h5 / 90);
    pop = E.pop = compte(); emploi(); if (sale) services();
    /* argent */
    const tx = [0, .5, 1, 1.45, 1.9][E.taxe]; for (const b of M) bil.impots += b.h * IMP[b.n] * tx; if (aDieu('dionysos')) bil.impots *= 1.2; bil.impots *= 1 + .15 * aug('cadastre'); for (const b of E.b) { bil.salaires += b.o * .075; bil.entretien += B[b.k].e * (b.off ? .3 : 1); } bil.entretien *= (1 + E.age * .15) * (1 - .15 * aug('macons')); for (const g of E.gr) if (!g.c) bil.salaires += g.n * .3;
    commerce(bil); for (const v of E.v5) if (v.soumis) bil.tribut += Math.round(v.f * .35); for (const c of E.col || []) { if (c.g === 'dr') bil.tribut += envoi('dr'); else ajoute(c.g, envoi(c.g)); } E.dr += bil.impots + bil.ventes + bil.tribut - bil.achats - bil.salaires - bil.entretien; E.bil = bil;
    if (E.dr < 0 && !E.secours) { E.secours = 1; E.dr += 500; dit('La caisse était vide. Delphes avance 500 drachmes, une seule fois.', 2); } if (E.dr < 0) { E.dette++; if (E.dette === 1) dit('La caisse est vide. Tant qu’elle l’est, tu ne peux plus bâtir.', 1); if (E.dette === 18) dit('Encore six mois de dettes et l’assemblée te chassera.', 1); if (E.dette >= 24 && !E.fini) E.fini = 2; } else E.dette = 0;
    if (E.prets) { for (const p of E.prets) if (E.m >= p[0]) { E.dr -= p[1]; dit('Le prêteur est repassé : −' + p[1] + ' drachmes.', 1); } E.prets = E.prets.filter((p) => E.m < p[0]); }
    /* humeur */
    const cho = E.bras ? Math.max(0, E.libres / Math.max(1, E.bras)) : 0; let h = 56 + [14, 7, 0, -12, -26][E.taxe] + (faim && pop > 20 ? -34 : 4) - (pop > 60 ? Math.max(0, cho - .2) * 40 : 0) + part('theatre') * 8 + part('gymnase') * 6 + part('zeus') * 6 + (aDieu('dionysos') ? 8 : 0) + 4 * aug('jeux') + (E.liesse ? 16 : 0) - (E.cr.peste ? 14 : 0) - E.b.filter((b) => b.k === 'maison' && b.n === 0 && b.h).length * .5; E.humc = Math.max(0, Math.min(100, h)); E.hum += Math.max(-4, Math.min(3, E.humc - E.hum)); if (E.liesse) E.liesse--;
    /* dieux */
    if (E.fetecd) E.fetecd--; for (const k in E.dieux) { const g = E.dieux[k]; if (g.cd) g.cd--; let c = 20 + 66 * part(k) + (acheve('w_temple') ? 20 : 0) + 8 * aug('encens') - (D.d - 1) * 20; if (E.pop < 40) c = 50; g.c = Math.max(0, Math.min(100, c)); g.f += Math.max(-1.6, Math.min(2.2, g.c - g.f)); g.f = Math.max(0, Math.min(100, g.f)); if (g.f < 26 && g.f > 20 && E.m % 4 === 0) dit(DIEUX[k].n + ' gronde. Il manque de fidèles.', 1); if (g.f <= 18 && E.m > 14 && !g.cc && al() < .12) colere(k); if (g.cc) g.cc--; }
    crises(D); for (const k in E.cr) if (--E.cr[k] <= 0) { delete E.cr[k]; dit({ peste: 'La peste est passée.', secheresse: 'La pluie est revenue.', tempete: 'La mer s’est calmée.', panne: 'Les ateliers reprennent.', ivresse: 'La cité a dessoûlé.', egide: 'L’égide s’efface.' }[k] || 'Le calme revient.'); }
    if (E.ru) { E.ru = E.ru.filter((r) => E.m - r[2] < 12 && !occ[ix(r[0], r[1])] && !deg[ix(r[0], r[1])]); if (!E.ru.length) delete E.ru; }
    for (const b of E.b) if (b.av != null && b.av < 100) chantier(b); troupesMois();
    if (!E.fini && pop === 0 && E.m > 30) E.fini = 2;
  }
  function chantier(b) { const q = B[b.k], r = b.o / q.o; if (!b.rt || r < .3) return; let f = 0, n = 0; for (const g in q.w) { const a = b.w[g] || 0, v = Math.min(q.w[g] - a, E.st[g], Math.ceil(q.w[g] / 14 * r * (1 + .3 * aug('grues')))); b.w[g] = a + v; E.st[g] -= v; f += b.w[g] / q.w[g]; n++; } b.av = Math.floor(f / n * 100); if (b.av >= 100) { b.av = 100; E.gloire += 300; b.o = 0; sale = true; dit(q.n + ' : l’ouvrage est achevé. +300 gloire', 2, b.x, b.y); E.file.push({ k: 'merveille', b: b.k }); } }

  /* ---------- commerce ---------- */
  function coef() { return (aDieu('poseidon') ? 1.3 : 1) * (acheve('w_phare') ? 1.5 : 1) * (1 + .25 * aug('voiles')); }
  function commerce(bil) {
    const P = E.b.filter((b) => b.k === 'port' && actif(b) && b.rt); E.nav = 0; if (!P.length || E.cr.tempete) return; const e = Math.min(2, P.reduce((s, b) => s + b.o / 8, 0));
    for (const v of E.v5) { if (!v.route && !v.soumis) continue; let act = 0; for (const g of v.achete) if (E.com[g][0] === 1) { const q = Math.min(Math.max(0, Math.floor(E.st[g] - E.com[g][1])), Math.floor(5 * e * coef())); if (q > 0) { E.st[g] -= q; const s = q * BIENS[g][1] * (1 + .15 * aug('balances')) * (.85 + v.rel / 330); bil.ventes += s; E.cpt.vente += s; act = 1; } } for (const g of v.vend) if (E.com[g][0] === 2) { const q = Math.min(Math.max(0, Math.floor(Math.min(E.com[g][1], capacite(g)) - E.st[g])), Math.floor(5 * e * coef()), Math.max(0, Math.floor(E.dr / (BIENS[g][1] * 1.4)))); if (q > 0) { E.st[g] += q; bil.achats += q * BIENS[g][1] * 1.3; act = 1; } } if (act) { E.nav++; v.rel = Math.min(100, v.rel + .4); } }
  }
  const coutRoute = (v) => 120 + Math.round(v.f * 2);
  function ouvreRoute(v) { if (E.dr < coutRoute(v)) return 'Trop cher'; if (v.rel < 25) return 'Ils te détestent'; E.dr -= coutRoute(v); v.route = 1; dit('Route ouverte vers ' + v.n + '.', 2); return ''; }
  function cadeau(v) { if (E.dr < 80) return 'Trop cher'; E.dr -= 80; v.rel = Math.min(100, v.rel + 9); return ''; }

  /* ---------- dieux ---------- */
  const prixColonie = () => Math.round(1200 * Math.pow(1.45, (E.col || []).length) / 50) * 50;
  function colonie(g) { if (E.age < 2) return AGES[2]; if (E.dr < prixColonie()) return 'Trop cher'; if (E.pop < 200) return '200 habitants requis'; E.dr -= prixColonie(); preleve(40); E.col = E.col || []; const L = ['Néa Polis', 'Kallipolis', 'Massalia', 'Kymè', 'Tarente', 'Olbia', 'Cyrène', 'Sélinonte', 'Nikaia', 'Emporion', 'Trébizonde', 'Akragas']; const i = E.col.length, n = L[i % L.length] + (i >= L.length ? ' ' + (1 + Math.floor(i / L.length)) : ''); E.col.push({ n, g }); E.gloire += 120 + 40 * i; dit('Colonie fondée : ' + n + '. Elle enverra ' + (g === 'dr' ? 'de l’argent' : BIENS[g][0].toLowerCase()) + ' chaque mois.', 2); return ''; }
  const envoi = (g) => g === 'dr' ? 45 : Math.max(3, Math.round(40 / BIENS[g][1]));
  const prixFete = () => 60 + Math.round(E.pop * .25);
  function fete(k) { if (E.fetecd) return 'Trop tôt'; if (E.dr < prixFete()) return 'Trop cher'; E.dr -= prixFete(); E.fetecd = 6; E.dieux[k].f = Math.min(100, E.dieux[k].f + 24); E.liesse = Math.max(E.liesse, 2); return ''; }
  function miraclePret(k) { const g = E.dieux[k]; if (g.f < 70) return 'Faveur 70 requise'; if (g.cd) return 'Dans ' + g.cd + ' mois'; if (k === 'zeus' && !E.gr.some((q) => q.c)) return 'Aucun ennemi'; return ''; }
  function miracle(k) {
    if (miraclePret(k)) return false; const g = E.dieux[k]; g.f -= Math.round(40 * (1 - .25 * aug('oracle'))); g.cd = 12; const F = E.gr.filter((q) => q.c); E.fx = E.fx || [];
    if (k === 'zeus') { const c = F.sort((a, b) => b.pv - a.pv)[0]; blesse(c, 150 + E.age * 50); E.fx.push(['foudre', c.x, c.y]); } if (k === 'demeter') { E.st.vivres = capacite('vivres'); delete E.cr.secheresse; } if (k === 'poseidon') for (const c of F) if (c.mer || presEau(c.x, c.y, 6)) { E.fx.push(['vague', c.x, c.y]); blesse(c, 9999); } if (k === 'athena') E.cr.egide = 3; if (k === 'ares') for (const c of F) { E.fx.push(['sang', c.x, c.y]); blesse(c, c.pv / 2); }
    if (k === 'apollon') { for (const b of E.b) delete b.feu; delete E.cr.peste; E.liesse = 3; E.hum = Math.min(100, E.hum + 15); } if (k === 'dionysos') { E.liesse = 4; E.hum = Math.min(100, E.hum + 25); }
    E.fx.push(['dieu', k]); dit(DIEUX[k].n + ' : ' + DIEUX[k].mir + '.', 2); return true;
  }
  const presEau = (x, y, r) => { x = Math.round(x); y = Math.round(y); for (let j = y - r; j <= y + r; j++) for (let i = x - r; i <= x + r; i++) if (dans(i, j) && T[ix(i, j)] === EAU) return true; return false; };
  function colere(k) {
    E.dieux[k].cc = 14; E.dieux[k].f += 8; const b = E.b.filter((q) => q.k !== 'foyer' && q.k !== 'mur'); E.fx = E.fx || []; E.fx.push(['colere', k]); let t = DIEUX[k].col;
    if (k === 'zeus' && b.length) { const c = un(b); c.feu = 1; E.fx.push(['foudre', c.x, c.y]); } if (k === 'demeter') { E.st.vivres *= .45; E.cr.secheresse = 4; } if (k === 'poseidon') E.cr.tempete = 7; if (k === 'athena') E.cr.panne = 4; if (k === 'ares') { const g = E.gr.filter((q) => !q.c && !q.ab); if (g.length) E.gr = E.gr.filter((q) => q !== g[0]); else E.hum -= 12; } if (k === 'apollon') E.cr.peste = 5; if (k === 'dionysos') E.cr.ivresse = 4;
    dit('Colère de ' + DIEUX[k].n + '. ' + t, 1);
  }

  /* ---------- âges ---------- */
  function conditions() {
    const n = (l) => E.b.filter((b) => b.k === 'maison' && b.n >= l).length, a = (k) => E.b.some((b) => b.k.startsWith(k) && actif(b));
    return [null, { l: [['80 habitants', E.pop >= 80], ['4 maisons de terre', n(2) >= 4], ['Un autel de Zeus', a('autel')]], dr: 300, st: { bois: 20 } }, { l: [['280 habitants', E.pop >= 280], ['4 maisons à cour', n(4) >= 4], ['Le temple de ton dieu', a('t_')], ['Une caserne', a('caserne')]], dr: 800, st: { marbre: 30 } }, { l: [['650 habitants', E.pop >= 650], ['5 demeures', n(5) >= 5], ['Un théâtre', a('theatre')]], dr: 1600, st: { marbre: 60, bronze: 12 } }][E.age + 1] || null;
  }
  const choixDieux = () => { const L = CHOIXDIEUX[E.age + 1] || []; return E.impose && L.includes(E.impose) ? [E.impose] : L; };
  function pretAge() { const c = conditions(); return !!c && E.age < E.ageMax && c.l.every((q) => q[1]) && E.dr >= c.dr && Object.keys(c.st).every((g) => E.st[g] >= c.st[g]); }
  function passeAge(d) { const c = conditions(); if (!pretAge() || !choixDieux().includes(d)) return false; E.dr -= c.dr; for (const g in c.st) E.st[g] -= c.st[g]; E.age++; if (!E.dieux[d]) E.dieux[d] = { f: 50, cd: 0 }; E.gloire += 150 * E.age; E.liesse = 3; dit(AGES[E.age] + '. ' + DIEUX[d].n + ' veille sur toi.', 2); if (E.age === 1) E.px.raid = Math.max(E.px.raid, E.m + 20); if (E.age === 2) E.px.monstre = E.m + 26; return true; }

  /* ---------- crises ---------- */
  function risques(b) { return b.s_ && b.s_.veille ? .0005 : .006; }
  function crises(D) {
    if (E.pop < 30) { E.px.raid++; return; }
    for (const b of E.b) if (!b.feu && !['foyer', 'mur', 'jardin', 'statue', 'tour', 'fontaine', 'veille', 'autel'].includes(b.k) && !(b.k === 'maison' && !b.h) && !b.k.startsWith('w_') && E.m > 10 && al() < risques(b) * D.d * (E.hum < 20 ? 3 : 1) * (1 - .4 * Math.min(2, aug('seaux')))) { b.feu = 1; E.cpt.feux++; dit('Le feu ! ' + B[b.k].n, 1, b.x, b.y); }
    const med = (E.part && E.part.medecin) || 0; if (!E.cr.peste && E.pop > 180 && E.m > 24 && al() < .011 * D.d * (1 - med * .85)) { E.cr.peste = 4 + (med < .5 ? 3 : 0); dit('La peste entre en ville.', 1); }
    if (E.cr.peste) for (const b of E.b) if (b.k === 'maison' && !(b.s_ && b.s_.medecin) && b.h > 4 && al() < .4) b.h -= Math.ceil(b.h * .1);
    if (!E.cr.secheresse && E.m > 30 && al() < .007 * D.d) { E.cr.secheresse = 6; dit('Sécheresse. Les champs ne donnent presque plus.', 1); }
    if (E.age >= 1 && E.m >= E.px.raid) { E.px.raid = E.m + Math.round(des(20, 30) / Math.sqrt(D.r)); annonce('raid'); } if (E.age >= 2 && E.m >= E.px.monstre) { E.px.monstre = E.m + des(40, 60); annonce('monstre'); }
    if (E.av) { E.av.m--; if (E.av.m <= 0) { debarque(E.av); E.av = null; } }
    if (E.m >= E.px.aug) { E.px.aug = E.m + 36; E.file.push({ k: 'augure' }); } if (E.b.some((b) => b.k === 'gymnase') && E.m >= E.px.jeux) { E.px.jeux = E.m + 48; olympiades(); } else if (E.m >= E.px.jeux) E.px.jeux = E.m + 12;
    if (E.m >= E.px.ev) { E.px.ev = E.m + des(9, 15); E.file.push({ k: 'evenement', a: al() }); }
  }
  function force() { return (5 + E.m / 12 * .95 + E.age * 4 + Math.max(0, E.pop - 300) / 90) * DIF[E.dif].r * (acheve('w_colosse') ? .75 : 1); }
  function annonce(q) { if (E.av) return; const mer = al() < .6; if (q === 'monstre') { const k = ['minotaure', 'cyclope', 'hydre'][Math.min(2, E.cpt.monstres + (al() < .3 ? 1 : 0))]; E.av = { m: 4, k, n: 1, mer: k === 'hydre' ? 1 : 0, x: 0 }; dit('Un ' + TR[k].n.toLowerCase() + ' approche. Il sera là dans quatre mois.'.replace('Un hydre', 'Une hydre'), 1); if (k === 'hydre') E.jn[E.jn.length - 1].t = 'Une hydre approche. Elle sera là dans quatre mois.'; } else { E.av = { m: 4, k: mer ? 'pirate' : 'ennemi', n: Math.round(force()), mer: mer ? 1 : 0 }; dit(mer ? 'Voiles noires à l’horizon : ' + E.av.n + ' pirates, dans quatre mois.' : 'Une armée marche sur nous : ' + E.av.n + ' hommes, dans quatre mois.', 1); } E.fx = E.fx || []; E.fx.push(['alerte']); }
  function debarque(a) {
    const f = E.b.find((b) => b.k === 'foyer'), D = marche(f.x - 1, f.y - 1, 1), L = []; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const c = ix(x, y); if (D[c] < 0 || D[c] < 9) continue; const co = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([u, w]) => dans(x + u, y + w) && T[ix(x + u, y + w)] === EAU), bo = x < 1 || y < 1 || x > N - 2 || y > N - 2; if (a.mer ? co : bo) L.push([x, y]); }
    if (!L.length) for (let i = 0; i < NN; i++) if (D[i] > 14) L.push([i % N, i / N | 0]); if (!L.length) return; const p = un(L); let n = a.n, k = 0; const s = TR[a.k];
    if (s.b) { const g = groupe(1, a.k, p[0], p[1], 1); g.pv = g.pm = s.pv * (1 + E.m / 480) * DIF[E.dif].d; g.faim = 5; g.mer = a.mer; } else while (n > 0 && k < 7) { const m = Math.min(9, n); const g = groupe(1, a.k, p[0] + (k % 3) * .8 - .8, p[1] + (k / 3 | 0) * .8 - .4, m); g.mer = a.mer; g.faim = Math.min(3, 1 + Math.floor(E.m / 120)); n -= m; k++; }
    E.assaut = { k: a.k, p, m: E.m, n: a.n, t: 0 }; dit(s.b ? s.n + ' : ' + (a.k === 'hydre' ? 'elle' : 'il') + ' est là !' : a.mer ? 'Ils débarquent !' : 'L’ennemi est là !', 1, p[0], p[1]); E.fx = E.fx || []; E.fx.push(['debarque', p[0], p[1], a.mer]);
  }
  function olympiades() { const s = 30 + (E.part.gymnase || 0) * 40 + (E.part.theatre || 0) * 10 + faveur('zeus') * .2 + al() * 40 + 12 * aug('athletes'), p = s > 105 ? 1 : s > 88 ? 2 : s > 72 ? 3 : 0; if (p) { const g = [0, 120, 70, 40][p]; E.gloire += g; E.dr += g * 2; E.liesse = 3; E.cpt.jeux++; dit('Jeux d’Olympie : ' + ['', 'victoire', 'deuxième place', 'troisième place'][p] + '. +' + g + ' gloire', 2); } else dit('Jeux d’Olympie : nos athlètes rentrent sans couronne.'); }

  /* ---------- troupes ---------- */
  function groupe(c, k, x, y, n) { const s = TR[k], g = { i: E.ng++, c, k, x, y, n, pv: n * s.pv, pm: n * s.pv, d: 0 }; E.gr.push(g); return g; }
  const casernes = () => E.b.filter((b) => b.k === 'caserne'), places = () => casernes().length * 2 + aug('tentes'), nosTroupes = () => E.gr.filter((g) => !g.c);
  function recrute(k) { const s = TR[k]; if (s.a > E.age) return AGES[s.a]; const c = casernes().filter((b) => actif(b) && !b.fo); if (nosTroupes().length + casernes().filter((b) => b.fo).length >= places()) return 'Casernes pleines'; if (!c.length) return casernes().length ? 'Formation en cours' : 'Aucune caserne active'; if (E.dr < s.dr) return 'Trop cher'; if (E.st[s.bien[0]] < s.bien[1]) return 'Il faut ' + s.bien[1] + ' ' + BIENS[s.bien[0]][0].toLowerCase(); if (E.pop < 40) return 'Trop peu d’habitants'; E.dr -= s.dr; E.st[s.bien[0]] -= s.bien[1]; c[0].fo = { k, p: 0 }; return ''; }
  function sortie(b) { for (const [x, y] of autour(b.x, b.y, B[b.k].t)) if (passe(x, y, 0)) return [x, y]; return [b.x + 3, b.y + 3]; }
  function preleve(n) { for (const b of E.b.filter((q) => q.k === 'maison').sort((a, b) => b.h - a.h)) { if (n <= 0) break; const v = Math.min(n, 2, b.h); b.h -= v; n -= v; } E.pop = compte(); }
  function troupesMois() {
    for (const b of casernes()) if (b.fo && actif(b)) { b.fo.p += (aDieu('ares') ? 1 : .5) * (1 + .5 * aug('tambours')); if (b.fo.p >= 1) { const s = TR[b.fo.k], [x, y] = sortie(b); preleve(s.s); const g = groupe(0, b.fo.k, x, y, s.s); g.pv = g.pm = s.s * s.pv * (1 + .2 * aug('cuirasses')); b.fo = null; dit(s.n + ' : la troupe est prête.', 2, x, y); } }
    for (const g of nosTroupes()) { if (g.ab) { if (--g.ab <= 0) retourne(g); continue; } if (!E.gr.some((q) => q.c) && g.pv < g.pm && casernes().some((b) => actif(b))) { const a = g.n; g.pv = Math.min(g.pm, g.pv + g.pm * .12); g.n = Math.ceil(g.pv / (g.pm / TR[g.k].s) - 1e-6); if (g.n > a) preleve(g.n - a); } }
  }
  function passe(x, y, c) { if (!dans(x, y)) return false; const i = ix(x, y); if (T[i] === EAU || T[i] === ROCHE || T[i] === CUIVRE) return false; if (!occ[i]) return true; const b = parId(occ[i]); return b.k === 'mur' && !c && !!deg[i]; }
  /* distances de marche depuis une case ; large = traverse les bâtiments */
  function marche(x, y, large, c) { const D = new Int16Array(NN).fill(-1), F = [ix(x, y)]; D[F[0]] = 0; for (let q = 0; q < F.length; q++) { const i = F[q], X = i % N, Y = i / N | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = X + a, w = Y + b; if (!dans(u, w)) continue; const e = ix(u, w); if (D[e] >= 0) continue; if (large ? T[e] === EAU || T[e] === ROCHE || T[e] === CUIVRE : !passe(u, w, c)) continue; D[e] = D[i] + 1; F.push(e); } } return D; }
  function va(g, x, y) { x = Math.max(0, Math.min(N - 1, Math.round(x))); y = Math.max(0, Math.min(N - 1, Math.round(y))); const D = marche(Math.round(g.x), Math.round(g.y), 0, g.c); let m = -1, md = 1e9; for (let j = Math.max(0, y - 9); j <= Math.min(N - 1, y + 9); j++) for (let i = Math.max(0, x - 9); i <= Math.min(N - 1, x + 9); i++) { const k = ix(i, j); if (D[k] >= 0) { const d = Math.hypot(i - x, j - y) * 50 + D[k]; if (d < md) { md = d; m = k; } } } if (m < 0) return false; const P = [m]; while (D[m] > 0) { const X = m % N; let ok = 0; for (const d of [1, -1, N, -N]) { const e = m + d; if (e < 0 || e >= NN || (d === 1 && X === N - 1) || (d === -1 && X === 0)) continue; if (D[e] === D[m] - 1) { m = e; P.push(m); ok = 1; break; } } if (!ok) break; } P.pop(); g.P = P; return true; }
  function ordre(g, x, y) { g.garde = 0; const r = va(g, x, y); if (r) { g.ox = g.P.length ? g.P[0] % N : g.x; g.oy = g.P.length ? g.P[0] / N | 0 : g.y; g.for = 1; } return r; }
  function pas(g, k) { if (!g.P || !g.P.length) return false; const c = g.P[g.P.length - 1], x = c % N, y = c / N | 0; if (!passe(x, y, g.c)) { const b = en(x, y); g.P = null; if (g.c && b) g.cb = b.i; return false; } const dx = x - g.x, dy = y - g.y, d = Math.hypot(dx, dy), v = TR[g.k].v * (k || 1); if (d <= v) { g.x = x; g.y = y; g.P.pop(); } else { g.x += dx / d * v; g.y += dy / d * v; } if (d > .01) g.d = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 0 : 2) : (dy > 0 ? 1 : 3); g.mv = E.t; return true; }
  function blesse(g, q) { if (!g) return; if (!g.c && E.cr.egide) return; g.pv -= q; const u = g.pm / TR[g.k].s / (g.c && !TR[g.k].b ? 1 : 1), n = TR[g.k].b ? 1 : Math.max(0, Math.ceil(g.pv / (g.c ? TR[g.k].pv : u) - 1e-6)); g.n = Math.min(g.n, n); g.tch = E.t; if (g.pv <= 0) { E.gr = E.gr.filter((k) => k !== g); if (g.c) { E.gloire += TR[g.k].b ? 120 : 8; if (E.assaut) E.assaut.t++; } else dit(TR[g.k].n + ' : la troupe est tombée.', 1, g.x, g.y); } }
  const dis = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), puis = (g) => { const s = TR[g.k]; let p = s.b ? s.at : s.at * Math.min(g.n, 7); if (!g.c) { if (aDieu('ares')) p *= 1.35; p *= 1 + .15 * aug('lances'); } return p * .055; };
  function face(g, x, y) { const dx = x - g.x, dy = y - g.y; g.d = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 0 : 2) : (dy > 0 ? 1 : 3); g.fr = E.t; }
  function guerre() {
    const F = E.gr.filter((g) => g.c); if (!F.length) { if (E.assaut) { const a = E.assaut; E.assaut = null; a.fui = TR[a.k].b ? !a.t : (a.f || 0) > a.t; if (TR[a.k].b && !a.fui) { E.cpt.monstres++; E.dr += 250; dit(TR[a.k].n + (a.k === 'hydre' ? ' vaincue' : ' vaincu') + '. +250 drachmes', 2); } else if (!a.fui) { E.cpt.raids++; const g = 30 + Math.round(force() * 4); E.dr += g; E.gloire += 40; dit((a.f ? 'L’ennemi est en déroute' : 'L’ennemi est anéanti') + '. Butin : ' + g + ' drachmes.', 2); } else dit(TR[a.k].b ? 'Le monstre repart, rassasié.' : 'L’ennemi repart avec son butin.', 1); E.hum = Math.min(100, E.hum + (a.fui ? -6 : 8)); } for (const g of nosTroupes()) if (!g.ab && g.P && g.P.length) pas(g); return; }
    const A = nosTroupes().filter((g) => !g.ab);
    for (const g of A) { const s = TR[g.k]; let c = null, d = 1e9; for (const f of F) { const q = dis(g, f); if (q < d && f.pv > 0) { d = q; c = f; } }
      if (g.for && g.P && g.P.length && !(d <= s.r)) { pas(g); continue; } g.for = 0; if (c && d <= s.r) { g.P = null; face(g, c.x, c.y); blesse(c, puis(g)); } else if (c && d < 9 && !g.garde) { if (!g.P || !g.P.length || E.t % 12 === g.i % 12) va(g, c.x, c.y); pas(g); } else pas(g); }
    for (const b of E.b) if (b.k === 'tour' && actif(b)) { let c = null, d = 6.5; for (const f of F) { const q = Math.hypot(f.x - b.x, f.y - b.y); if (q < d && f.pv > 0) { d = q; c = f; } } if (c) { blesse(c, .55 * (aDieu('athena') ? 2 : 1) * (1 + .3 * aug('lances'))); if (E.t % 14 === b.i % 14) (E.fx = E.fx || []).push(['fleche', b.x, b.y, c.x, c.y]); } }
    for (const g of F) { if (g.pv <= 0) continue; const s = TR[g.k]; let c = null, d = 1e9; for (const f of A) if (f.pv > 0) { const q = dis(g, f); if (q < d) { d = q; c = f; } }
      if (c && d <= s.r) { face(g, c.x, c.y); blesse(c, puis(g)); g.P = null; continue; }
      if (g.fuit) { if (!pas(g)) { E.gr = E.gr.filter((q) => q !== g); if (E.assaut) E.assaut.f = (E.assaut.f || 0) + 1; } continue; }
      if (c && d < 3.5 && !s.b) { if (!g.P || E.t % 10 === g.i % 10) { va(g, c.x, c.y); if (g.P && g.P.length) { pas(g); continue; } } else { pas(g); continue; } }
      let b = g.cb ? parId(g.cb) : null; if (!b) { g.cb = 0; let m = 1e9; for (const q of E.b) { if (q.k === 'mur' || q.k === 'jardin') continue; const z = B[q.k].t / 2 - .5, e = Math.hypot(q.x + z - g.x, q.y + z - g.y) + (q.k === 'foyer' ? 3 : ['maison', 'entrepot', 'grenier', 'agora'].includes(q.k) ? 0 : 2) + ((q.i * 7 + g.i * 13) % 5) * .6; if (e < m) { m = e; b = q; } } if (!b) { g.fuit = 1; continue; } g.cb = b.i; g.P = null; }
      const t = B[b.k].t, px = Math.max(b.x, Math.min(b.x + t - 1, g.x)), py = Math.max(b.y, Math.min(b.y + t - 1, g.y)); if (Math.hypot(px - g.x, py - g.y) <= 1.45) { face(g, px, py); g.P = null; if (b.k === 'foyer') { const v = Math.round(Math.max(0, E.dr) * .12); E.dr -= v; dit('Ils pillent le trésor : ' + v + ' drachmes.', 1, b.x, b.y); g.faim = 0; } else if (!E.cr.egide) { b.pv -= puis(g) * (s.b ? 2.4 : 1.5); b.tch = E.t; if (b.pv <= 0) { const m = b.k === 'mur' || b.k === 'tour'; ruine(b, 'détruit par l’ennemi'); g.cb = 0; if (!m) g.faim--; } } if (g.faim <= 0) { g.fuit = 1; const p = E.assaut ? E.assaut.p : [0, 0]; va(g, p[0], p[1]); } }
      else if (!g.P || !g.P.length) { if (!va(g, px, py) || !g.P.length) mureProche(g, px, py); else { const z = g.P[0]; if (Math.hypot(z % N - px, (z / N | 0) - py) > 1.6) mureProche(g, px, py); } pas(g); } else if (!pas(g) && !g.cb) g.P = null; }
  }
  /* bloqué par un rempart : on s'en prend au plus proche */
  function mureProche(g, x, y) { let m = 1e9, b = null; for (const q of E.b) if (q.k === 'mur' || q.k === 'tour') { const e = Math.hypot(q.x - g.x, q.y - g.y) + Math.hypot(q.x - x, q.y - y) * .3; if (e < m) { m = e; b = q; } } if (b) { g.cb = b.i; va(g, b.x, b.y); } else { g.cb = 0; g.faim--; if (g.faim <= 0) g.fuit = 1; } }
  function feux() { if (E.t % 10) return; for (const b of E.b) if (b.feu) { b.feu++; if (b.s_ && b.s_.veille && b.feu > 6) { delete b.feu; dit(B[b.k].n + ' : feu éteint par les guetteurs.', 0, b.x, b.y); sale = true; continue; } b.pv -= B[b.k].t * B[b.k].t * 2.6; if (b.feu === 8) for (const [x, y] of autour(b.x, b.y, B[b.k].t)) { const c = en(x, y); if (c && !c.feu && c.k !== 'foyer' && c.k !== 'mur' && c.k !== 'fontaine' && !c.k.startsWith('w_') && al() < .05) c.feu = 1; } if (b.pv <= 0) ruine(b, 'réduit en cendres'); } else if (b.pv < pvMax(b) && E.t % 80 === 0 && !E.gr.some((g) => g.c)) b.pv = Math.min(pvMax(b), b.pv + pvMax(b) * .1); }
  const pvMax = (b) => B[b.k].t * B[b.k].t * 40 * (b.k === 'mur' ? 5 : b.k === 'tour' ? 4 : 1);

  /* ---------- expéditions ---------- */
  const forceTroupe = (g) => g.pv / 12 * (TR[g.k].at / 3) * (aDieu('ares') ? 1.35 : 1) * (1 + .15 * aug('lances'));
  function chances(v, L) { const p = L.reduce((s, g) => s + forceTroupe(g), 0); return Math.max(.02, Math.min(.96, p * p / (p * p + v.f * v.f * .55))); }
  function expedition(v, L) { if (!L.length) return; const c = chances(v, L); v.att = 1; for (const g of L) { g.ab = 4; g.vers = v.n; g.P = null; } E.exp = { v: v.n, c, l: L.map((g) => g.i), r: al() }; dit(L.length + (L.length > 1 ? ' troupes marchent' : ' troupe marche') + ' sur ' + v.n + '.'); }
  function retourne(g) {
    const x = E.exp; if (x && !x.ok) { x.ok = 1; const v = E.v5.find((q) => q.n === x.v); x.g = x.r < x.c; v.att = 0; if (x.g) { v.soumis = 1; v.route = 1; v.rel = 30; E.gloire += 100 + v.f; E.dr += v.f * 5; dit(v.n + ' se soumet. Butin : ' + v.f * 5 + ' drachmes, puis un tribut chaque mois.', 2); } else { v.rel = Math.max(0, v.rel - 30); dit('Défaite devant ' + v.n + '.', 1); } for (const w of E.v5) if (w !== v && !w.soumis) w.rel = Math.max(0, w.rel - 8); }
    delete g.ab; delete g.vers; const p = x ? (x.g ? .1 + (1 - x.c) * .45 : .5 + (1 - x.c) * .4) : 0; g.pv *= 1 - p; g.n = Math.max(1, Math.ceil(g.pv / (g.pm / TR[g.k].s) - 1e-6)); const b = casernes()[0]; if (b) [g.x, g.y] = sortie(b); if (x && nosTroupes().every((q) => !q.ab)) E.exp = null;
  }

  /* ---------- pas de temps ---------- */
  function tic() { if (E.fini) return; E.t++; produit(); guerre(); feux(); if (E.t % MOIS === 0) mois(); if (sale) services(); }
  function etat(b) { /* ce qui ne va pas, en clair */
    const q = B[b.k], L = []; if (b.feu) L.push('Le bâtiment brûle'); if (b.off) L.push('Fermé'); else if (!b.rt && q.o + (b.k === 'maison') && b.k !== 'mur') L.push('Pas de route contre lui'); else if (q.o && b.o < q.o && !(b.av >= 100)) L.push(b.o ? 'Ouvriers : ' + b.o + ' sur ' + q.o : 'Aucun ouvrier'); if (q.fait) { if (b.pl === 1) L.push('Dépôts pleins'); if (b.pl === 2) L.push('Aucun dépôt au bout de la route'); if (b.att && q.prend) L.push('Manque : ' + BIENS[q.prend][0].toLowerCase()); } if (b.k === 'caserne' && b.fo) L.push('Forme des ' + TR[b.fo.k].n.toLowerCase()); return L; }
  const date = () => MOISN[E.m % 12] + ', an ' + (1 + Math.floor(E.m / 12));
  return { N, MOIS, B, BIENS, DIEUX, CHOIXDIEUX, AGES, NIV, CAP, TR, DIF, VILLES, get E() { return E; }, set E(v) { E = v; }, get T() { return T; }, get deg() { return deg; }, get occ() { return occ; }, get cov() { return cov; }, get dernier() { return dernier; }, ix, dans, carte, neuve, charge, sauve, prepare, en, parId, libre, prix, ouvert, peut, pose, bati, annule, demolit, trace, fertile, services, nappe, portee, autour, manque, actif, etat, rendement, capacite, ajoute, emploi, prixColonie, colonie, envoi, coutRoute, ouvreRoute, cadeau, prixFete, fete, miraclePret, miracle, colere, conditions, choixDieux, pretAge, passeAge, annonce, debarque, recrute, places, casernes, nosTroupes, ordre, chances, expedition, tic, mois, date, dit, aug, acheve, aDieu, pvMax, passe, des, al, force, blesse, compte };
})();
if (typeof module !== 'undefined') module.exports = Regles;
