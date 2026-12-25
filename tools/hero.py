"""Draws the banner: python3 tools/hero.py  ->  assets/hero.svg and assets/hero-mobile.svg

The vehicle is Duburi 4.5, taken from the 3D model in the Life as Duburi game and flattened to vector shapes
(vehicle.json). Everything moves with CSS and SMIL inside the SVG, so it plays in a README. Needs numpy and scipy.
"""
import json, math, os, random
import numpy as np
from scipy.spatial import Voronoi
from text import NAME, SUB, MONO, MONOB, num as r

# ---- the words on the banner -------------------------------------------------------------------
WHO = "Jarif Alam"
LINES = ["PCBs for underwater robots", "An ROV simulator in the browser", "Text through water, as sound", "Games without a game engine"]
SUBTITLE = "BRACU Duburi, BRAC University"
ABOUT = "Jarif Alam. Electronics and software for underwater robots. BRACU Duburi, BRAC University."
# ------------------------------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
V = json.load(open(os.path.join(HERE, "vehicle.json")))

def typing(x,y,size,fill,caret):
    """each line is written letter by letter, held, then removed; SMIL so it runs inside an <img>"""
    adv=MONO.width('M',size); T=0; seg=[]
    for t in LINES:
        n=len(t); on=n*.052; hold=2.0; off=n*.02; seg.append((T,n,on,hold,off)); T+=on+hold+off+.35
    out=[]; cx=[(0,0)]
    for i,(t,(s,n,on,hold,off)) in enumerate(zip(LINES,seg)):
        ks=[(0,0)] if s>0 else []
        ks+=[(s+on*k/n,k) for k in range(n+1)]+[(s+on+hold+off*k/n,n-k) for k in range(1,n+1)]
        kt=';'.join(r(a/T,5) for a,_ in ks); vs=';'.join(r(k*adv) for _,k in ks)
        cx+=[(a,k) for a,k in ks if a>=s]
        out.append(f'<clipPath id="t{i}"><rect x="{r(x)}" y="{r(y-size)}" width="0" height="{r(size*1.4)}"><animate attributeName="width" dur="{r(T,2)}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vs}"/></rect></clipPath><path class="mv" clip-path="url(#t{i})" fill="{fill}" d="{MONO.path(t,x,y,size)}"/>')
    seen={}
    for a,k in cx: seen[r(a/T,5)]=k
    ks=sorted(seen.items(),key=lambda p:float(p[0]))
    out.append(f'<g class="mv"><rect x="{r(x+3)}" y="{r(y-size*.8)}" width="{r(size*.11+1)}" height="{r(size*1.02)}" fill="{caret}"><animateTransform attributeName="transform" type="translate" dur="{r(T,2)}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{";".join(k for k,_ in ks)}" values="{";".join(r(v*adv) for _,v in ks)}"/></rect></g>')
    out.append(f'<path class="st" fill="{fill}" d="{MONO.path(LINES[0],x,y,size)}"/>')
    return ''.join(out)

def caustics(seed,proj,nx,nz,X,Z):
    """a net of light on the pool floor: smoothed Voronoi cells, put into the floor's perspective"""
    rg=np.random.default_rng(seed); gx,gz=np.meshgrid(np.arange(-1,nx+1),np.arange(-1,nz+1)); p=np.stack([gx.ravel()+rg.uniform(-.42,.42,gx.size),gz.ravel()+rg.uniform(-.42,.42,gx.size)],1)
    v=Voronoi(p); rows={0:[],1:[],2:[]}
    for reg in v.regions:
        if len(reg)<4 or -1 in reg: continue
        q=v.vertices[reg]; c=q.mean(0)
        if not(-.5<c[0]<nx-.5 and -.4<c[1]<nz-.6): continue
        q=c+(q-c)*.93
        s=np.array([proj(X[0]+(X[1]-X[0])*(a+.5)/nx,Z[0]+(Z[1]-Z[0])*(b+.5)/nz) for a,b in q]); d=(c[1]+.5)/nz; m=(s+np.roll(s,-1,0))/2
        if s[:,0].max()<-40 or s[:,0].min()>1340: continue
        rows[min(2,int(d*3))].append(f'M{r(m[-1][0])} {r(m[-1][1])}'+''.join(f'Q{r(a[0])} {r(a[1])} {r(b[0])} {r(b[1])}' for a,b in zip(s,m))+'z')
    return ''.join(f'<path stroke-width="{w}" opacity="{(1,.75,.45)[k]}" d="{"".join(rows[k])}"/>' for k,w in((0,2.1),(1,1.3),(2,.7)))

