"""Draws the DUBURI IVC picture: python3 tools/modem.py  ->  assets/projects/duburi-ivc.svg

TONES is what the modem's own encoder (pc/amcore.js in DUBURI_IVC) gives for the text "HI": 10 wake-up tones, then 54 with the letters.
"""
import os
from text import MONOB, num as r

TONES = [0, 14, 6, 22, 9, 17, 4, 21, 5, 11, 6, 7, 20, 3, 10, 11, 18, 1, 14, 9, 4, 11, 6, 1, 20, 9, 16, 17, 6, 1, 2, 3, 22, 5, 6, 13, 20, 9, 4, 23, 12, 1, 14, 15, 4, 11, 12, 7, 2, 9, 10, 23, 6, 13, 20, 3, 16, 11, 6, 7, 2, 9, 22, 5]
T=TONES; W,H=640,400; X0,X1,Y0,Y1=40,600,150,360; n=len(T); cw=(X1-X0)/n; rh=(Y1-Y0)/24; D=6.4; dt=4.4/n
M=MONOB; big=64
cell=lambda i,k:f'<rect x="{r(X0+i*cw+.2)}" y="{r(Y1-(k+1)*rh+.3)}" width="{r(cw-.4)}" height="{r(rh-.3)}" rx="2.6"/>'
wake="".join(cell(i,k) for i,k in enumerate(T[:10])); data="".join(cell(i+10,k) for i,k in enumerate(T[10:]))
q=lambda *t:";".join(r(x/D,4) for x in t); SW=4.4
grow=f'<clipPath id="k"><rect x="{X0-3}" y="0" width="0" height="{H}"><animate attributeName="width" dur="{D}s" repeatCount="indefinite" keyTimes="0;{q(SW)};1" values="3;{X1-X0+3};{X1-X0+3}"/></rect></clipPath>'
rows=''.join(f'M{X0} {r(Y1-k*rh)}H{X1}' for k in range(0,25,4))
adv=M.width('M',big)
rays=''.join(f'<path d="M{x} 0h{w}l{-62-w*.4} 330h{-w*1.5}z" fill="url(#ry)" opacity="{o}"/>' for x,w,o in((100,20,.10),(170,34,.13),(330,16,.09),(400,44,.11),(560,26,.10)))
arcs=''.join(f'<path class="a a{i}" d="M{r(300+i*20-6)} {r(82-12-i*9)}a{r(26+i*16)} {r(26+i*16)} 0 0 1 0 {r(24+i*18)}"/>' for i in range(4))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="The word HI sent as 64 tones and read back on the other side"><title>HI as sound</title><style>.c{{fill:#a8f1ff}}.p{{fill:#ffb547}}.lit{{animation:lt {D}s linear infinite}}@keyframes lt{{0%,94%{{opacity:1}}99%,100%{{opacity:0}}}}.h{{animation:ph {D}s linear infinite}}@keyframes ph{{0%{{transform:translateX(0);opacity:.9}}{r(4.4/D*100,2)}%{{transform:translateX({X1-X0}px);opacity:.9}}{r(4.4/D*100+.5,2)}%,99%{{transform:translateX({X1-X0}px);opacity:0}}100%{{transform:translateX(0);opacity:0}}}}.o{{opacity:0;animation:ot {D}s linear infinite}}@keyframes ot{{0%,{r(4.5/D*100,2)}%{{opacity:0}}{r(4.6/D*100,2)}%,97%{{opacity:1}}100%{{opacity:0}}}}.a{{fill:none;stroke:#dff9ff;stroke-width:5;stroke-linecap:round;opacity:.15;animation:ar 1.6s linear infinite}}.a1{{animation-delay:.2s}}.a2{{animation-delay:.4s}}.a3{{animation-delay:.6s}}@keyframes ar{{0%{{opacity:.95}}60%,100%{{opacity:.15}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.o,.a,.dim{{opacity:1}}.h,.lit{{display:none}}}}</style><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2fa0b7"/><stop offset=".45" stop-color="#176c83"/><stop offset="1" stop-color="#083a4d"/></linearGradient><linearGradient id="ry" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8fdff"/><stop offset="1" stop-color="#e8fdff" stop-opacity="0"/></linearGradient><clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath>{grow}</defs><g clip-path="url(#f)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{rays}<rect x="{X0-14}" y="{Y0-10}" width="{X1-X0+28}" height="{Y1-Y0+22}" rx="12" fill="#04222e" fill-opacity=".62"/><path d="{rows}" stroke="#c9f3fa" stroke-opacity=".13"/><g class="dim" opacity=".2"><g class="p">{wake}</g><g class="c">{data}</g></g><g clip-path="url(#k)"><g class="lit"><g class="p">{wake}</g><g class="c">{data}</g></g></g><rect class="h" x="{X0-1.5}" y="{Y0-4}" width="3" height="{Y1-Y0+10}" fill="#fff"/><path d="{M.path("HI",X0,104,big)}" fill="#fff"/>{arcs}<g class="o"><path d="{M.path("HI",X1,104,big,anchor="end")}" fill="#ffb547"/></g></g></svg>'''
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','projects','duburi-ivc.svg'),'w').write(svg); print(len(svg))
