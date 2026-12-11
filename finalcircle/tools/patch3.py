# ファイナルサークル その3：PUBG風の専用フィールド（本島＋軍事基地の島、町・学校・村・道路・橋・山・採石場）
import re, sys, json, os
P = sys.argv[1]
D = os.path.dirname(__file__)
s = open(P, encoding='utf-8').read()
info = json.load(open(os.path.join(D, 'map_info.json')))
GRJS = open(os.path.join(D, 'map_gr.js')).read()

def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: raise SystemExit(f'found {n} (want {cnt}): {old[:100]!r}')
    s = s.replace(old, new)
def RX(pat, new):
    global s
    s2, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S)
    if n != 1: raise SystemExit('regex miss: ' + pat[:80])
    s = s2
def CUT(start, end, new):
    global s
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

HX, HZ = -60, info['coastZ'] + 28
(B1x, B1a, B1b), (B2x, B2a, B2b) = info['bridges']

# ---------- 島の形・地域 ----------
R("const ISL=360; /* v1.4：島はスケッチ形（横約700m×縦約530m）。ISLはミニマップ縮尺の基準 */",
  "const ISL=680; /* 専用フィールド：本島 約1120m×900m＋南の軍事基地の島。ISLはミニマップ縮尺の基準 */\n/* フィールドの範囲（ランダム配置・草の管理に使う） */\nconst MB={x0:-640,x1:640,z0:-620,z1:680};")
RX(r"const GR=\(\(\)=>\{const dec=b=>Uint8Array\.from\(atob\(b\),c=>c\.charCodeAt\(0\)\);return\{nx:190.*?\}\)\(\);", GRJS)
R("/* 島の形と地域：4mマス。R=地域番号(0=海,1..6)、C=海岸までの距離m（陸が正） */", "/* 島の形と地域：5mマス（tools/gen_map.py で生成）。R=地域番号(0=海,1..9)、C=海岸までの距離m（陸が正） */")
RX(r"const REG=\[null,.*?\];\n", """const REG=[null,{n:'ストロイ',x:-410,z:-330,c:0x7c7e4a,mc:'#7c7e4a',t:0xf4ecd0},{n:'セヴェル',x:-150,z:-420,c:0x6a744e,mc:'#6a744e',t:0xe6e4d2},{n:'ザヴォド',x:380,z:-360,c:0x76765e,mc:'#76765e',t:0xe8e2cc},
  {n:'ゴロドク',x:10,z:-170,c:0x687244,mc:'#687244',t:0xe2e2cc},{n:'レスノイの森',x:-430,z:110,c:0x4c6036,mc:'#4c6036',t:0xc4ceb2},{n:'ガラ山',x:430,z:120,c:0x6a6a50,mc:'#6a6a50',t:0xdcd8c4},
  {n:'シュコラ',x:-120,z:330,c:0x6e7848,mc:'#6e7848',t:0xeae6cc},{n:'軍事基地',x:0,z:630,c:0x707060,mc:'#707060',t:0xe0dcc8},{n:'ポレ平原',x:230,z:230,c:0x7a7c48,mc:'#7a7c48',t:0xf0e8c8}];
""")
R("const HX=-27,HZ=-228;", f"const HX={HX},HZ={HZ};")
R("function Hb(x,z){return 3.8+2.4*Math.sin(x*.021)*Math.cos(z*.018)+1.2*Math.sin(x*.053+1)*Math.sin(z*.047+2);}",
  """/* 山（ガラ山）と採石場のくぼみ */
const MTN={x:420,z:40,h:48,s:62},QRY={x:290,z:190,r:44,d:13};
function Hb(x,z){let h=4.2+3.2*Math.sin(x*.0105+.6)*Math.cos(z*.009+.3)+1.6*Math.sin(x*.023+1)*Math.sin(z*.019+2)+.7*Math.sin(x*.061)*Math.cos(z*.057);
 const dm=(x-MTN.x)*(x-MTN.x)+(z-MTN.z)*(z-MTN.z);h+=MTN.h*Math.exp(-dm/(2*MTN.s*MTN.s));
 const dq=Math.hypot(x-QRY.x,z-QRY.z);if(dq<QRY.r+22){const t=Math.min(1,(QRY.r+22-dq)/22);h-=QRY.d*t*t*(3-2*t);}
 return h;}""")
RX(r"const ZONES=\[\{n:'ベリョーザ農場'.*?\];\nZONES\.forEach\(\(Z,i\)=>Z\.dirt=\[[^\]]*\]\[i\]\);",
re.sub(r'"\+str\(([^)]*)\)\+"', lambda m: str(eval(m.group(1))), open(os.path.join(D, 'field_head.js.tpl'), encoding='utf-8').read()))
R("const MEAD=[{x:40,z:170,r:42},{x:-250,z:40,r:40},{x:270,z:40,r:30},{x:-150,z:-205,r:32},{x:-175,z:115,r:28}];",
  "const MEAD=[{x:-170,z:40,r:40},{x:120,z:-230,r:40},{x:80,z:170,r:42},{x:-230,z:-390,r:34},{x:40,z:330,r:34},{x:-250,z:170,r:30},{x:400,z:-120,r:34}];")
R("ZONES.forEach(z=>z.h=Math.max(3,Hb(z.x,z.z)));", "ZONES.forEach(z=>{if(z.h==null)z.h=Math.max(3,Hb(z.x,z.z));});")