def wave(W,y,amp,per,phase=0,step=20):
    pts=[(x,y+amp*math.sin(2*math.pi*(x/per+phase))+amp*.45*math.sin(4*math.pi*(x/per)+1.3+phase*7)) for x in np.arange(0,W+per+step,step)]
    d=f'M{r(pts[0][0])} {r(pts[0][1])}'
    for i in range(1,len(pts)):
        a,b=pts[i-1],pts[i]; mx=(a[0]+b[0])/2; d+=f'Q{r(a[0])} {r(a[1])} {r(mx)} {r((a[1]+b[1])/2)}' if i>1 else f'L{r(mx)} {r((a[1]+b[1])/2)}'
    return d,pts

def vehicle(x,y,s,bob):
    P=V['prec']; pr=[]
    for p in V['props']:
        a=p['m']; blades=''.join(f'<g transform="rotate({k*120})"><path d="M.42 -.10C.6 -.34 .86 -.36 .97 -.2C1 -.02 .98 .12 .94 .24C.78 .2 .58 .16 .42 .14z" fill="#1590ce"/><path d="M.42 -.10C.6 -.34 .86 -.36 .97 -.2C.8 -.24 .62 -.16 .42 0z" fill="#6fd0f6"/></g>' for k in range(3))
        pr.append(f'<clipPath id="p{p["i"]}"><path transform="scale({1/P})" d="{p["clip"]}"/></clipPath><g clip-path="url(#p{p["i"]})"><g transform="matrix({" ".join(map(str,a))})"><circle r="1" fill="#2aa5dc" opacity=".16"/><g class="spin">{blades}</g></g></g>')
    A=V['anchors']; glint=f'<path d="M{A["port"][0]-34} {A["port"][1]-30}q14 -40 44 -44q-26 18 -32 60z" fill="#e9fbff" opacity=".26"/><path d="M{A["window"][0]-70} {A["window"][1]+10}q60 -22 150 -14q-70 4 -118 22z" fill="#e9fbff" opacity=".22"/>'
    return f'<g transform="translate({x} {y}) scale({s})"><g class="bob"><g transform="scale({1/P})" stroke-linejoin="round">{V["paths"]}</g>{"".join(pr)}{glint}<circle class="blink" cx="{A["lens"][0]+2}" cy="{A["lens"][1]-4}" r="5" fill="#fff"/></g></g>'

def depth(x,y0,ppm,fs,maxd,side,mk,T,A,lab0=.5):
    """the depth scale from his simulator's HUD; the reading follows the vehicle"""
    o=[]; n=int(round(maxd*10))
    for i in range(1,n+1):
        y=y0+i*ppm/10; L=20 if i%5==0 else 10
        o.append(f'M{r(x)} {r(y)}h{-L*side}')
    t=''.join(MONO.path(f'{i/10:.1f}',x-28*side,y0+i*ppm/10+fs*.35,fs,anchor='end' if side>0 else 'start') for i in range(5,n+1,5) if abs(i/10-mk)>.16 and i/10>=lab0)
    g=f'<g><path d="{"".join(o)}" stroke="#dff7fb" stroke-width="2" fill="none" opacity=".75"/><path d="{t}" fill="#dff7fb" opacity=".85"/>'
    y=y0+mk*ppm; bw,bh=fs*3.5,fs*1.75; bx=x-24-bw
    N=24; vals=[mk+A/ppm*math.sin(2*math.pi*k/N) for k in range(N+1)]; txt=['%.2f'%v for v in vals]; rd=''
    for u in sorted(set(txt)):
        ks=[k/N for k in range(N+1)]; vs=['1' if a==u else '0' for a in txt]; rd+=f'<path class="mv" opacity="0" d="{MONOB.path(u,bx+bw/2,y+fs*.36,fs,anchor="middle")}"><animate attributeName="opacity" calcMode="discrete" dur="{T}s" repeatCount="indefinite" keyTimes="{";".join(r(k,4) for k in ks)}" values="{";".join(vs)}"/></path>'
    rd+=f'<path class="st" d="{MONOB.path("%.2f"%mk,bx+bw/2,y+fs*.36,fs,anchor="middle")}"/>'
    g+=f'<g class="mark"><rect x="{r(bx)}" y="{r(y-bh/2)}" width="{r(bw)}" height="{r(bh)}" rx="5" fill="#04202b" stroke="#ffb547" stroke-width="2.5"/><path d="M{r(x-4)} {r(y)}l-14 -8v16z" fill="#ffb547"/><g fill="#fff">{rd}</g></g></g>'
    return g

