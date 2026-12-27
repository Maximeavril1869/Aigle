/* Aigle : augures, événements, missions. Les fonctions reçoivent R (Regles) et E (la partie). */
var Donnees = (function () {
  'use strict';
  /* cartes permanentes : n nom, d effet, m nombre maximal, si condition */
  const AUGURES = {
    charrue: { n: 'Soc d’airain', d: 'Champs, oliveraies, bergeries : +15 %', m: 4 },
    filets: { n: 'Filets serrés', d: 'Pêcheries : +25 %', m: 2 },
    outils: { n: 'Main de Dédale', d: 'Ateliers : +20 %', m: 3, a: 1 },
    pics: { n: 'Pics trempés', d: 'Carrières et mines : +30 %', m: 3, a: 1 },
    jarres: { n: 'Jarres profondes', d: 'Greniers et entrepôts : +50 % de place', m: 3 },
    frugal: { n: 'Table frugale', d: 'La cité mange 10 % de moins', m: 3 },
    sandales: { n: 'Sandales ailées', d: 'Tous les services portent 20 % plus loin', m: 3 },
    labeur: { n: 'Levés avant l’aube', d: '5 habitants de plus sur 100 au travail', m: 3 },
    cadastre: { n: 'Cadastre', d: 'Impôts : +15 %', m: 4 },
    macons: { n: 'Maçons durables', d: 'Entretien : −15 %', m: 3 },
    balances: { n: 'Balances justes', d: 'Ventes : +15 %', m: 3, a: 1 },
    voiles: { n: 'Grandes voiles', d: 'Navires : +25 % de charge', m: 3, a: 1 },
    renom: { n: 'Bonne renommée', d: 'Les familles arrivent 30 % plus vite', m: 2 },
    jeux: { n: 'Fêtes de quartier', d: 'Humeur : +4', m: 3 },
    encens: { n: 'Encens de Saba', d: 'Faveur de tous les dieux : +8', m: 3 },
    piete: { n: 'Architectes pieux', d: 'Temples, autels et lieux de culture : −25 %', m: 1 },
    oracle: { n: 'Oracle complaisant', d: 'Un miracle coûte 25 % de faveur en moins', m: 2, a: 1 },
    seaux: { n: 'Chaîne de seaux', d: 'Feux : −40 %', m: 2 },
    murs: { n: 'Pierre facile', d: 'Remparts à moitié prix', m: 1, a: 1 },
    lances: { n: 'Longues lances', d: 'Troupes +15 %, tours +30 %', m: 4, a: 1 },
    cuirasses: { n: 'Cuirasses doublées', d: 'Nouvelles troupes : +20 % de vie', m: 3, a: 1 },
    tambours: { n: 'Tambours', d: 'Formation des troupes : +50 %', m: 2, a: 1 },
    tentes: { n: 'Tentes au bord du fleuve', d: 'Une troupe de plus, sans caserne en plus', m: 3, a: 1 },
    grues: { n: 'Grues à contrepoids', d: 'Merveilles : +30 % de vitesse', m: 2, a: 2 },
    athletes: { n: 'Athlètes nés', d: 'Aux Jeux d’Olympie, nette avance', m: 2, a: 3 },
    tresor: { n: 'Coffre oublié', d: '600 drachmes, tout de suite', m: 9, eff: (R, E) => { E.dr += 600; } },
    chars: { n: 'Convoi de Délos', d: 'Vivres et entrepôts à moitié pleins, tout de suite', m: 9, eff: (R, E) => { for (const g of ['vivres', 'bois', 'marbre', 'huile', 'etoffe']) E.st[g] = Math.max(E.st[g], R.capacite(g) / 2); } }
  };
  function tireAugures(R, E) { const L = Object.keys(AUGURES).filter((k) => { const a = AUGURES[k]; return (E.aug[k] || 0) < a.m && (a.a || 0) <= E.age; }), n = R.acheve('w_biblio') ? 4 : 3, r = []; while (r.length < n && L.length) r.push(L.splice(Math.floor(R.al() * L.length), 1)[0]); return r; }
  function prendAugure(R, E, k) { E.aug[k] = (E.aug[k] || 0) + 1; E.gloire += 20; if (AUGURES[k].eff) AUGURES[k].eff(R, E); R.services(); }

  /* événements : q qui parle, t texte, c choix [libellé, effet affiché, fonction, condition] */
  const dr = (n) => (R, E) => { E.dr += n; }, hum = (E, n) => { E.hum = Math.max(0, Math.min(100, E.hum + n)); }, dieu = (E, n) => { for (const k in E.dieux) E.dieux[k].f = Math.max(0, Math.min(100, E.dieux[k].f + n)); };
  const proche = (E) => E.v5.filter((v) => !v.soumis).sort((a, b) => b.rel - a.rel)[0] || E.v5[0];
  const EVENEMENTS = [
    { id: 'refugies', q: 'Des réfugiés', t: () => 'Une centaine de personnes campe devant la cité. Leur ville a brûlé. Ils ont des bras, et très faim.', c: [['Ouvrir les portes', '−60 vivres, des familles s’installent', (R, E) => { E.st.vivres = Math.max(0, E.st.vivres - 60); E.liesse = Math.max(E.liesse, 3); hum(E, 4); }, (R, E) => E.st.vivres >= 60], ['Leur donner du pain et indiquer la route', '−25 vivres', (R, E) => { E.st.vivres = Math.max(0, E.st.vivres - 25); }], ['Fermer les portes', 'Zeus protège les étrangers', (R, E) => { E.dieux.zeus.f = Math.max(0, E.dieux.zeus.f - 18); }]] },
    { id: 'philosophe', q: 'Un philosophe', t: () => 'Il vit dans une jarre sur l’agora et insulte les magistrats. La foule adore. Les magistrats, moins.', c: [['Le laisser parler', 'Humeur +7, impôts moins bien payés : −60 drachmes', (R, E) => { hum(E, 7); E.dr -= 60; }], ['Lui offrir une maison', 'Il refuse. −20 drachmes de jarre neuve, +15 gloire', (R, E) => { E.dr -= 20; E.gloire += 15; }], ['Le chasser', 'Humeur −8', (R, E) => hum(E, -8)]] },
    { id: 'marchand', q: 'Un marchand de Tyr', si: (R, E) => E.age >= 1, t: () => 'Son navire prend l’eau. Il vend sa cargaison au tiers du prix, et sourit beaucoup trop.', c: [['Acheter tout', '−220 drachmes, marbre et étoffe', (R, E) => { E.dr -= 220; if (R.al() < .25) R.dit('La cargaison était du sable peint.', 1); else { R.ajoute('marbre', 30); R.ajoute('etoffe', 25); R.dit('La cargaison valait trois fois son prix.', 2); } }, (R, E) => E.dr >= 220], ['Refuser', '', () => {}]] },
    { id: 'demande', q: 'Un messager', si: (R, E) => E.age >= 1, t: (R, E) => { const v = proche(E); return v.n + ' manque de vivres. Ils demandent quarante mesures, et promettent de s’en souvenir.'; }, c: [['Envoyer 40 vivres', 'Ils t’en seront reconnaissants', (R, E) => { E.st.vivres -= 40; const v = proche(E); v.rel = Math.min(100, v.rel + 22); E.gloire += 10; }, (R, E) => E.st.vivres >= 40], ['Les leur vendre très cher', '+160 drachmes, −40 vivres, ils s’en souviendront aussi', (R, E) => { E.st.vivres -= 40; E.dr += 160; const v = proche(E); v.rel = Math.max(0, v.rel - 14); }, (R, E) => E.st.vivres >= 40], ['Refuser', 'Relation −8', (R, E) => { const v = proche(E); v.rel = Math.max(0, v.rel - 8); }]] },
    { id: 'veau', q: 'La prêtresse', t: () => 'Un veau à deux têtes est né cette nuit. Le peuple attend de savoir si c’est bon signe.', c: [['« C’est un présage de grandeur »', 'Humeur +6, les dieux trouvent cela exagéré', (R, E) => { hum(E, 6); dieu(E, -5); }], ['« Il faut un sacrifice »', '−50 drachmes, faveur +9', (R, E) => { E.dr -= 50; dieu(E, 9); }, (R, E) => E.dr >= 50], ['« C’est un veau »', '+10 gloire chez les gens sensés', (R, E) => { E.gloire += 10; }]] },
    { id: 'greve', q: 'Les maçons', si: (R, E) => E.pop > 200, t: () => 'Ils ont posé leurs outils. Ils veulent un jour de repos de plus. Ils ont l’air très reposés.', c: [['Accorder le jour', 'Humeur +8, −120 drachmes', (R, E) => { hum(E, 8); E.dr -= 120; }], ['Refuser', 'Ateliers arrêtés trois mois', (R, E) => { E.cr.panne = 3; }], ['Leur promettre une statue', 'Il faudra la bâtir. Humeur +3', (R, E) => hum(E, 3)]] },
    { id: 'espion', q: 'Un inconnu capturé', si: (R, E) => E.age >= 1 && E.cpt.raids > 0, t: () => 'Il dessinait nos remparts. Il jure qu’il est peintre. Le dessin est assez laid pour que ce soit vrai.', c: [['Le renvoyer avec de faux plans', 'Prochaine attaque retardée d’un an', (R, E) => { E.px.raid += 12; }], ['L’engager comme peintre', '−40 drachmes, +20 gloire', (R, E) => { E.dr -= 40; E.gloire += 20; }], ['Le rendre contre rançon', '+150 drachmes', dr(150)]] },
    { id: 'poete', q: 'Une poétesse', si: (R, E) => E.age >= 1, t: () => 'Elle propose de chanter la cité dans toute la Grèce. Elle demande le gîte, le vin, et de n’être jamais interrompue.', c: [['L’accueillir', '−100 drachmes, +60 gloire', (R, E) => { E.dr -= 100; E.gloire += 60; }, (R, E) => E.dr >= 100], ['L’interrompre poliment', '', () => {}]] },
    { id: 'olivier', q: 'Un paysan', t: () => 'En creusant, il a trouvé une amphore scellée. Elle porte une gravure : « Ne pas ouvrir ». Tout le village veut l’ouvrir.', c: [['L’ouvrir', 'Nul ne sait', (R, E) => { const r = R.al(); if (r < .5) { E.dr += 200; R.dit('L’amphore contenait 200 drachmes d’argent.', 2); } else if (r < .75) { E.st.vivres = Math.min(R.capacite('vivres'), E.st.vivres + 60); R.dit('L’amphore contenait un miel si bon qu’on en vend partout. +60 vivres', 2); } else { E.dieux.zeus.f = Math.max(0, E.dieux.zeus.f - 15); R.dit('L’amphore contenait l’orage d’un autre. Zeus est vexé.', 1); } }], ['La porter à l’autel', 'Zeus +12', (R, E) => { E.dieux.zeus.f = Math.min(100, E.dieux.zeus.f + 12); }], ['La réenterrer', 'Humeur −3', (R, E) => hum(E, -3)]] },
    { id: 'sourcier', q: 'Un vieil homme', t: () => 'Il prétend sentir la pluie un an à l’avance. Il demande une chèvre.', c: [['Lui donner la chèvre', '−30 drachmes, la sécheresse cesse ou s’éloigne', (R, E) => { E.dr -= 30; delete E.cr.secheresse; }], ['Garder la chèvre', '', () => {}]] },
    { id: 'heritage', q: 'Le notaire', si: (R, E) => E.pop > 150, t: () => 'Une veuve sans enfants lègue sa fortune à la cité, à condition qu’on nourrisse ses onze chats jusqu’au bout.', c: [['Accepter', '+260 drachmes, −20 vivres', (R, E) => { E.dr += 260; E.st.vivres = Math.max(0, E.st.vivres - 20); }], ['Refuser au nom des souris', 'Humeur +2', (R, E) => hum(E, 2)]] },
    { id: 'defi', q: 'Un héraut', si: (R, E) => E.age >= 2, t: (R, E) => 'Le champion de ' + E.v5[0].n + ' se moque de nos lutteurs en public, avec des gestes.', c: [['Envoyer notre meilleur lutteur', 'Une chance sur deux : +50 gloire ou humeur −5', (R, E) => { if (R.al() < .5) { E.gloire += 50; hum(E, 6); R.dit('Notre lutteur a gagné. Il ne parle plus que de cela. +50 gloire', 2); } else { hum(E, -5); R.dit('Notre lutteur a perdu. Il dit que le soleil le gênait.', 1); } }], ['Répondre par des gestes', 'Humeur +3, relation −10', (R, E) => { hum(E, 3); E.v5[0].rel = Math.max(0, E.v5[0].rel - 10); }]] },
    { id: 'rats', q: 'Le gardien du grenier', si: (R, E) => E.st.vivres > 120, t: () => 'Des rats. Il en a compté quatre cents, puis ils ont commencé à le compter lui.', c: [['Acheter des belettes', '−70 drachmes', dr(-70)], ['Laisser faire', 'Un tiers des vivres perdu', (R, E) => { E.st.vivres *= .67; }]] },
    { id: 'usurier', q: 'Un prêteur', si: (R, E) => E.dr < 250, t: () => 'Il a su que la caisse était maigre avant toi. C’est son métier.', c: [['Emprunter 500 drachmes', '−650 dans deux ans', (R, E) => { E.dr += 500; (E.prets = E.prets || []).push([E.m + 24, 650]); }], ['Merci, non', '', () => {}]] },
    { id: 'aiglon', q: 'La prêtresse', si: (R, E) => E.m > 60, t: () => 'Un aiglon est tombé du nid sacré. Il est furieux, et très petit.', c: [['Le soigner', 'Zeus +16, +20 gloire', (R, E) => { E.dieux.zeus.f = Math.min(100, E.dieux.zeus.f + 16); E.gloire += 20; }], ['Laisser sa mère s’en charger', 'Elle s’en charge. +10 gloire', (R, E) => { E.gloire += 10; }]] }
  ];
  function tireEvenement(R, E) { E.vus = E.vus || []; let L = EVENEMENTS.filter((e) => (!e.si || e.si(R, E)) && !E.vus.includes(e.id)); if (!L.length) { E.vus = []; L = EVENEMENTS.filter((e) => !e.si || e.si(R, E)); } const e = L[Math.floor(R.al() * L.length)]; E.vus.push(e.id); if (E.vus.length > 9) E.vus.shift(); return e; }
  const parIdEv = (i) => EVENEMENTS.find((e) => e.id === i);

  /* ---------- missions ---------- */
  const nb = (E, n) => E.b.filter((b) => b.k === 'maison' && b.n >= n).length, a = (E, k) => E.b.some((b) => b.k.startsWith(k));
  const MISSIONS = [
    { id: 'm1', n: 'Le nid', o: { graine: 5, type: 'cote', dif: 0, ageMax: 0, dr: 1500 }, t: 'Zeus a lâché un aigle pour choisir l’endroit d’une cité. L’aigle s’est posé ici, sur une colline sans intérêt. On ne discute pas avec un aigle.', guide: 1,
      but: [['Tracer 10 cases de route', (E) => E.r.length >= 26, null, 'route'], ['Bâtir 4 maisons contre la route', (E) => E.b.filter((b) => b.k === 'maison').length >= 4, null, 'maison'], ['Amener l’eau : une fontaine', (E) => a(E, 'fontaine'), null, 'fontaine'], ['Un champ de blé sur la terre sombre', (E) => a(E, 'ferme') || a(E, 'pecherie'), null, 'ferme'], ['Une agora pour distribuer', (E) => a(E, 'agora'), null, 'agora'], ['Une tour de guet contre le feu', (E) => a(E, 'veille'), null, 'veille'], ['Un autel de Zeus', (E) => a(E, 'autel'), null, 'autel'], ['100 habitants', (E) => E.pop >= 100, (E) => E.pop + ' sur 100', 'maison'], ['5 maisons au rang « Maison »', (E) => nb(E, 3) >= 5]] },
    { id: 'm2', n: 'L’huile et la laine', o: { graine: 74, type: 'golfe', dif: 0, ageMax: 1, dr: 1600 }, t: 'Le golfe est riche, les voisins aussi. Autant qu’ils nous achètent quelque chose avant d’avoir l’idée de se servir.',
      but: [['Atteindre l’Âge archaïque', (E) => E.age >= 1], ['300 habitants', (E) => E.pop >= 300, (E) => E.pop + ' sur 300'], ['Vendre pour 800 drachmes', (E) => E.cpt.vente >= 800, (E) => Math.floor(E.cpt.vente) + ' sur 800'], ['4 maisons à cour', (E) => nb(E, 4) >= 4]] },
    { id: 'm3', n: 'Voiles noires', o: { graine: 111, type: 'cote', dif: 1, ageMax: 1, dr: 1900 }, avant: (R, E) => { E.px.raid = 30; }, t: 'La baie est belle. Des pirates le pensent aussi, et ils ont de l’avance sur nous.',
      but: [['Repousser 3 attaques', (E) => E.cpt.raids >= 3, (E) => E.cpt.raids + ' sur 3'], ['350 habitants', (E) => E.pop >= 350, (E) => E.pop + ' sur 350'], ['3 troupes sous les armes', (E) => E.gr.filter((g) => !g.c).length >= 3]] },
    { id: 'm4', n: 'La colère de Poséidon', o: { graine: 148, type: 'ile', dif: 1, ageMax: 2, dr: 1900 }, avant: (R, E) => { E.dieux.poseidon = { f: 4, cd: 0, cc: 14 }; E.impose = 'poseidon'; }, t: 'Les anciens habitants de l’île ont oublié Poséidon. Ils ne sont plus là pour en parler. À nous de le faire changer d’avis.',
      but: [['Poséidon à 70 de faveur', (E) => (E.dieux.poseidon || { f: 0 }).f >= 70, (E) => Math.floor((E.dieux.poseidon || { f: 0 }).f) + ' sur 70'], ['Atteindre l’Âge classique', (E) => E.age >= 2], ['450 habitants', (E) => E.pop >= 450, (E) => E.pop + ' sur 450']] },
    { id: 'm5', n: 'Le marbre des dieux', o: { graine: 185, type: 'cote', dif: 1, ageMax: 2, dr: 2200 }, avant: (R, E) => { E.px.monstre = 90; }, t: 'Un Grand Temple. Le plus grand. Les architectes ont pleuré en voyant les plans, puis en voyant le budget.',
      but: [['Achever le Grand Temple', (E) => E.b.some((b) => b.k === 'w_temple' && b.av >= 100), (E) => { const b = E.b.find((q) => q.k === 'w_temple'); return b ? b.av + ' %' : 'pas commencé'; }], ['600 habitants', (E) => E.pop >= 600, (E) => E.pop + ' sur 600'], ['Vaincre un monstre', (E) => E.cpt.monstres >= 1]] },
    { id: 'm6', n: 'L’aigle', o: { graine: 370, type: 'golfe', dif: 2, ageMax: 3, dr: 2200 }, t: 'Les autres cités ont chacune leur aigle, à ce qu’elles disent. Il serait temps de savoir lequel est le bon.',
      but: [['Atteindre l’Âge d’or', (E) => E.age >= 3], ['Soumettre 2 cités', (E) => E.v5.filter((v) => v.soumis).length >= 2, (E) => E.v5.filter((v) => v.soumis).length + ' sur 2'], ['3 palais', (E) => nb(E, 6) >= 3], ['1 000 habitants', (E) => E.pop >= 1000, (E) => E.pop + ' sur 1000']] }
  ];
  const mission = (i) => MISSIONS.find((m) => m.id === i);
  const RANGS = [[0, 'Campement'], [150, 'Bourgade'], [500, 'Cité'], [1100, 'Grande cité'], [2000, 'Cité illustre'], [3500, 'Merveille de la Grèce'], [6000, 'Nombril du monde'], [10000, 'Cité éternelle']];
  const rang = (g) => RANGS.filter((r) => g >= r[0]).pop(), rangSuivant = (g) => RANGS.find((r) => g < r[0]);
  return { AUGURES, tireAugures, prendAugure, EVENEMENTS, tireEvenement, parIdEv, MISSIONS, mission, rang, rangSuivant };
})();
if (typeof module !== 'undefined') module.exports = Donnees;