# ---------- 地形：範囲を広げ、道路（舗装＝アスファルト、土の道）と採石場の土を描く ----------
R("{const g=new T.PlaneGeometry(900,900,190,190);g.rotateX(-Math.PI/2);const p=g.attributes.position,uv=g.attributes.uv,cols=[],spl=[];",
  "{const g=new T.PlaneGeometry(1400,1400,300,300);g.rotateX(-Math.PI/2);g.translate(0,0,30);const p=g.attributes.position,uv=g.attributes.uv,cols=[],spl=[],rdA=[];")
R("  if(inZ)dirt=inZ.dirt;else if(rg){const q=[regAt(x+3,z),regAt(x-3,z),regAt(x,z+3),regAt(x,z-3)];if(q.some(v=>v&&v!==rg))dirt=1; /* 地域の境目は土の道 */}",
  "  if(inZ)dirt=inZ.dirt;\n  let asp=0;for(const r of ROADS){const d=segD(x,z,r),w=clamp01((r[4]/2+1.8-d)/3);if(r[5])dirt=Math.max(dirt,w);else asp=Math.max(asp,w);}\n  if(Math.hypot(x-QRY.x,z-QRY.z)<QRY.r+14)dirt=Math.max(dirt,.8);rdA.push(asp);")
R("g.setAttribute('aS',new T.Float32BufferAttribute(spl,3));", "g.setAttribute('aS',new T.Float32BufferAttribute(spl,3));g.setAttribute('aR',new T.Float32BufferAttribute(rdA,1));")
R("m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,{tD:{value:TX.dirt},tR:{value:TX.rock},tS:{value:TX.sand},tM:{value:TX.macro}});",
  "m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,{tD:{value:TX.dirt},tR:{value:TX.rock},tS:{value:TX.sand},tM:{value:TX.macro},tA:{value:TX.asphalt}});")
R("sh.vertexShader='attribute vec3 aS;varying vec3 vS;varying vec2 vW;\\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\\nvS=aS;vW=uv;');",
  "sh.vertexShader='attribute vec3 aS;attribute float aR;varying vec3 vS;varying float vR;varying vec2 vW;\\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\\nvS=aS;vR=aR;vW=uv;');")
R("sh.fragmentShader='uniform sampler2D tD,tR,tS,tM;varying vec3 vS;varying vec2 vW;\\n'",
  "sh.fragmentShader='uniform sampler2D tD,tR,tS,tM,tA;varying vec3 vS;varying float vR;varying vec2 vW;\\n'")
R("c=mix(c,sd,smoothstep(.3,.7,vS.z));", "c=mix(c,sd,smoothstep(.3,.7,vS.z));c=mix(c,mapTexelToLinear(texture2D(tA,vW*.6)).rgb*.62,smoothstep(.35,.6,vR));")
R("const w=new T.Mesh(new T.PlaneGeometry(3000,3000),wm);", "const w=new T.Mesh(new T.PlaneGeometry(4200,4200),wm);")
R("TX.water_n.repeat.set(220,220);", "TX.water_n.repeat.set(300,300);")

# ---------- 配置の範囲・数 ----------
R("function spot(r,m,w){for(let k=0;k<80;k++){const x=-360+rnd()*720,z=-280+rnd()*560;",
  "function spot(r,m,w){for(let k=0;k<160;k++){const x=MB.x0+rnd()*(MB.x1-MB.x0),z=MB.z0+rnd()*(MB.z1-MB.z0);")
R("ZONES.forEach(z=>used.push([z.x,z.z,z.res||z.r+6]));MEAD.forEach(m=>used.push([m.x,m.z,m.r]));",
  "ZONES.forEach(z=>used.push([z.x,z.z,z.res||z.r+6]));MEAD.forEach(m=>used.push([m.x,m.z,m.r]));used.push([QRY.x,QRY.z,QRY.r+16]);\n/* 道路の上には物を置かない */\nfor(const r of ROADS){const L=Math.hypot(r[2]-r[0],r[3]-r[1]);for(let t=0;t<=L;t+=9)used.push([r[0]+(r[2]-r[0])*t/L,r[1]+(r[3]-r[1])*t/L,r[4]/2+1.5]);}")
R("const WH=[0,1,.8,.35,.6,1,.5]; /* 家は森に少なめ */", "const WH=[0,1,.6,.5,.4,.25,.35,.6,0,1]; /* 家は森・山に少なめ、軍事基地にはなし */")
R("for(let i=0;i<18;i++){const s=spot(9,26,WH);", "for(let i=0;i<38;i++){const s=spot(9,26,WH);")
R("for(let i=0;i<70;i++){const s=spot(1.4,12);", "for(let i=0;i<150;i++){const s=spot(1.4,12);")
R("for(let i=0;i<32;i++){const s=spot(2.6,12);", "for(let i=0;i<64;i++){const s=spot(2.6,12);")
R("for(let i=0;i<34;i++){const s=spot(3.2,12);", "for(let i=0;i<72;i++){const s=spot(3.2,12);")
R("for(let i=0;i<52;i++){const s=spot(2.4,12);", "for(let i=0;i<110;i++){const s=spot(2.4,12);")
R("for(let i=0;i<20;i++){const s=spot(2.2,12);", "for(let i=0;i<42;i++){const s=spot(2.2,12);")
R("roofG(X0,Z0,X1,Z1,top,rc,wc,i%2===0);houses.push([X0,Z0,X1,Z1]);}", "roofG(X0,Z0,X1,Z1,top,rc,wc,i%2===0);houses.push([X0,Z0,X1,Z1]);LOOTP.push([X1-2,fl,z+1]);}")
R("const obs=[],boxes=[],used=[],houses=[];", "const obs=[],boxes=[],used=[],houses=[],LOOTP=[]; /* LOOTP：建物の中の床（武器・アイテムを置く場所） */")
R(" houses.push([X0,Z0,X1,Z1]);return fl;}", " houses.push([X0,Z0,X1,Z1]);LOOTP.push([cx+(X1-X0)*.2,fl,cz+(Z1-Z0)*.15]);return fl;}")

