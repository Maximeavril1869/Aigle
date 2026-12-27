"""Icône : l'aigle posé sur sa colonne, devant le soleil."""
import os
from playwright.sync_api import sync_playwright
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../icons'); os.makedirs(D, exist_ok=True)
import math
def aile(g):
    s = ''
    for i in range(8):      # rémiges en éventail
        a = math.radians(-38+i*17); L = 172-i*13; x0, y0 = 256+g*30, 214+i*5; x1, y1 = x0+g*L*math.cos(a), y0+L*math.sin(a); nx, ny = -math.sin(a)*g*13, math.cos(a)*13
        s += f'<path d="M{x0} {y0} Q{(x0+x1)/2-nx*1.3} {(y0+y1)/2-ny*1.3} {x1} {y1} Q{(x0+x1)/2+nx*1.9} {(y0+y1)/2+ny*1.9} {x0} {y0+20}z"/>'
    return s + f'<ellipse cx="{256+g*56}" cy="226" rx="52" ry="34" transform="rotate({g*-24} {256+g*56} 226)"/>'
A = '<g fill="#10222f">' + aile(1) + aile(-1) + '<path d="M256 176c30 0 40 30 38 62-2 40-18 72-38 92-20-20-36-52-38-92-2-32 8-62 38-62z"/><path d="M232 306l-20 46 44-14 44 14-20-46z"/></g><path d="M236 192c-4-34 8-56 32-56 18 0 30 10 32 26l-14 4c4 18-4 28-10 34z" fill="#fbf3df"/><path d="M292 154c18-2 28 8 24 26-6-8-14-12-26-12z" fill="#e8a03c"/><circle cx="280" cy="156" r="4.500" fill="#10222f"/><g fill="#efe4c8"><rect x="192" y="350" width="128" height="22" rx="4"/><path d="M210 372h92l-11 26h-70z"/><path d="M220 398h72v114h-72z"/></g><g stroke="#b8a888" stroke-width="5"><path d="M235 400v112M249 400v112M263 400v112M277 400v112"/></g>'
S = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d2a40"/><stop offset=".62" stop-color="#2a7a98"/><stop offset="1" stop-color="#7ac8d8"/></linearGradient></defs><rect width="512" height="512" fill="url(#f)"/><circle cx="256" cy="230" r="196" fill="#f0c468"/>{A}</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for n, s in (('icon-512', 512), ('icon-192', 192), ('apple-touch-icon', 180)): c = b.new_page(viewport={'width': s, 'height': s}); c.set_content(f'<style>body{{margin:0}}svg{{width:{s}px;height:{s}px;display:block}}</style>{S}'); c.screenshot(path=f'{D}/{n}.png')