def bubbles(src,top,seed,n):
    rg=random.Random(seed); o=[]; css=[]
    for i in range(n):
        x,y=src[i%len(src)]; x+=rg.uniform(-16,16); y+=rg.uniform(-6,6); R=rg.choice([2.2,3,3.6,4.6,6,7.5]); T=rg.uniform(4.2,7.5)*(1.25-R*.05); dl=-rg.uniform(0,T); dx=rg.uniform(-26,26)
        o.append(f'<circle class="b" style="--d:{r(top-y)}px;--x:{r(dx)}px;animation-duration:{r(T,2)}s;animation-delay:{r(dl,2)}s" cx="{r(x)}" cy="{r(y)}" r="{R}"/>')
    return f'<g fill="#d9f7fc" fill-opacity=".14" stroke="#e6fbff" stroke-width="1.3" stroke-opacity=".75">{"".join(o)}</g>'

def scene(W,H,surf,hor,vp,name,nx,ny,nsize,ty,tsize,suby,subsize,vx,vy,vs,dx,dsize,mobile):
    T=7.2; A=7*(1.4 if mobile else 1); ppm=(H-26-surf)/2.1
    fh=H-hor
    def proj(X,Z): # floor plan -> screen: Z=0 near edge, 1 far edge
        k=1/(1+Z*3.4); return vp+(X-vp)*k*1.18+(0), H-(H-hor)*(1-k)/(1-1/4.4)
    lanes=''
    for i in range(-5,8):
        X=vp+(i-.5)*W*.21; w=W*.018; a,b=proj(X-w,-.02),proj(X+w,-.02); c,d=proj(X+w,1),proj(X-w,1); lanes+=f'M{r(a[0])} {r(a[1])}L{r(b[0])} {r(b[1])}L{r(c[0])} {r(c[1])}L{r(d[0])} {r(d[1])}z'
    tiles=''.join(f'M0 {r(proj(0,z)[1])}H{W}' for z in (0,.07,.15,.25,.37,.52,.7,.88))
    for i in range(-16,24): X=vp+i*W*.0525; a,b=proj(X,-.05),proj(X,1); tiles+=f'M{r(a[0])} {r(a[1])}L{r(b[0])} {r(b[1])}'
    wall=''.join(f'M0 {r(y)}H{W}' for y in np.arange(surf+34,hor-4,34))
    cs=[caustics(s,proj,11 if not mobile else 8,7,(-W*.35,W*1.3),(0,.9)) for s in (3,8,21)]
    w1,_=wave(W,surf,5,W/3); w2,_=wave(W,surf+9,6,W/2,.3)
    rays=''
    for i,(x,w,l,o) in enumerate([(.05,.030,.9,.12),(.13,.018,.7,.10),(.30,.024,.8,.10),(.47,.040,1.0,.14),(.555,.016,.75,.12),(.67,.028,.9,.14),(.80,.044,.98,.15),(.90,.018,.7,.11)]):
        x0=x*W; w0=w*W; y1=surf+(H-surf)*l; sk=-.16*(y1-surf); rays+=f'<path class="ray r{i%3}" style="--o:{o}" d="M{r(x0)} {surf-6}h{r(w0)}l{r(sk+w0*.9)} {r(y1-surf)}h{r(-w0*2.4)}zM{r(x0+w0*.22)} {surf-6}h{r(w0*.5)}l{r(sk+w0*.5)} {r(y1-surf)}h{r(-w0*1.3)}z" fill="url(#ray)" fill-rule="evenodd"/>'
    A0=V['anchors']; P=lambda x,y:(vx+x*vs,vy+y*vs)
    src=[P(65,270),P(395,150),P(631,360),P(922,260),P(180,330),P(812,320)]
    nm=NAME.path(name,nx,ny,nsize) if not isinstance(name,list) else ''.join(NAME.path(t,nx,ny+i*nsize*.86,nsize) for i,t in enumerate(name))
    sub=SUBTITLE
    bb=V['bbox']; shx=vx+(bb[0]+bb[2])/2*vs-10; shw=(bb[2]-bb[0])*vs*.36
    css=f'''.bob{{animation:bob {T}s linear infinite}}@keyframes bob{{{"".join(f"{r(k/24*100,2)}%{{transform:translateY({r(A/vs*math.sin(2*math.pi*k/24),2)}px) rotate({r(.55*math.sin(2*math.pi*(k/24-.2)),2)}deg)}}" for k in range(25))}}}
.bob{{transform-origin:500px 400px}}.mark{{animation:mk {T}s linear infinite}}@keyframes mk{{{"".join(f"{r(k/24*100,2)}%{{transform:translateY({r(A*math.sin(2*math.pi*k/24),2)}px)}}" for k in range(25))}}}
.spin{{animation:sp 1s linear infinite}}@keyframes sp{{to{{transform:rotate(360deg)}}}}
.b{{animation:up 6s linear infinite}}@keyframes up{{0%{{transform:translate(0,0);opacity:0}}8%{{opacity:.95}}50%{{transform:translate(var(--x),calc(var(--d)*.5))}}92%{{opacity:.8}}100%{{transform:translate(0,var(--d));opacity:0}}}}
.ray{{opacity:var(--o);animation:ry 7s ease-in-out infinite alternate}}.r1{{animation-duration:9.5s;animation-delay:-3s}}.r2{{animation-duration:12s;animation-delay:-7s}}@keyframes ry{{from{{opacity:calc(var(--o)*.35);transform:translateX(-14px)}}to{{opacity:var(--o);transform:translateX(16px)}}}}
.w1{{animation:w1 11s linear infinite}}@keyframes w1{{to{{transform:translateX({r(-W/3,2)}px)}}}}.w2{{animation:w2 17s linear infinite}}@keyframes w2{{from{{transform:translateX({r(-W/2,2)}px)}}to{{transform:translateX(0)}}}}
.c{{animation:ca 7.5s ease-in-out infinite}}.c1{{animation-delay:-2.5s}}.c2{{animation-delay:-5s}}@keyframes ca{{0%,100%{{opacity:0;transform:translateX(-7px)}}50%{{opacity:1;transform:translateX(7px)}}}}
.sh{{animation:sh {T}s ease-in-out infinite;transform-origin:{r(shx)}px {r(H-fh*.42)}px}}@keyframes sh{{0%,100%{{transform:scale(1)}}25%{{transform:scale(.95)}}75%{{transform:scale(1.05)}}}}
.blink{{opacity:0;animation:bl 5.4s linear infinite}}@keyframes bl{{0%,90%,100%{{opacity:0}}93%,95%{{opacity:.95}}}}
.st{{display:none}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.mv{{display:none}}.st{{display:inline}}.b{{opacity:.5}}.c0{{opacity:1}}.c1,.c2{{opacity:0}}}}'''.replace('\n','')
    R=18 if not mobile else 26
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{ABOUT}"><title>{WHO}</title><style>{css}</style><defs><linearGradient id="wt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fb4c8"/><stop offset=".16" stop-color="#1f8ba4"/><stop offset=".5" stop-color="#0f5c74"/><stop offset="1" stop-color="#083a4d"/></linearGradient><linearGradient id="air" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9f4f7"/><stop offset="1" stop-color="#a4dfe8"/></linearGradient><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a7187" stop-opacity="0"/><stop offset=".25" stop-color="#1b7389" stop-opacity=".55"/><stop offset="1" stop-color="#2489a0" stop-opacity=".85"/></linearGradient><linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8fdff"/><stop offset="1" stop-color="#e8fdff" stop-opacity="0"/></linearGradient><linearGradient id="dk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#042c3b" stop-opacity=".62"/><stop offset=".55" stop-color="#042c3b" stop-opacity=".28"/><stop offset="1" stop-color="#042c3b" stop-opacity="0"/></linearGradient><linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{r(W*.22)}" y2="60"><stop offset="0" stop-color="#f6feff"/><stop offset=".5" stop-color="#ffd58a"/><stop offset="1" stop-color="#f6feff"/><animateTransform attributeName="gradientTransform" type="translate" dur="9s" repeatCount="indefinite" keyTimes="0;.3;1" values="{r(-W*.3)};{r(W*.75)};{r(W*.75)}"/></linearGradient><linearGradient id="wv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6fbfd" stop-opacity=".5"/><stop offset="1" stop-color="#e6fbfd" stop-opacity="0"/></linearGradient><radialGradient id="sd"><stop offset="0" stop-color="#021c27" stop-opacity=".6"/><stop offset="1" stop-color="#021c27" stop-opacity="0"/></radialGradient><clipPath id="fr"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><clipPath id="fc"><path d="M0 {hor}H{W}V{H}H0z"/></clipPath></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#wt)"/><path d="{wall}" stroke="#d6f5fa" stroke-opacity=".07" stroke-width="1.5"/>
<rect y="{hor}" width="{W}" height="{fh}" fill="url(#fl)"/><g clip-path="url(#fc)"><path d="{tiles}" stroke="#d6f5fa" stroke-opacity=".10" stroke-width="1.2" fill="none"/><path d="{lanes}" fill="#0b3f86" fill-opacity=".5"/><g fill="none" stroke="#e4fcff" stroke-opacity=".34" stroke-linejoin="round">{"".join(f'<g class="c c{i}">{c}</g>' for i,c in enumerate(cs))}</g></g>
<rect width="{W}" height="{H}" fill="url(#dk)"/>{rays}<ellipse class="sh" cx="{r(shx)}" cy="{r(H-fh*.42)}" rx="{r(shw)}" ry="{r(fh*.26)}" fill="url(#sd)"/>
<g class="w2"><path d="{w2}V0H0z" fill="#bdeaf0" opacity=".45"/></g><g class="w1"><path d="{w1}V0H0z" fill="url(#air)"/><path d="{w1}" fill="none" stroke="#fbffff" stroke-width="2.5"/></g>
{depth(dx,surf,ppm,dsize,2.1,1,1.12 if not mobile else 1.42,T,A,.5 if not mobile else 1.0)}
{vehicle(vx,vy,vs,A)}{bubbles(src,surf+16,5,15 if not mobile else 12)}
<path d="{nm}" fill="url(#nm)"/><path d="{SUB.path(sub,nx+3,suby,subsize,track=.4)}" fill="#a9e2ec"/>{typing(nx+3,ty,tsize,'#ffffff','#ffb547')}</g></svg>'''
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    wide = scene(1280, 480, 46, 388, 900, WHO, 60, 218, 140, 282, 31, 348, 25, 614, 44, .565, 1258, 17, False)
    phone = scene(720, 680, 48, 566, 430, WHO, 42, 194, 150, 260, 30.5, 312, 27, 26, 272, .56, 698, 21, True)
    for name, svg in (("hero.svg", wide), ("hero-mobile.svg", phone)):
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)
        print(name, len(svg) // 1024, "KB")