# 既存の拠点は名前で引く
R("{const Z=ZONES[0],X=Z.x,Zc=Z.z,g=Z.h;", "{const Z=ZN('farm'),X=Z.x,Zc=Z.z,g=Z.h;")
R("{const Z=ZONES[1],X=Z.x,Zc=Z.z,g=Z.h;", "{const Z=ZN('factory'),X=Z.x,Zc=Z.z,g=Z.h;")
R("{const Z=ZONES[3],X=Z.x,Zc=Z.z,g=Z.h;", "{const Z=ZN('harbor'),X=Z.x,Zc=Z.z,g=Z.h;")
R("{const Z=ZONES[4],X=Z.x,Zc=Z.z,g=Z.h,st=0xc7ae7e,st2=0xb39a6a;", "{const Z=ZN('ruins'),X=Z.x,Zc=Z.z,g=Z.h,st=0xc7ae7e,st2=0xb39a6a;")
R("{const Z=ZONES[5],X=Z.x,Zc=Z.z,g=Z.h,wd=0x7a5233;", "{const Z=ZN('saw'),X=Z.x,Zc=Z.z,g=Z.h,wd=0x7a5233;")
R(" {const Z=ZONES[5];for(let i=0;i<46;i++)", " {const Z=ZN('saw');for(let i=0;i<46;i++)")

