"""Build the animated profile card, link buttons and README from live GitHub data.

Run locally with GH_TOKEN set, or let .github/workflows/update-profile.yml run it.
"""
import json,os,re,urllib.request
from html import escape as e
USER='mayuriphad'
# Packages and papers have no reliable public count API: edit these lists after a release.
NPM=['env-strict-guard','fetch-race-guard','shrink-image','web-input-tools','vite-build-refresh']
PYPI=['data-pipeline-doctor','md-mailer','ml-project-doctor','npm2py-inspector','quick-mock-api']
PAPERS=4
QUERY='query($q:String!,$c:String){search(query:$q,type:ISSUE,first:100,after:$c){issueCount pageInfo{hasNextPage endCursor} nodes{... on PullRequest{repository{nameWithOwner}}}}}'
def merged_prs():
    """Return (merged PR count, distinct repo count) outside the user's own repos."""
    repos=set();cur=None
    while True:
        body=json.dumps({'query':QUERY,'variables':{'q':f'author:{USER} is:pr is:merged is:public -user:{USER}','c':cur}}).encode()
        req=urllib.request.Request('https://api.github.com/graphql',body,{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-card'})
        with urllib.request.urlopen(req,timeout=30) as r: res=json.load(r)
        if res.get('errors'): raise SystemExit(f"GitHub API error: {res['errors']}")
        d=res['data']['search']
        repos|={x['repository']['nameWithOwner'] for x in d['nodes']}
        if not d['pageInfo']['hasNextPage']: break
        cur=d['pageInfo']['endCursor']
    # never publish an empty result over a good card
    if not d['issueCount']: raise SystemExit('No merged PRs returned, keeping the current card')
    return d['issueCount'],len(repos)
PRS,REPOS=merged_prs()
print('merged PRs',PRS,'repos',REPOS)
A=11.4;X=40;COLS=71;W=COLS*A;R=X+W
BG,FG,MUT,LINE='#0a0a0a','#f4f1ea','#5f6470','#32313b'
VIO,CY,PK,CR='#b79aff','#78dfff','#ff9fbf','#f7e3c8'
o=[];css=[]
def px(x,y,w,h,c): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def grid(rows,ox,oy,p,colors):
    return '<g shape-rendering="crispEdges">'+''.join(px(ox+m.start()*p,oy+j*p,len(m[0])*p,p,colors[m[1]]) for j,r in enumerate(rows) for m in re.finditer(r'([A-Z])\1*',r))+'</g>'
def heart(x,y,p,c): return grid([".H.H.","HHHHH",".HHH.","..H.."],x,y,p,{'H':c})
def t(x,y,s,fill,adv=A,extra=''): return f'<text x="{x:.1f}" y="{y}" textLength="{len(s)*adv:.1f}" fill="{fill}"{extra}>{e(s)}</text>'
D=lambda d:f'style="animation-delay:{d:.2f}s"'
def rule(y,label,d):
    x=X+(len(label)+1)*A
    o.append(t(X,y,label,CY,extra=' font-weight="700"')+f'<path d="M{x:.0f} {y-6}H{R:.0f}" stroke="{LINE}"/><path class="comet" {D(d)} pathLength="100" d="M{x:.0f} {y-6}H{R:.0f}" stroke="{CY}" stroke-width="2"/>')
# tagline: typed, held, erased; starts fully typed so a paused image still reads
ph=["I build RAG and agentic AI applications.","I merge fixes into open source projects.","I explore computer vision and NLP."]
L=[len(p)*A for p in ph]
o.append('<g clip-path="url(#tag)">'+''.join(t(X,130,p,'#a5a9b3',extra=f' class="p{i}"'+(' opacity="0"' if i else '')) for i,p in enumerate(ph))+f'<g class="cover"><rect x="{X}" y="108" width="640" height="32" fill="{BG}"/><rect class="cur" x="{X+8}" y="114" width="10" height="20" fill="{PK}"/></g></g>')
k=[(0,L[0]),(24,L[0]),(29,0),(38,L[1]),(58,L[1]),(63,0),(72,L[2]),(91,L[2]),(95,0),(100,L[0])]
css.append(f'.cover{{transform:translateX({L[0]}px);animation:cover 15s infinite}}@keyframes cover{{'+''.join(f'{p}%{{transform:translateX({x:.1f}px);animation-timing-function:steps(36)}}' for p,x in k)+'}')
css.append('.p0,.p1,.p2{animation:15s step-end infinite}.p0{animation-name:p0}.p1{animation-name:p1}.p2{animation-name:p2}@keyframes p0{0%{opacity:1}29%{opacity:0}95%,100%{opacity:1}}@keyframes p1{0%{opacity:0}29%{opacity:1}63%{opacity:0}}@keyframes p2{0%{opacity:0}63%{opacity:1}95%{opacity:0}}')
css.append('.cur{animation:cur 1s step-end infinite}@keyframes cur{50%{opacity:0}}')
# rows: a heart carries each label to its value
rule(190,'mayuri@neural-core',0)
for i,(a,v) in enumerate([('Role','Assistant System Engineer (AI/ML)'),('Company','Tata Consultancy Services'),('Education','B.Tech IT, VIIT Pune'),('Location','Pune, India')]):
    y=236+i*40;a+=':';d=COLS-len(a)-len(v)-2;x=X+(len(a)+1)*A;c=(PK,VIO,CY,CR)[i];dl=i*.7
    css.append(f'.h{i}{{animation:h{i} 4.5s ease-in-out infinite}}@keyframes h{i}{{0%{{opacity:0;transform:none}}10%{{opacity:1}}62%{{opacity:1}}70%,100%{{opacity:0;transform:translateX({d*A-15:.0f}px)}}}}')
    o.append(t(X,y,a,VIO)+t(x,y,'.'*d,MUT)+f'<g class="val" {D(dl)}>{t(X+(COLS-len(v))*A,y,v,FG)}</g><g opacity="0" class="h{i}" {D(dl)}>{heart(round(x),y-15,3,c)}</g>')
css.append('.val{animation:val 4.5s ease-in-out infinite}@keyframes val{0%,62%,100%{transform:none}69%{transform:translateY(-5px)}77%{transform:translateY(1px)}}')
# stack: two conveyor belts of chips
rule(398,'Stack',1)
for i,(y,items) in enumerate([(416,['Python','Java','C++','SQL','TypeScript','PyTorch','TensorFlow','Scikit-learn','OpenCV']),(464,['LangChain','LangGraph','Hugging Face','Vector DBs','FastAPI','Next.js','Docker','AWS'])]):
    x=0;g=''
    for j,s in enumerate(items):
        w=len(s)*A+48;c=(VIO,CY,PK)[(j+i)%3]
        g+=f'<rect x="{x+1:.1f}" y="{y}" width="{w:.1f}" height="40" fill="#15141b" stroke="{LINE}"/>{px(round(x+14),y+16,8,8,c)}{t(x+32,y+26,s,FG)}'
        x+=w+12
    assert x>=W
    o.append(f'<g clip-path="url(#belt)"><g transform="translate({X})"><g class="b{i}">{g}<g transform="translate({x:.1f})">{g}</g></g></g></g>')
    a,b=('0',f'{-x:.1f}px') if i==0 else (f'{-x:.1f}px','0')
    css.append(f'.b{i}{{animation:b{i} {30+i*4}s linear infinite}}@keyframes b{i}{{from{{transform:translateX({a})}}to{{transform:translateX({b})}}}}')
o.append(f'<rect x="{X}" y="414" width="50" height="92" fill="url(#fl)"/><rect x="{R-50:.0f}" y="414" width="51" height="92" fill="url(#fr)"/>')
# published packages, tagged by registry
rule(546,'Published Packages',1.5)
x=0;g=''
for a_,b_ in zip(NPM,PYPI):
    for tag,s_,c in (('npm',a_,PK),('PyPI',b_,CY)):
        tw=len(tag)*A;w=tw+len(s_)*A+54
        g+=f'<rect x="{x+1:.1f}" y="564" width="{w:.1f}" height="40" fill="#15141b" stroke="{LINE}"/><rect x="{x+1:.1f}" y="564" width="{tw+20:.1f}" height="40" fill="{c}"/>{t(x+11,590,tag,BG,extra=' font-weight="700"')}{t(x+tw+38,590,s_,FG)}'
        x+=w+12
o.append(f'<g clip-path="url(#belt2)"><g transform="translate({X})"><g class="b2">{g}<g transform="translate({x:.1f})">{g}</g></g></g></g>')
css.append(f'.b2{{animation:b2 56s linear infinite}}@keyframes b2{{from{{transform:none}}to{{transform:translateX({-x:.1f}px)}}}}')
o.append(f'<rect x="{X}" y="562" width="24" height="44" fill="url(#fl)"/><rect x="{R-50:.0f}" y="562" width="51" height="44" fill="url(#fr)"/>')
# highlights: stat tiles
rule(646,'Highlights',2)
ic=[f'<g fill="none" stroke="{VIO}" stroke-width="4"><path d="M10 14V50M10 18C10 34 40 26 40 42"/><circle cx="10" cy="8" r="6"/><circle cx="10" cy="56" r="6"/><circle cx="40" cy="48" r="6"/></g><circle class="mg" r="4" fill="{PK}"/>',
 ''.join(f'<g class="hop" {D(j*.25)}>{px(a,b,20,20,c)}{px(a,b,20,5,"#ffffff55")}</g>' for j,(a,b,c) in enumerate([(0,40,VIO),(24,40,CY),(12,17,PK)])),
 f'<g class="hop">{px(4,16,42,36,"#d9a066")}{px(4,16,42,9,"#eebc85")}{px(20,16,10,18,PK)}</g>',
 f'<rect x="4" y="4" width="40" height="54" fill="{CR}"/>'+''.join(f'<path class="wr" {D(j*.35)} pathLength="100" d="M11 {16+j*10}h{26 if j<3 else 15}" stroke="#7c5fd6" stroke-width="4"/>' for j in range(4))]
css.append('.mg{offset-path:path("M10 14C10 34 40 26 40 48");animation:mg 2.4s ease-in-out infinite}@keyframes mg{to{offset-distance:100%}}')
css.append('.hop{animation:hop 1.8s ease-in-out infinite}@keyframes hop{0%,40%,100%{transform:none}20%{transform:translateY(-9px)}}')
css.append('.wr{stroke-dasharray:100;animation:wr 4s ease-in-out infinite}@keyframes wr{0%{stroke-dashoffset:100}35%,100%{stroke-dashoffset:0}}')
for i,(num,l1,l2) in enumerate([(str(PRS),'merged PRs','in open source'),(str(REPOS),'repositories','contributed to'),(str(len(NPM)+len(PYPI)),'packages',f'{len(NPM)} npm, {len(PYPI)} PyPI'),(str(PAPERS),'research papers','3 IEEE, 1 Springer')]):
    x=X+i*205;c=(VIO,CY,PK,CR)[i];w=194
    o.append(f'<rect x="{x}" y="664" width="{w}" height="122" fill="#121118" stroke="{LINE}"/><rect class="run" {D(-i*1.3)} pathLength="100" x="{x}" y="664" width="{w}" height="122" fill="none" stroke="{c}" stroke-width="2"/><g class="num" {D(i*.4)}><text class="n" x="{x+15}" y="714" fill="{c}">{num}</text></g>{t(x+16,746,l1,FG,9," class=\"s\"")}{t(x+16,769,l2,"#a5a9b3",9," class=\"s\"")}<g transform="translate({x+w-62} 674)">{ic[i]}</g>')
css.append('.run{stroke-dasharray:14 86;animation:run 5s linear infinite}@keyframes run{to{stroke-dashoffset:-100}}')
css.append('.num{animation:num 3s ease-in-out infinite}@keyframes num{50%{transform:translateY(-4px)}}')
# kitten chasing yarn along a dotted path
body=["...........F..F.","F..........FFFF.","F.........FFKFFK","F.........FFFFNF",".F........FFFFFF",".FFFFFFFFFFFFFF.","..FFFFFFFFFFFF..","..FFFFFFFFFFF...","..FFFFFFFFFFF..."]
kc=dict(F='#ffb884',K='#2b2140',N='#ff7fa6')
legs=[["..FF.FF.FF.FF...","..F..F...F..F..."],["...FF.FF.FF.FF..","....F..F..F...F."]]
def penguin(x,base,scarf,d,cls='wad'):
    rows=["..KKKKK..",".KKKKKKK.",".KWWKWWK.",".KWEWEWK.",".KWOOOWK.","KSSSSSSSK","KWWWWWWWK","KWWWWWWWK",".KWWWWWK.","..OO.OO.."]
    return f'<g class="{cls}" {D(d)}>{grid(rows,x,base-50,5,dict(K="#5b74b8",W="#f4f7ff",E="#1c2340",O="#ffb03a",S=scarf))}</g>'
css.append('.wad{transform-box:fill-box;transform-origin:50% 100%;animation:wad .7s ease-in-out infinite alternate}@keyframes wad{from{transform:rotate(-8deg)}to{transform:rotate(8deg)}}')
css.append('.pal{animation:pal 2.6s ease-in-out infinite}@keyframes pal{0%,30%,100%{transform:none}8%,22%{transform:translateY(-10px)}15%{transform:none}}')
GY=862
S=.68 # size of the cats and penguins; each group shrinks toward its own ground line
small=lambda x,y,g:f'<g transform="translate({x*(1-S):.2f} {y*(1-S):.2f}) scale({S})">{g}</g>'
o.append(t(X,GY+8,'.'*COLS,MUT))
o.append(f'<g clip-path="url(#card)"><g class="walk"><g transform="translate(0 {GY*(1-S):.2f}) scale({S})">{''.join(penguin(j*62,GY,(PK,VIO,CY)[j],-j*.35) for j in range(3))}<g transform="translate(200)"><g class="bob">{grid(body,0,GY-55,5,kc)}</g>'+''.join(f'<g class="l{i}"{" opacity=\"0\"" if i else ""}>{grid(l,0,GY-10,5,kc)}</g>' for i,l in enumerate(legs))+f'<g class="ball"><g class="spin"><circle cx="132" cy="{GY-15}" r="15" fill="{PK}"/><path d="M120 {GY-22}q12 5 24 14M119 {GY-11}q12-13 24-12M130 {GY-29}q-8 14 2 28" fill="none" stroke="#c9527f" stroke-width="2"/></g></g></g></g></g></g>')
css.append('.walk{animation:walk 24s linear -12s infinite}@keyframes walk{from{transform:translateX(-260px)}to{transform:translateX(900px)}}.bob{animation:bob .4s step-end infinite}@keyframes bob{50%{transform:translateY(2px)}}.l0,.l1{animation:.4s step-end infinite}.l0{animation-name:l0}.l1{animation-name:l1}@keyframes l0{0%{opacity:1}50%{opacity:0}}@keyframes l1{0%{opacity:0}50%{opacity:1}}')
css.append('.ball{animation:ball 1.2s ease-in-out infinite alternate}@keyframes ball{to{transform:translateX(20px)}}.spin{transform-box:fill-box;transform-origin:center;animation:spin 1.5s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}')
# typing cat
P=6;CX,CYY=690,70
half=[".FF.......",".FFF......",".FPFF.....",".FPPFFFFFF",".FFFFFFFFF","FFFFFFFFFF","FFFFFFFFFF","FFFFFFFFFF","FFFFFFFFFF","FFBBFFFFFN","FFBBFFFFFF",".FFFFFFFFF","..FFFFFFFF"]+["...FFFFFFF"]*6
cat=grid([h+h[::-1] for h in half],CX,CYY,P,dict(F=CR,P=PK,B='#ffb9c9',N='#ff7fa6'))
eyes=''.join(px(CX+c*P,CYY+36,12,18,'#2b2140')+px(CX+c*P,CYY+36,6,6,'#fff') for c in(4,14))
lap=px(CX+18,CYY+84,84,30,'#7c5fd6')+px(CX+18,CYY+84,84,4,VIO)+heart(CX+52,CYY+93,3,'#ffd1e0')
paws=''.join(f'<g class="paw" {D(d)}>{px(CX+c*P,CYY+78,18,14,"#fff3e2")}</g>' for c,d in((5,0),(12,-.4)))
o.append(''.join(f'<path class="st" {D(d)} d="M{x} {y-8}l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="{c}"/>' for x,y,d,c in((560,52,0,VIO),(618,104,.9,CY),(642,44,1.7,PK),(852,40,.5,CR),(585,150,2.2,PK))))
o.append(small(846,184,f'<path class="tail" d="M{CX+100} {CYY+107}h24v-18h12v-24" fill="none" stroke="{CR}" stroke-width="12"/><g class="hd">{cat}<path d="M738 133v5h12v-5v5h12v-5" fill="none" stroke="#8a5a4a" stroke-width="3"/><g class="eye">{eyes}</g></g>{lap}{paws}'))
o.append(small(700,184,penguin(700,184,PK,.6,'pal')))
o.append(''.join(f'<g opacity="0" class="fl" {D(d)}>{heart(x,98,p,c)}</g>' for x,p,d,c in((726,3,0,PK),(828,2,1.4,VIO),(776,2,2.8,CY))))
css.append('.st{animation:tw 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes tw{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:1;transform:scale(1.1)}}.fl{animation:fl 4.2s ease-out infinite}@keyframes fl{0%{opacity:0;transform:translateY(8px)}20%{opacity:1}100%{opacity:0;transform:translateY(-44px)}}.eye{animation:bl 4.5s infinite;transform-box:fill-box;transform-origin:50% 70%}@keyframes bl{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.12)}}.paw{animation:tap .4s step-end infinite}@keyframes tap{50%{transform:translateY(-6px)}}.tail{animation:wag 1.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:0 100%}@keyframes wag{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}.hd{animation:hd 1.6s ease-in-out infinite alternate}@keyframes hd{to{transform:translateY(2px)}}')
css.append('.comet{stroke-dasharray:10 110;stroke-dashoffset:10;animation:comet 5s ease-in-out infinite}@keyframes comet{60%,100%{stroke-dashoffset:-100}}')
css.append(f'.c1{{animation:c1 6s ease-in-out infinite}}.c2{{animation:c2 6s ease-in-out infinite}}@keyframes c1{{0%,100%{{stop-color:{VIO}}}33%{{stop-color:{PK}}}66%{{stop-color:{CY}}}}}@keyframes c2{{0%,100%{{stop-color:{CY}}}33%{{stop-color:{VIO}}}66%{{stop-color:{PK}}}}}')
RM='@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
MONO='font-family:"Roboto Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace'
G=f'<linearGradient id="g"><stop class="c1" stop-color="{VIO}"/><stop class="c2" offset="1" stop-color="{CY}"/></linearGradient>'
fade=lambda i,a,b:f'<linearGradient id="{i}"><stop stop-color="{BG}" stop-opacity="{a}"/><stop offset="1" stop-color="{BG}" stop-opacity="{b}"/></linearGradient>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="888" height="888" viewBox="0 0 888 888" role="img" aria-labelledby="t">
<title id="t">Mayuri Phad, Assistant System Engineer (AI/ML) at Tata Consultancy Services</title>
<style>text{{{MONO};font-size:19px}}.s{{font-size:15px}}.n{{font-family:"Bricolage Grotesque","Segoe UI",system-ui,sans-serif;font-size:46px;font-weight:700;letter-spacing:-1px}}
'''+'\n'.join(css)+f'''
{RM}</style>
<defs>{G}{fade("fl",1,0)}{fade("fr",0,1)}<clipPath id="tag"><rect x="{X}" y="106" width="640" height="36"/></clipPath><clipPath id="belt"><rect x="{X}" y="414" width="{W:.1f}" height="92"/></clipPath><clipPath id="belt2"><rect x="{X}" y="562" width="{W:.1f}" height="44"/></clipPath><clipPath id="card"><rect x="2" y="790" width="884" height="96"/></clipPath></defs>
<rect x="1" y="1" width="886" height="886" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<rect width="888" height="5" fill="url(#g)"/>
<text class="n" x="38" y="92" fill="url(#g)">Hi, I'm Mayuri Phad</text>
'''+'\n'.join(o)+'\n</svg>\n'
open('assets/profile-animated.svg','w',encoding='utf-8',newline='\n').write(svg)
icons=dict(linkedin=('LinkedIn',px(0,8,5,14,VIO)+px(0,0,5,5,VIO)+px(9,8,5,14,VIO)+px(14,8,7,5,VIO)+px(18,11,5,11,VIO)),email=('Email',f'<path d="M1 3h22v17H1zl11 9 11-9" fill="none" stroke="{PK}" stroke-width="3"/>'),portfolio=('Portfolio',f'<g fill="none" stroke="{CY}" stroke-width="2.5"><circle cx="11" cy="11" r="10"/><ellipse cx="11" cy="11" rx="4.5" ry="10"/><path d="M1 11h20"/></g>'),npm=('npm',px(0,3,24,16,PK)+px(4,7,6,12,BG)+px(14,7,6,12,BG)+px(17,7,3,12,PK)),pypi=('PyPI',px(2,2,20,18,CY)+px(2,2,20,5,'#c5f1ff')+px(9,2,6,9,BG)))
for i,(k_,(lab,g)) in enumerate(icons.items()):
    w=round(len(lab)*A+76);c=(VIO,PK,CY,PK,CY)[i]
    open(f'assets/btn-{k_}.svg','w',encoding='utf-8',newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="48" viewBox="0 0 {w} 48" role="img" aria-label="{lab}"><style>text{{{MONO};font-size:19px;font-weight:700}}.run{{stroke-dasharray:22 78;animation:run 4s linear infinite}}@keyframes run{{to{{stroke-dashoffset:-100}}}}.i{{animation:i 2.4s ease-in-out {i*.3:.1f}s infinite}}@keyframes i{{0%,50%,100%{{transform:none}}25%{{transform:translateY(-4px)}}}}{RM}</style><rect x="1" y="1" width="{w-2}" height="46" fill="{BG}" stroke="{LINE}" stroke-width="2"/><rect class="run" pathLength="100" x="1" y="1" width="{w-2}" height="46" fill="none" stroke="{c}" stroke-width="2"/><g transform="translate(20 13)"><g class="i">{g}</g></g>{t(56,30,lab,FG)}</svg>\n')
alt=f"Mayuri Phad, Assistant System Engineer (AI/ML) at Tata Consultancy Services, Pune, India. B.Tech IT, VIIT Pune. Stack: Python, Java, C++, SQL, TypeScript, PyTorch, TensorFlow, Scikit-learn, OpenCV, LangChain, LangGraph, Hugging Face, vector databases, FastAPI, Next.js, Docker, AWS. {PRS} merged open source pull requests across {REPOS} repositories. npm packages: {", ".join(NPM)}. PyPI packages: {", ".join(PYPI)}. {PAPERS} research papers (3 IEEE, 1 Springer)."
url=dict(linkedin='https://www.linkedin.com/in/mayuriphad/',email='mailto:mayuriphad5@gmail.com',portfolio='https://mayuri.tech',npm='https://www.npmjs.com/~mayuriphad',pypi='https://pypi.org/user/mayuriphad/')
open('README.md','w',encoding='utf-8',newline='\n').write(f'<p align="center">\n  <img src="./assets/profile-animated.svg" width="640" alt="{alt}" />\n</p>\n\n<p align="center">\n'+'&nbsp;&nbsp;\n'.join(f'  <a href="{url[k_]}"><img src="./assets/btn-{k_}.svg" alt="{v[0]}" height="40" /></a>' for k_,v in icons.items())+'\n</p>\n')
