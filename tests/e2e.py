"""Joue au doigt dans Chrome : première mission, puis une cité avancée. python3 tests/e2e.py [dossier des captures] [formats…]"""
from playwright.sync_api import sync_playwright
import subprocess, time, sys, os, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; os.makedirs(OUT, exist_ok=True)
S = subprocess.Popen(['python3', '-m', 'http.server', '8133', '--directory', R], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
AV = subprocess.check_output(['node', R + '/tests/partie.js', '15']).decode()
TAILLES = {'ipad': (1194, 834, 2), 'ipadp': (834, 1194, 2), 'iphone': (393, 852, 3), 'iphonel': (852, 393, 3)}
def joue(b, nom, w, h, d):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=d, has_touch=True, service_workers='block'); g = c.new_page(); er = []; g.set_default_timeout(9000); g.add_init_script('window.DPR=1'); g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None); ev = g.evaluate
    def shot(n):
        g.wait_for_timeout(300); g.screenshot(path=f'{OUT}/{nom}_{n}.jpg', type='jpeg', quality=82, scale='css')
        q = ev("(()=>{const r=[];if(document.documentElement.scrollWidth>innerWidth)r.push('page');for(const b of document.querySelectorAll('button,#stats,#fiche,.md,#outil,#panneau')){if(!b.offsetParent&&b.offsetWidth===0)continue;const z=b.getBoundingClientRect();if(!z.width||b.closest('.onglets'))continue;if(z.right>innerWidth+1||z.left<-1)r.push(b.textContent.slice(0,24));if(b.tagName==='BUTTON'&&b.scrollWidth>b.clientWidth+2)r.push('serré '+b.textContent.slice(0,24));}return r})()"); assert not q, (n, q)
    tap = lambda s: g.locator(s).first.tap()
    def carte(x, y): X = ev(f"Rendu.vers({x},{y}),new Promise(r=>setTimeout(()=>r(Rendu.ecran({x},{y})),900))"); return X
    def libre(): 
        for _ in range(8):
            if not g.locator('#modale:visible').count() or g.locator('[data-a=suivante]').count(): return
            for s in ('[data-a=augure]', '[data-a=choix]:not([disabled])', '[data-a=okM]'):
                if g.locator('#modale ' + s).count(): tap('#modale ' + s); g.wait_for_timeout(120); break
    def bati(k):
        o = ev(f"Regles.B['{k}'].g"); tap('#bas [data-k=batir]'); tap(f'#panneau [data-a=onglet][data-k={o}]'); tap(f'#panneau [data-a=outil][data-k={k}]'); g.wait_for_timeout(80); assert not ev('App.fant.ko'), (k, ev('App.fant')); n = ev('Regles.E.b.length'); tap('[data-a=pose]'); assert ev('Regles.E.b.length') == n + 1, k; 
        if g.locator('[data-a=lache]:visible').count(): tap('[data-a=lache]')
    g.goto('http://localhost:8133/'); g.wait_for_selector('.tt h1'); g.wait_for_timeout(1200); shot('titre'); tap('[data-t=missions]'); shot('missions'); tap('[data-k=m1]'); g.wait_for_timeout(300); shot('briefing'); tap('[data-a=okM]')
    # route au doigt
    tap('#bas [data-k=batir]'); shot('batir'); tap('#panneau [data-k=route]'); f = ev('[Regles.E.b[0].x,Regles.E.b[0].y]'); a = carte(f[0] + 3, f[1] + 3); p = ev(f"Rendu.ecran({f[0]+3},{f[1]+10})"); n = ev('Regles.E.r.length')
    cl = c.new_cdp_session(g); T = lambda t, L: cl.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(L)]})
    T('touchStart', [a]); [T('touchMove', [[a[0] + (p[0]-a[0])*i/8, a[1] + (p[1]-a[1])*i/8]]) or g.wait_for_timeout(16) for i in range(1, 9)]; shot('tracer'); T('touchEnd', []); g.wait_for_timeout(80); assert ev('Regles.E.r.length') > n, 'le tracé ne fait pas de route'
    tap('[data-a=defait]'); assert ev('Regles.E.r.length') == n, 'défaire'; ev(f"Regles.bati('route',Regles.trace({f[0]+3},{f[1]+3},{f[0]+3},{f[1]+11}).concat(Regles.trace({f[0]-1},{f[1]+3},{f[0]-1},{f[1]+9})))"); tap('[data-a=lache]')
    # pincement et glissement
    z = ev('Rendu.zoom'); m = [w/2, h/2]; T('touchStart', [[m[0]-30, m[1]], [m[0]+30, m[1]]]); T('touchMove', [[m[0]-50, m[1]], [m[0]+50, m[1]]]); T('touchEnd', []); assert ev('Rendu.zoom') > z * 1.3, 'pincement'; ev(f'Rendu.zoom={z}'); assert ev('visualViewport.scale') == 1
    # bâtiment glissé au doigt, loin du doigt, sans bouger la carte ; puis défilement au bord
    tap('#bas [data-k=batir]'); tap('#panneau [data-a=onglet][data-k=cite]'); tap('#panneau [data-a=outil][data-k=agora]'); g.wait_for_timeout(100); a0 = ev('[App.fant.x,App.fant.y]'); e0 = ev('Rendu.ecran(10,10)'); zz = ev('Rendu.zoom'); q = [w*.5, h*.5]
    T('touchStart', [q]); [T('touchMove', [[q[0] + 64*zz*i/6, q[1] + 32*zz*i/6]]) or g.wait_for_timeout(16) for i in range(1, 7)]; g.wait_for_timeout(50); assert ev('[App.fant.x,App.fant.y]') == [a0[0]+2, a0[1]], ('glisser', a0, ev('App.fant')); assert ev('Rendu.ecran(10,10)') == e0, 'la carte a bougé'; shot('glisser')
    n = ev('Regles.E.b.length'); T('touchEnd', []); g.wait_for_timeout(60); assert ev('Regles.E.b.length') == n and ev('[App.fant.x,App.fant.y]') == [a0[0]+2, a0[1]], 'relâcher'
    T('touchStart', [q]); [T('touchMove', [[q[0] + w*.48*i/6, q[1]]]) or g.wait_for_timeout(16) for i in range(1, 7)]; g.wait_for_timeout(700); T('touchEnd', []); assert ev('Rendu.ecran(10,10)')[0] < e0[0] - 40, 'défilement'; tap('[data-a=lache]'); ev('Rendu.centre(Regles.E.b[0].x+1,Regles.E.b[0].y+1)')
    for k in ('maison', 'maison', 'maison', 'maison', 'fontaine', 'agora', 'maison', 'maison', 'ferme', 'veille', 'autel', 'ferme'): bati(k)
    shot('hameau'); q = ev("(()=>{const b=Regles.E.b.find(b=>b.k==='maison');return [b.x+.5,b.y+.5]})()"); X = carte(*q); g.touchscreen.tap(X[0], X[1] - 8); g.wait_for_timeout(150); assert g.locator('#fiche:visible').count(), 'fiche maison'; shot('fiche'); tap('#fiche [data-a=fermeFiche]')
    ev('window.VITESSE=12')
    for i in range(240):
        g.wait_for_timeout(120)
        if g.locator('[data-a=suivante]').count(): break
        libre()
        if i % 40 == 39: ev("Regles.E.pop<100&&Regles.E.dr>200&&(()=>{App.prend('maison');App.confirme();App.lache()})()")
    ev('window.VITESSE=1'); assert g.locator('[data-a=suivante]').count(), 'mission 1 non finie ' + str(ev('[App.outil,Regles.E.r.length,document.getElementById("but").innerText,Regles.E.m,Regles.E.pop,Regles.E.dr,Regles.E.b.map(b=>b.k+b.n).join()]')); shot('gagne'); tap('[data-a=suivante]'); assert ev("!document.querySelector('[data-k=m2]').disabled"); an = ev('Regles.E.m')
    # cité avancée
    ev("s=>{localStorage.setItem('aigle:v1:p:essai',s);localStorage.setItem('aigle:v1:index',JSON.stringify([{id:'essai',nom:'Essai',t:'essai'}]))}", AV); g.reload(); g.wait_for_timeout(1500); assert g.locator('[data-t=reprend]').count(), ev("document.body.innerText.slice(0,150)+localStorage.getItem('aigle:v1:index')+App.enJeu") + str(er); g.wait_for_timeout(500); shot('titre2'); tap('[data-t=reprend]'); g.wait_for_timeout(400); libre(); ev('App.arret=true'); g.wait_for_timeout(800); shot('cite')
    for k in ('cite', 'dieux', 'guerre', 'monde', 'vues', 'menu'): tap(f'#bas [data-k={k}]'); shot('p_' + k); tap('#panneau .tete [data-a=ferme]')
    tap('#bas [data-k=batir]')
    for k in ('terre', 'metier', 'dieux', 'guerre', 'merveille'): tap(f'#panneau [data-k={k}]'); shot('b_' + k)
    tap('#panneau .tete [data-a=ferme]'); tap('#bas [data-k=vues]'); tap('#panneau [data-k=agora]'); 
    if g.locator('#panneau .tete:visible').count(): tap('#panneau .tete [data-a=ferme]')
    shot('vue'); ev('Rendu.vue=null')
    # dialogues
    libre(); ev("Regles.E.file=[{k:'augure'}];App.arret=false"); g.wait_for_selector('#modale .cartes'); shot('augure'); tap('[data-a=augure]'); ids = ev("Donnees.EVENEMENTS.map(e=>e.id)")
    ev("Regles.E.vus=[];Regles.E.file=[{k:'evenement'}]"); g.wait_for_selector('#modale .liste'); shot('evenement'); tap('#modale [data-a=choix]:not([disabled])'); libre()
    # combat : débarquement, ordre au doigt, colonie et expédition
    ev("Regles.E.dr=9000;Regles.E.ageMax=3;Regles.E.exp=null;for(const v of Regles.E.v5)v.soumis=0;while(Regles.nosTroupes().length<3){const b=Regles.casernes()[0];Regles.E.gr.push({i:Regles.E.ng++,c:0,k:['hoplite','archer','cavalier'][Regles.E.ng%3],x:b?b.x-1:20,y:b?b.y-1:20,n:6,pv:72,pm:72,d:0})}")
    tap('#bas [data-k=monde]'); 
    if g.locator('[data-a=colonie]:not([disabled])').count(): tap('[data-a=colonie]'); shot('colonie'); tap('[data-a=colo]'); assert ev('Regles.E.col.length') >= 1
    tap('[data-a=attaque]:not([disabled])'); tap('[data-a=exp]'); shot('expedition'); tap('#modale [data-a=okM]'); tap('#panneau .tete [data-a=ferme]')
    tap('#bas [data-k=guerre]'); tap('[data-a=troupe]'); g.wait_for_timeout(700); shot('troupe'); g.touchscreen.tap(w * .6, h * .45); g.wait_for_timeout(100); assert ev('!!Rendu.sel&&!Rendu.sel.c'), 'troupe'; tap('#fiche [data-a=fermeFiche]')
    ev("Regles.debarque({k:'pirate',n:24,mer:1})"); g.wait_for_timeout(1500); shot('assaut'); ev("(()=>{const f=Regles.E.gr.find(g=>g.c);Regles.nosTroupes().forEach(g=>Regles.ordre(g,f.x,f.y))})();window.VITESSE=6")
    for _ in range(200):
        g.wait_for_timeout(60); libre()
        if ev("Regles.E.gr.some(g=>g.c&&g.fr>=Regles.E.t-3)"): break
    ev("window.VITESSE=1;(()=>{const f=Regles.E.gr.find(g=>g.c&&g.fr>=Regles.E.t-9);if(f)Rendu.vers(f.x,f.y)})()"); g.wait_for_timeout(900); shot('bataille'); ev('window.VITESSE=12')
    for _ in range(400):
        g.wait_for_timeout(60); libre()
        if not ev("Regles.E.gr.some(g=>g.c)"): break
    assert not ev("Regles.E.gr.some(g=>g.c)"), 'combat sans fin'
    ev("window.VITESSE=1;Regles.E.b.find(b=>b.k==='maison').feu=1;for(const k in Regles.E.dieux)Regles.E.dieux[k]={f:90,cd:0};for(const k of ['minotaure','cyclope','hydre'])Regles.debarque({k,n:1,mer:0})"); g.wait_for_timeout(700); ev("Regles.miracle('zeus')"); g.wait_for_timeout(260); g.screenshot(path=f'{OUT}/{nom}_monstre.jpg', type='jpeg', quality=82, scale='css'); g.wait_for_timeout(500); libre()
    t = ev('App.sauve(),[Regles.E.m,Regles.E.pop,Regles.E.b.length]'); g.reload(); g.wait_for_selector('[data-t=reprend]'); tap('[data-t=reprend]'); g.wait_for_timeout(200); q = ev('[Regles.E.m,Regles.E.pop,Regles.E.b.length]'); assert abs(q[0]-t[0]) < 2 and abs(q[1]-t[1]) < 60 and abs(q[2]-t[2]) < 6, ('sauvegarde', t, q)
    print(nom, 'terminé, mission 1 en', an, 'mois, erreurs :', er); c.close(); return not er
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ok = all([joue(b, n, *t) for n, t in TAILLES.items() if len(sys.argv) < 3 or n in sys.argv[2:]]); sys.exit(0 if ok else 1)
finally: S.kill()