# ---------- 新しい拠点：町・学校とアパート・軍事基地・村・橋・電波塔・採石場 ----------
NEWB = r'''/* ---------- 専用フィールドの拠点 ---------- */
/* 2階建て以上の建物：各階に窓、階の間に床（階段の穴あき）、折り返し階段。屋根は bld（小さい建物は切妻、大きいと平屋根） */
const FH=3.2,STN=11,STR=.3;
function bld2(X0,Z0,X1,Z1,n,wc,rc,o){o=o||{};const t=.5,cx=(X0+X1)/2,cz=(Z0+Z1)/2,dc=cx+(o.dx||0),sz0=Z0+t+1.4,L=STN*STR,lw=1.15,sx=X0+t;
 const win=(a0,a1,skip)=>{const out=[],m=Math.max(1,Math.floor((a1-a0-1.2)/3.4));for(let k=0;k<n;k++)for(let i=0;i<m;i++){const c=a0+(a1-a0)*(i+.5)/m;if(skip&&skip(c,k))continue;if(k===0&&Math.abs(c-dc)<2.1)continue;out.push([c,1.3,FH*k+1.05,FH*k+2.25]);}return out;};
 const ops={N:win(X0,X1),S:win(X0,X1),W:win(Z0,Z1,c=>c<sz0+L+.8),E:win(Z0,Z1)};ops.N.push([dc,1.7,0,2.6]);ops.S.push([dc,1.7,0,2.6]);
 const fl=bld(X0,Z0,X1,Z1,FH*n,wc,rc,ops,t,o.flat?false:undefined);
 for(let k=0;k<n-1;k++){const y=fl+FH*k,lane=k%2,lx=sx+lane*lw,ys=fl+FH*(k+1);
  for(let i=0;i<STN;i++){const z0=lane===0?sz0+i*STR:sz0+L-(i+1)*STR;addBox(lx,y-.2,z0,lx+lw,y+(i+1)*FH/STN,z0+STR,0x8b6a43);}
  const hz0=sz0-.2,hz1=sz0+L+.2,fc=0x8b6a43,yb=ys-.25;
  if(lx>X0+t+.01)addBox(X0+t,yb,Z0+t,lx,ys,Z1-t,fc);addBox(lx+lw,yb,Z0+t,X1-t,ys,Z1-t,fc);addBox(lx,yb,Z0+t,lx+lw,ys,hz0,fc);addBox(lx,yb,hz1,lx+lw,ys,Z1-t,fc);
  LOOTP.push([X1-2,ys,cz]);}
 return fl;}
const CARS=[0xd64541,0x2e86c1,0xf5f5f0,0x2c2c2c,0xf1c40f,0x27ae60];let carI=0;
function car(x,z,rot){const y=H(x,z),a=rot?.95:2.1,b=rot?2.1:.95;addBox(x-a,y,z-b,x+a,y+1.15,z+b,null);const a2=rot?.85:1.1,b2=rot?1.1:.85;addBox(x-a2,y+1.15,z-b2,x+a2,y+1.9,z+b2,null);cars.push([x,y,z,rot?Math.PI/2:0,CARS[carI++%6]]);}
/* 階段（見張り塔など）：x方向に上る。dir=1で+x */
function stairsX(x0,z,w,fromY,toY,dir){const n=Math.ceil((toY-fromY)/.3),r=(toY-fromY)/n;for(let i=0;i<n;i++){const a=x0+dir*i*.32;addBox(Math.min(a,a+dir*.32),fromY-.3,z-w/2,Math.max(a,a+dir*.32),fromY+(i+1)*r,z+w/2,0x6b5a44);}return n*.32;}
function wtower(x,z,h){const g=H(x,z)-.3,wc=0x6b5a44;for(const[dx,dz]of[[-1.8,-1.8],[1.8,-1.8],[-1.8,1.8],[1.8,1.8]])addBox(x+dx-.18,g,z+dz-.18,x+dx+.18,g+h,z+dz+.18,wc);
 const y=g+h;addBox(x-2.3,y,z-2.3,x+2.3,y+.3,z+2.3,0x7a6a52);addBox(x-2.3,y+.3,z-2.3,x+2.3,y+1.3,z-2.05,wc);addBox(x-2.3,y+.3,z+2.05,x+2.3,y+1.3,z+2.3,wc);addBox(x-2.3,y+.3,z-2.05,x-2.05,y+1.3,z+2.05,wc);
 addBox(x+2.05,y+.3,z+.9,x+2.3,y+1.3,z+2.05,wc);vis(x-2.7,y+3.1,z-2.7,x+2.7,y+3.35,z+2.7,0x4a4030);for(const[dx,dz]of[[-2.2,-2.2],[2.2,-2.2],[-2.2,2.2],[2.2,2.2]])vis(x+dx-.08,y+.3,z+dz-.08,x+dx+.08,y+3.1,z+dz+.08,wc);
 stairsX(x+2.3+Math.ceil((y+.3-g)/.3)*.32-.32,z+.1,1.2,g,y+.3,-1);}
function cont(x,z,rot,n){const a=rot?1.22:3.05,b=rot?3.05:1.22,gy=H(x,z)-.2,CC=[0xc0392b,0x2e86c1,0x27ae60,0xe67e22,0x7f8c8d,0x8e44ad];for(let k=0;k<n;k++)addBox(x-a,gy+k*2.6,z-b,x+a,gy+2.6+k*2.6,z+b,CC[(Math.abs(x*3+z*7+k)|0)%6]);}
/* ---- ゴロドク（中央の町）：十字の大通り、2階建ての家が並ぶ。教会、広場、車、街灯 ---- */
{const Z=ZN('town'),X=Z.x,Zc=Z.z,g=Z.h,A=0x4a4d52,SW=0xc9c6bd;
 vis(X-100,g-.3,Zc-5,X+100,g+.05,Zc+5,A);vis(X-5,g-.3,Zc-100,X+5,g+.05,Zc+100,A);
 vis(X-100,g-.3,Zc+5,X+100,g+.09,Zc+6.5,SW);vis(X-100,g-.3,Zc-6.5,X+100,g+.09,Zc-5,SW);vis(X+5,g-.3,Zc-100,X+6.5,g+.09,Zc+100,SW);vis(X-6.5,g-.3,Zc-100,X-5,g+.09,Zc+100,SW);
 vis(X-70,g-.3,Zc+44,X+70,g+.04,Zc+49,A);vis(X-70,g-.3,Zc-49,X+70,g+.04,Zc-44,A); /* 裏通り */
 let hi=0;
 for(const sx of[-1,1])for(const sz of[-1,1])for(const[ox,oz]of[[15,14],[33,14],[52,15],[72,14],[16,33],[54,32],[24,62],[48,62],[70,60],[30,82]]){
  if(sx<0&&sz<0&&ox<40&&oz<40)continue; /* 北西の角は教会と広場 */
  const cx=X+sx*ox,cz=Zc+sz*oz,w=9+(hi%3),d=8.5+(hi%2),X0=cx-w/2,X1=cx+w/2,Z0=cz-d/2,Z1=cz+d/2,two=hi%5<3;
  if(two)bld2(X0,Z0,X1,Z1,2,WALL[hi%5],ROOF[hi%4],{dx:0});
  else{const dZ=[cx,2.4,0,2.7],wZ=[cx+2.5,1.6,1.15,2.3],dX=[cz,2.4,0,2.7],wX=[cz,1.6,1.15,2.3];const ops=sz>0?{N:[dZ],S:[wZ]}:{S:[dZ],N:[wZ]};if(sx>0){ops.W=[dX];ops.E=[wX];}else{ops.E=[dX];ops.W=[wX];}bld(X0,Z0,X1,Z1,4.4,WALL[hi%5],ROOF[hi%4],ops);}
  const hy=H(cx,cz);if(hi%3===0)addBox(X0-1.5,hy-.3,cz+sz*(d/2+1.6)-.4,X0+3,hy+1,cz+sz*(d/2+1.6)+.4,0x3f8f3a);hi++;}
 /* 教会：高い身廊と鐘楼（とんがり屋根） */
 {const cx=X-30,cz=Zc-26;bld(cx-7,cz-10,cx+7,cz+10,8,0xf2e6d0,0x4a6fa5,{S:[[cx,2.6,0,3.4]],E:[[cz-4,1.4,2.5,5.5],[cz+4,1.4,2.5,5.5]],W:[[cz-4,1.4,2.5,5.5],[cz+4,1.4,2.5,5.5]]},.5,true);
  const tg=H(cx,cz-13);addBox(cx-2.5,tg-.5,cz-15.5,cx+2.5,tg+17,cz-10.5,0xf2e6d0);cones.push([cx,tg+17,cz-13,3.4,6,3.4,0,0x4a6fa5]);}
 /* 広場：敷石と噴水、ベンチ */
 vis(X-21,g-.3,Zc-27,X-8,g+.08,Zc-9,SW);cyl(X-14,Zc-18,2.6,.9,0xb9b5ab);cyl(X-14,Zc-18,.5,2.2,0xb9b5ab,0x7fd3ff);
 for(const[x,z,r]of[[X-30,Zc+2.4,0],[X+40,Zc-2.4,0],[X+64,Zc+2.4,0],[X-58,Zc-2.4,0],[X-2.4,Zc+30,1],[X+2.4,Zc-40,1],[X-2.4,Zc+70,1],[X+2.4,Zc-75,1]])car(x,z,r);
 for(let k=-90;k<=90;k+=20){if(Math.abs(k)<8)continue;cyl(X+k,Zc+7.2,.12,5.2,0x3a3f45,0xffe9a8);cyl(X-7.2,Zc+k,.12,5.2,0x3a3f45,0xffe9a8);}}
/* ---- シュコラ（学校とアパート）：2階建ての校舎・体育館、3階建てのアパート3棟、中庭とバスケットコート ---- */
{const Z=ZN('school'),X=Z.x,Zc=Z.z,g=Z.h;
 bld2(X-30,Zc-36,X+10,Zc-20,2,0xd9c3a5,0x4a5560,{flat:1});
 bld(X+14,Zc-36,X+36,Zc-20,7.5,0xd5d0c5,0x3e4a55,{S:[[X+25,3,0,3.2]],N:[[X+20,1.8,4.6,6.4],[X+30,1.8,4.6,6.4]],E:[[Zc-28,2.2,0,2.7]],W:[[Zc-28,2.2,0,2.7]]},.5,false);
 vis(X-30,g-.3,Zc-18,X+36,g+.07,Zc+4,0xc9c6bd);
 for(const hx of[X-12,X+16]){addBox(hx-.12,g-.2,Zc-8,hx+.12,g+3.2,Zc-7.7,0x3a3f45);vis(hx-.6,g+2.9,Zc-8.4,hx+.6,g+3.7,Zc-8.2,0xf4efe6);}
 bld2(X-44,Zc+12,X-22,Zc+23,3,0xf0c9b8,0x4a5560,{flat:1});bld2(X-12,Zc+16,X+10,Zc+27,3,0xbfd8e8,0x4a5560,{flat:1});bld2(X+22,Zc+6,X+44,Zc+17,3,0xd6e8c4,0x4a5560,{flat:1});
 for(const[x,z,r]of[[X-32,Zc+34,0],[X-20,Zc+34,0],[X+2,Zc+38,0],[X+50,Zc+28,1],[X+56,Zc-6,1]])car(x,z,r);
 for(let i=0;i<6;i++)cyl(X-50+i*16,Zc+44,.12,5.2,0x3a3f45,0xffe9a8);}
/* ---- 軍事基地（南の島）：塀と門、格納庫2棟、兵舎、2階建ての司令部、見張り塔4基、コンテナ、ヘリポート、レーダー ---- */
{const Z=ZN('mil'),X=Z.x,Zc=Z.z,g=Z.h,ww=0xb0aca2,wh=g+2.6,L=X-118,Rr=X+118,T0=Zc-50,B=Zc+50;
 vis(X-112,g-.3,Zc-46,X+112,g+.04,Zc+46,0x9b9a95);
 addBox(L,g-.6,T0,X-96,wh,T0+.5,ww);addBox(X-82,g-.6,T0,X+92,wh,T0+.5,ww);addBox(X+106,g-.6,T0,Rr,wh,T0+.5,ww);addBox(L,g-.6,B-.5,Rr,wh,B,ww);
 addBox(L,g-.6,T0,L+.5,wh,B,ww);addBox(Rr-.5,g-.6,T0,Rr,wh,B,ww);
 for(const hx of[X-58,X+50])bld(hx-17,Zc-6,hx+17,Zc+20,10,0x8d99a6,0x55606a,{N:[[hx,16,0,7.5]],S:[[hx-10,2.4,0,2.8]],E:[[Zc+7,2.4,0,2.8]],W:[[Zc+7,2.4,0,2.8]]},.5,false);
 for(const[bx,bz]of[[X-90,Zc-30],[X-60,Zc-30],[X+20,Zc-32]])bld(bx-10,bz-4,bx+10,bz+4,3.6,0x5a4630,0x4a3020,{N:[[bx-4,1.6,0,2.4],[bx+4,1.6,1.1,2.2]],S:[[bx,1.6,1.1,2.2],[bx+6,1.6,1.1,2.2]],E:[[bz,1.6,0,2.4]]});
 bld2(X+84,Zc+22,X+108,Zc+38,2,0xbdb8ad,0x3e4a55,{flat:1});
 for(const[x,z]of[[L+6,T0+6],[Rr-6,T0+6],[L+6,B-6],[Rr-6,B-6]])wtower(x,z,6.5);
 for(const[x,z,r,n]of[[X-14,Zc+34,0,2],[X-2,Zc+34,0,1],[X+10,Zc+30,1,1],[X+24,Zc+36,0,2],[X-98,Zc+20,1,2],[X-104,Zc+36,0,1],[X+70,Zc-34,0,1],[X-30,Zc-36,1,1]])cont(x,z,r,n);
 vis(X+60,g-.3,Zc+28,X+76,g+.08,Zc+44,0xb9b5ab);vis(X+66.8,g-.3,Zc+31,X+69.2,g+.1,Zc+41,0xf4efe6);vis(X+62.5,g-.3,Zc+35,X+73.5,g+.1,Zc+37,0xf4efe6);
 cyl(X+100,Zc-26,3.6,5,0xd9dde1,0xb7bcc2);cyl(X+100,Zc-40,.4,9,0x7d8790,0xc9ccd1);
 for(const[x,z]of[[X-30,Zc-14],[X+10,Zc-14],[X-80,Zc+2],[X+86,Zc+4]]){const h=g;for(let a=0;a<6;a++){const c=Math.cos(a*1.047)*2.6,sn=Math.sin(a*1.047)*2.6,q=.9;addBox(x+c-q,h-.4,z+sn-q,x+c+q,h+1.05,z+sn+q,0xc9a86a);}}}
/* ---- 村：家4〜6軒（平屋と2階建て）、小屋、干し草、柵 ---- */
for(const k of['v1','v2','v3','v4','v5']){const Z=ZN(k),X=Z.x,Zc=Z.z,g=Z.h;let s0=(X*7+Zc*3)|0;const rr=()=>((s0=(s0*9301+49297)%233280)<0?-s0:s0)/233280;
 const n=4+Math.floor(rr()*3);for(let i=0;i<n;i++){const a=i/n*6.283+rr()*.5,d=17+rr()*8,cx=X+Math.cos(a)*d,cz=Zc+Math.sin(a)*d,w=8+rr()*3,dd=7.5+rr()*2,two=rr()<.4;
  const X0=cx-w/2,X1=cx+w/2,Z0=cz-dd/2,Z1=cz+dd/2,wc=WALL[(i+k.length)%5],rc=ROOF[i%4];
  if(two&&dd>=8)bld2(X0,Z0,X1,Z1,2,wc,rc);else{const fz=Math.sin(a)>0,ops={N:[[cx,1.6,1.15,2.3]],S:[[cx,1.6,1.15,2.3]],E:[[cz,1.6,1.15,2.3]],W:[[cz,1.6,1.15,2.3]]};(fz?ops.N:ops.S)[0]=[cx,2.2,0,2.6];bld(X0,Z0,X1,Z1,4.2,wc,rc,ops);}}
 bld(X-3,Zc-3,X+3,Zc+2,3,0x8b5a2b,0x4a3020,{S:[[X,2,0,2.4]]});
 for(let i=0;i<5;i++){const a=rr()*6.283,d=8+rr()*6,x=X+Math.cos(a)*d,z=Zc+Math.sin(a)*d,gy=H(x,z);addBox(x-.8,gy-.2,z-.6,x+.8,gy+1.1,z+.6,0xe0b84a);}
 const fc=0x8b5a2b;for(let i=0;i<8;i++){const a=i/8*6.283,x=X+Math.cos(a)*34,z=Zc+Math.sin(a)*34,gy=H(x,z),rot=Math.abs(Math.cos(a))>.7;if(i%3===2)continue;
  rot?addBox(x-.06,gy-.3,z-4,x+.06,gy+1.05,z+4,fc):addBox(x-4,gy-.3,z-.06,x+4,gy+1.05,z+.06,fc);}}
/* ---- 橋：本島と軍事基地の島をつなぐ。橋げた・手すり・橋脚・街灯 ---- */
for(const[bx,za,zb]of BRIDGES){const y=DECK,c=0xb0aca2;addBox(bx-4.2,y-.8,za,bx+4.2,y,zb,c);vis(bx-3,y-.79,za,bx+3,y+.02,zb,0x4a4d52);
 addBox(bx-4.2,y,za,bx-3.9,y+1.1,zb,c);addBox(bx+3.9,y,za,bx+4.2,y+1.1,zb,c);
 for(let z=za+14;z<zb-8;z+=18){addBox(bx-2.2,-7,z-1.3,bx+2.2,y-.8,z+1.3,0x9b9a95);}
 for(let z=za+6;z<zb;z+=24){vis(bx-4.1,y+1.1,z-.08,bx-3.95,y+5.2,z+.08,0x3a3f45);vis(bx-4.1,y+5.1,z-.25,bx-3.3,y+5.3,z+.25,0xffe9a8);}}
/* ---- ガラ山の電波塔と小屋 ---- */
{const Z=ZN('tower'),X=Z.x,Zc=Z.z,g=Z.h;cyl(X+2,Zc-2,.45,30,0x9aa3ad,0xd64541);for(const[dx,dz]of[[-1,-1],[1,-1],[-1,1],[1,1]]){const gy=g;vis(X+2+dx*1.8-.1,gy,Zc-2+dz*1.8-.1,X+2+dx*1.8+.1,gy+14,Zc-2+dz*1.8+.1,0x9aa3ad);}
 bld(X-8,Zc+2,X-2,Zc+8,3,0xbdb8ad,0x3e4a55,{N:[[X-5,1.6,0,2.4]],E:[[Zc+5,1.4,1.1,2.2]]},.4,false);}
/* ---- 採石場：くぼみの底に重機（箱）とコンテナ、石の山 ---- */
{const X=QRY.x,Zc=QRY.z,g=H(X,Zc);cont(X+12,Zc-8,1,1);cont(X-14,Zc+10,0,2);
 {const x=X-6,z=Zc-10,y=H(x,z);addBox(x-1.6,y,z-2.6,x+1.6,y+1.6,z+2.6,0xf2b705);addBox(x-1.4,y+1.6,z-1,x+1.4,y+3.2,z+1.6,0xe0a800);vis(x-.3,y+2.4,z-6,x+.3,y+2.9,z-1,0xf2b705);}
 for(let i=0;i<10;i++){const a=i*2.1,d=6+(i*7)%22,x=X+Math.cos(a)*d,z=Zc+Math.sin(a)*d,gy=H(x,z),q=.7+(i%3)*.5;addBox(x-q,gy-.3,z-q,x+q,gy+q*1.3,z+q,0x9c968c);}}
'''
CUT("/* ---- にぎわい住宅街：", "cyl(X+8.5,Zc-8.5,2.4,.9,0xb9b5ab);cyl(X+8.5,Zc-8.5,.5,2.2,0xb9b5ab,0x7fd3ff);}", "")
R("/* 野原の花 */", NEWB + "/* 野原の花 */")

# ---------- 木と岩：数を増やし、地域の重みを新しい地域に ----------
R("for(let i=0;i<380;i++){const s=i<190?spot(1.9,9,[0,.55,.45,1,.35,.4,.2]):spot(1.9,9,[0,0,0,1,0,0,0]);",
  "for(let i=0;i<900;i++){const s=i<420?spot(1.9,9,[0,.4,.2,.25,.15,1,.75,.3,.06,.35]):spot(1.9,9,[0,0,0,0,0,1,.45,0,0,0]);")
R("const pine=i>=190&&i%3===0;", "const pine=(i>=420&&i%3===0)||(regAt(x,z)===6&&i%2===0);")
R("for(let i=0;i<80;i++){const s=spot(3,9);if(!s)continue;", "for(let i=0;i<200;i++){const s=spot(3,9,[0,.4,.3,.5,.2,.7,1,.3,.25,.5]);if(!s)continue;")

# ---------- 草：範囲と、生やさない拠点 ----------
R("const OCC=new Uint8Array(760*600);", "const OW=MB.x1-MB.x0,OH=MB.z1-MB.z0,OCC=new Uint8Array(OW*OH);")
R("function occMark(x0,z0,x1,z1){const i0=Math.max(0,Math.floor(x0+380)),i1=Math.min(759,Math.floor(x1+380)),j0=Math.max(0,Math.floor(z0+300)),j1=Math.min(599,Math.floor(z1+300));for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)OCC[j*760+i]=1;}",
  "function occMark(x0,z0,x1,z1){const i0=Math.max(0,Math.floor(x0-MB.x0)),i1=Math.min(OW-1,Math.floor(x1-MB.x0)),j0=Math.max(0,Math.floor(z0-MB.z0)),j1=Math.min(OH-1,Math.floor(z1-MB.z0));for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)OCC[j*OW+i]=1;}\n/* 舗装の道路にも草を生やさない */\nfor(const r of ROADS){if(r[5])continue;const L=Math.hypot(r[2]-r[0],r[3]-r[1]),h=r[4]/2;for(let t=0;t<=L;t+=1){const x=r[0]+(r[2]-r[0])*t/L,z=r[1]+(r[3]-r[1])*t/L;occMark(x-h,z-h,x+h,z+h);}}")
R("const oi=Math.floor(x+380),oj=Math.floor(z+300);if(oi<0||oj<0||oi>=760||oj>=600||OCC[oj*760+oi])continue;",
  "const oi=Math.floor(x-MB.x0),oj=Math.floor(z-MB.z0);if(oi<0||oj<0||oi>=OW||oj>=OH||OCC[oj*OW+oi])continue;")
R("(Z.n==='セヴェル港'||Z.n==='ドレヴニ遺跡')", "Z.nog")
R("const GRC=[0x45542a,0x48562a,0x525a30,0x3c4a24,0x45542a,0x46542a,0x4c5432];", "const GRC=[0x45542a,0x4c582c,0x48562a,0x525a30,0x45542a,0x3c4a24,0x4a522e,0x46542a,0x4c5432,0x505a2e];")

# ---------- 当たり判定を速く：障害物を16mマスに振り分け ----------
R("const PR=.42;", """const PR=.42,OGS=16,EMPTY=[];let OG=null;
/* 障害物を16mマスに振り分けて、近くのものだけ調べる（フィールドが広く障害物が多いので） */
function obsAt(x,z){if(!OG){OG=new Map();for(const b of obs){if(!b[6])continue;const i0=Math.floor((b[0]-1)/OGS),i1=Math.floor((b[3]+1)/OGS),j0=Math.floor((b[2]-1)/OGS),j1=Math.floor((b[5]+1)/OGS);
  for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){const k=i*4096+j;let c=OG.get(k);if(!c)OG.set(k,c=[]);c.push(b);}}}
 return OG.get(Math.floor(x/OGS)*4096+Math.floor(z/OGS))||EMPTY;}""")
R("function moveActor(a,dx,dz,dt){const p=a.pos;p.x+=dx;p.z+=dz;const feet=p.y,head=feet+1.8;\n for(const b of obs){",
  "function moveActor(a,dx,dz,dt){const p=a.pos;p.x+=dx;p.z+=dz;const feet=p.y,head=feet+1.8,near=obsAt(p.x,p.z);\n for(const b of near){")
R(" if(coastD(p.x,p.z)<-4){", " if(coastD(p.x,p.z)<-4&&!onBridge(p)){")
R(" for(const b of obs){if(b[6]&&b[4]<=feet+.5&&b[4]>gy", " for(const b of near){if(b[6]&&b[4]<=feet+.5&&b[4]>gy")

# ---------- ブルーゾーン：広いフィールドに合わせる ----------
R("const PH=[[30,24,220,1],[22,18,140,2],[16,15,80,4],[12,12,40,6],[10,10,14,8],[8,10,0,10]];",
  "const PH=[[60,40,400,1],[45,30,230,2],[35,25,125,4],[25,20,60,6],[18,15,22,8],[12,12,0,10]];")
R("function landSpot(){for(let k=0;k<300;k++){const x=-340+Math.random()*680,z=-260+Math.random()*520;\n if(coastD(x,z)>30&&H(x,z)>1.6&&",
  "function landSpot(){for(let k=0;k<400;k++){const x=-520+Math.random()*1040,z=-500+Math.random()*1150;\n if(coastD(x,z)>30&&H(x,z)>1.6&&regAt(x,z)!==8&&Math.hypot(x-QRY.x,z-QRY.z)>QRY.r+10&&")
R("function stormReset(){st={cx:0,cz:0,r:450,ph:0,t:0,mode:0,from:null,to:null,tick:0,fin:landSpot()};st.to=nextC(0,0,450,PH[0][2]);}",
  "function stormReset(){st={cx:0,cz:40,r:820,ph:0,t:0,mode:0,from:null,to:null,tick:0,fin:landSpot()};st.to=nextC(0,40,820,PH[0][2]);}")
R("function freeSpot(m){for(let k=0;k<300;k++){const x=-350+Math.random()*700,z=-270+Math.random()*540;",
  "function freeSpot(m){for(let k=0;k<400;k++){const x=MB.x0+Math.random()*(MB.x1-MB.x0),z=MB.z0+Math.random()*(MB.z1-MB.z0);")
R("function pickWp(){const c=st.to,r=Math.max(4,c.r*.85),an=Math.random()*6.283,d=Math.sqrt(Math.random())*r;return[c.x+Math.cos(an)*d,c.z+Math.sin(an)*d];}",
  "function pickWp(){const c=st.to,r=Math.max(4,c.r*.85);for(let k=0;k<12;k++){const an=Math.random()*6.283,d=Math.sqrt(Math.random())*r,x=c.x+Math.cos(an)*d,z=c.z+Math.sin(an)*d;if(coastD(x,z)>6||k===11)return[x,z];}}")

# ---------- 武器・アイテム：半分以上は建物の中（各階の床）に置く ----------
R("function dropGun(t,x,z,mag,res){fg.push({t,x,z,y:H(x,z),", "function dropGun(t,x,z,mag,res,y){fg.push({t,x,z,y:y==null?H(x,z):y,")
R("dropGun(P.cur,P.pos.x+Math.cos(a)*.9,P.pos.z+Math.sin(a)*.9,s.mag,s.res);", "dropGun(P.cur,P.pos.x+Math.cos(a)*.9,P.pos.z+Math.sin(a)*.9,s.mag,s.res,P.pos.y);")
R("if(Math.random()<.5)dropGun(rndGun(),t.pos.x,t.pos.z);", "if(Math.random()<.5)dropGun(rndGun(),t.pos.x,t.pos.z,null,null,t.pos.y);")
R("for(let i=0;i<ITD.length*1.7;i++){const s=freeSpot(10);pks.push({t:ITD[i%ITD.length],x:s[0],y:H(s[0],s[1]),z:s[1],on:true});}",
  "const inB=()=>{const L=LOOTP[Math.random()*LOOTP.length|0];return[L[0]+(Math.random()-.5)*2,L[1]+.02,L[2]+(Math.random()-.5)*2];};\n  for(let i=0;i<ITD.length*3.2;i++){const t=ITD[i%ITD.length];if(i%5<3){const q=inB();pks.push({t,x:q[0],y:q[1],z:q[2],on:true});}else{const s=freeSpot(10);pks.push({t,x:s[0],y:H(s[0],s[1]),z:s[1],on:true});}}")
R("fgInit();fg=[];for(let i=0;i<80;i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}",
  "fgInit();fg=[];for(let i=0;i<150;i++){const q=inB();dropGun(rndGun(),q[0],q[2],null,null,q[1]);}for(let i=0;i<60;i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}")
R("const m=new T.InstancedMesh(geo,A.ok?gunMat():new T.MeshLambertMaterial({color:0x444a55}),80);", "const m=new T.InstancedMesh(geo,A.ok?gunMat():new T.MeshLambertMaterial({color:0x444a55}),160);")
R("if(c[f.t]>=80)continue;", "if(c[f.t]>=160)continue;")
R("fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.22,blending:T.AdditiveBlending,depthWrite:false,fog:false}),240);for(let i=0;i<240;i++)",
  "fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.22,blending:T.AdditiveBlending,depthWrite:false,fog:false}),480);for(let i=0;i<480;i++)")
R("pkM=PK_GEO.map(g=>{const m=new T.InstancedMesh(g,mat,150);", "pkM=PK_GEO.map(g=>{const m=new T.InstancedMesh(g,mat,260);")
R("if(n[p.t]>=150)continue;", "if(n[p.t]>=260)continue;")

# ---------- ミニマップ・メニュー・既定値 ----------
R("ZONES.forEach(Z=>{c.fillStyle=Z.mc;", "ZONES.forEach(Z=>{if(Z.pad||/^v|tower/.test(Z.k))return;c.fillStyle=Z.mc;")
R("const a=now*.00006;cam.position.set(Math.cos(a)*380,140,Math.sin(a)*320);cam.lookAt(0,0,0);", "const a=now*.00005;cam.position.set(Math.cos(a)*720,280,40+Math.sin(a)*640);cam.lookAt(0,0,40);")
R("let S={bots:15,", "let S={bots:25,")
R("<p class=\"sub\">v0.1 リアル寄りのバトロワ・FPS／TPS切り替え</p>", "<p class=\"sub\">v0.2 専用フィールド（本島＋軍事基地の島）・FPS／TPS切り替え</p>")

open(P, 'w', encoding='utf-8').write(s)
print('patch3 ok', len(s))
