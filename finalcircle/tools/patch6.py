# ファイナルサークル その6：銃16種、市街地ステージ（狭く建物が密集）、銃ごとの銃声
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: raise SystemExit(f'found {n} (want {cnt}): {old[:100]!r}')
    s = s.replace(old, new)
def INS_BEFORE(marker, text, cnt=1):
    R(marker, text + marker, cnt)

# =====================================================================
# ステージ切り替え（メニューで選ぶ。切り替えるとページを読み直して作り直す）
# =====================================================================
R("let S={bots:25,q:'mid',sh:1,md:1,pf:0,fs:1,view:'tps'};", "let S={bots:25,q:'mid',sh:1,md:1,pf:0,fs:1,view:'tps',stage:'island'};")
R("const save=()=>{try{localStorage.setItem('finalcircle',JSON.stringify(S))}catch(e){}};",
  "const save=()=>{try{localStorage.setItem('finalcircle',JSON.stringify(S))}catch(e){}};\n/* ステージ：island＝ノヴァ島（広い）、city＝市街地（狭く建物が密集） */\nconst STG=S.stage==='city'?'city':'island',CITY_ON=STG==='city';")
R("const ISL=680;", "const ISL=CITY_ON?235:680;")
R("const MB={x0:-640,x1:640,z0:-620,z1:680};", "const MB=CITY_ON?{x0:-240,x1:240,z0:-240,z1:240}:{x0:-640,x1:640,z0:-620,z1:680};\n/* 市街地の島：角の丸い正方形（半分の幅215m・角の半径50m） */\nconst CTY={h:215,r:50};function cityD(x,z){const qx=Math.abs(x)-(CTY.h-CTY.r),qz=Math.abs(z)-(CTY.h-CTY.r);return -(Math.hypot(Math.max(qx,0),Math.max(qz,0))+Math.min(Math.max(qx,qz),0)-CTY.r);}")
R("function regAt(x,z){const i=", "function regAt(x,z){if(CITY_ON){if(cityD(x,z)<0)return 0;if(Math.abs(x)<60&&Math.abs(z)<60)return 5;return z>125?4:x<0?(z<0?1:3):(z<0?2:3);}const i=")
R("function coastD(x,z){let fx=", "function coastD(x,z){if(CITY_ON){const d=cityD(x,z);return d>127?127:d<-127?-127:d;}let fx=")
R("const REG=[null,{n:'ストロイ'", "const REG=CITY_ON?[null,{n:'旧市街',x:-90,z:-150,c:0x76766c,mc:'#76766c',t:0xe6e2d4},{n:'商業地区',x:90,z:-150,c:0x7a7a72,mc:'#7a7a72',t:0xe6e2d4},{n:'住宅地区',x:-150,z:80,c:0x6e7458,mc:'#6e7458',t:0xe6e2d0},{n:'港湾地区',x:0,z:175,c:0x7c7c74,mc:'#7c7c74',t:0xe4e2d8},{n:'中央広場',x:0,z:-8,c:0x86847a,mc:'#86847a',t:0xe8e4d8}]:[null,{n:'ストロイ'")
R("const HX=-60,HZ=-452;", "const HX=CITY_ON?1e5:-60,HZ=CITY_ON?1e5:-452;")
R("const MTN={x:420,z:40,h:48,s:62},QRY={x:290,z:190,r:44,d:13};", "const MTN=CITY_ON?{x:0,z:0,h:0,s:1}:{x:420,z:40,h:48,s:62},QRY=CITY_ON?{x:1e5,z:1e5,r:-100,d:0}:{x:290,z:190,r:44,d:13};")
R("const ZONES=[{k:'farm',", "const ZONES=CITY_ON?[{k:'city',n:'市街地',x:0,z:0,r:192,h:4,mc:'#7a7a74',dirt:.55,nog:1}]:[{k:'farm',")
R("const BRIDGES=[[", "const BRIDGES=CITY_ON?[]:[[")
R("const ROADS=[];{const path=(pts,w,ty)=>{for(let i=0;i<pts.length-1;i++)ROADS.push([pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,ty]);};",
  "const ROADS=[];if(CITY_ON){/* 市街地：格子の通り（40mごと）と外周の環状道路 */for(let k=-120;k<=120;k+=40){ROADS.push([-126,k,126,k,8,0],[k,-126,k,126,8,0]);}for(const q of[-134,134])ROADS.push([-134,q,134,q,7,0],[q,-134,q,134,7,0]);}\nelse{const path=(pts,w,ty)=>{for(let i=0;i<pts.length-1;i++)ROADS.push([pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,ty]);};")
R("const MEAD=[{x:-170,z:40,r:40},", "const MEAD=CITY_ON?[]:[{x:-170,z:40,r:40},")
R("{const g=new T.PlaneGeometry(1400,1400,250,250);g.rotateX(-Math.PI/2);g.translate(0,0,30);", "{const g=CITY_ON?new T.PlaneGeometry(700,700,150,150):new T.PlaneGeometry(1400,1400,250,250);g.rotateX(-Math.PI/2);if(!CITY_ON)g.translate(0,0,30);")
# ばらまきの家・小物は島だけ（市街地は建物の後に置く）
R("for(let i=0;i<38;i++){const s=spot(9,26,WH);", "for(let i=0;i<(CITY_ON?0:38);i++){const s=spot(9,26,WH);")
for a, b in [("for(let i=0;i<150;i++){const s=spot(1.4,12);", "for(let i=0;i<(CITY_ON?0:150);i++){const s=spot(1.4,12);"),
             ("for(let i=0;i<64;i++){const s=spot(2.6,12);", "for(let i=0;i<(CITY_ON?0:64);i++){const s=spot(2.6,12);"),
             ("for(let i=0;i<72;i++){const s=spot(3.2,12);", "for(let i=0;i<(CITY_ON?0:72);i++){const s=spot(3.2,12);"),
             ("for(let i=0;i<110;i++){const s=spot(2.4,12);", "for(let i=0;i<(CITY_ON?0:110);i++){const s=spot(2.4,12);"),
             ("for(let i=0;i<42;i++){const s=spot(2.2,12);", "for(let i=0;i<(CITY_ON?0:42);i++){const s=spot(2.2,12);")]:
    R(a, b)
# 島の拠点は島ステージだけ。logs は外へ
R("\nconst logs=[];\n", "\n")
INS_BEFORE("/* ---- のどか農場：", "const logs=[],PARKT=[]; /* PARKT：市街地の公園・街路樹の位置 */\nif(!CITY_ON){\n")
INS_BEFORE("/* ---------- 専用フィールドの拠点 ---------- */", "}\n")
INS_BEFORE("/* ---- ゴロドク（中央の町）：", "if(!CITY_ON){\n")
CITY = r'''}
/* ---------- 市街地ステージ：40mごとの格子の通り、6×6の街区に2〜4階建てのビルが密集。路地は幅3m、屋上に上れるビルもある ---------- */
else{const Z=ZN('city'),g=Z.h,A=0x4a4d52,SW=0xc9c6bd,BW=[0xd5d0c5,0xd9c3a5,0xbdb8ad,0xf2e6d0,0xc7a17a,0xbfd8e8,0xf0c9b8,0xd6e8c4],BRF=[0x4a5560,0x3e4a55,0x55606a];
 let s0=20261211;const rr=()=>((s0=(s0*16807)%2147483647)/2147483647);
 for(let k=-120;k<=120;k+=40){vis(-126,g-.3,k-4,126,g+.05,k+4,A);vis(k-4,g-.3,-126,k+4,g+.05,126,A);}
 const B=(x0,z0,x1,z1,n,roof)=>{bld2(x0,z0,x1,z1,n,BW[(rr()*BW.length)|0],BRF[(rr()*3)|0],{flat:1,roof});};
 for(let i=0;i<6;i++)for(let j=0;j<6;j++){const x0=-116+i*40,z0=-116+j*40,x1=x0+32,z1=z0+32,cx=x0+16,cz=z0+16;vis(x0,g-.3,z0,x1,g+.1,z1,SW);
  const t=rr(),plaza=(i===2||i===3)&&(j===2||j===3);
  if(plaza){ /* 中央広場：噴水・低い塀（しゃがんで隠れる）・ベンチ・街路樹 */
   if(i===2&&j===2){bld2(x0+3,z0+3,x1-3,z1-3,4,0xbdb8ad,0x3e4a55,{flat:1,roof:1});}
   else if(i===3&&j===3){cyl(cx,cz,3.2,.9,0xb9b5ab);cyl(cx,cz,.6,2.4,0xb9b5ab,0x7fd3ff);for(const[dx,dz]of[[-10,-10],[10,-10],[-10,10],[10,10]])PARKT.push([cx+dx,cz+dz]);
    for(const[a0,b0,a1,b1]of[[-13,-4,-11,4],[11,-4,13,4],[-4,-13,4,-11],[-4,11,4,13]])addBox(cx+a0,g,cz+b0,cx+a1,g+1.05,cz+b1,0xb0aca2);}
   else{for(let k=0;k<5;k++){const x=x0+4+k*6;addBox(x-.8,g,cz-6,x+.8,g+1,cz-5.4,0x7d5a3c);addBox(x-.8,g,cz+5.4,x+.8,g+1,cz+6,0x7d5a3c);}PARKT.push([cx-9,cz],[cx+9,cz],[cx,cz-11],[cx,cz+11]);cont(cx,cz,0,1);}
   continue;}
  if(t<.62){ /* 4棟が路地をはさんで建つ */
   const m=1.2,al=1.6;B(x0+m,z0+m,cx-al,cz-al,2+(rr()*3|0),rr()<.35);B(cx+al,z0+m,x1-m,cz-al,2+(rr()*3|0),rr()<.35);B(x0+m,cz+al,cx-al,z1-m,2+(rr()*3|0),rr()<.35);B(cx+al,cz+al,x1-m,z1-m,2+(rr()*3|0),rr()<.35);
   if(rr()<.5){const x=cx+(rr()-.5)*2;addBox(x-.6,g,cz-1.2,x+.6,g+1.2,cz,0x6b7d8c);}}
  else if(t<.74){ /* 細長いビル2棟 */
   B(x0+1.2,z0+1.2,x1-1.2,z0+13,3+(rr()*2|0),true);B(x0+1.2,z0+17,cx-1.6,z1-1.2,2,false);for(let k=0;k<3;k++){const x=cx+3+k*4;addBox(x-.7,g,z1-6,x+.7,g+1.4,z1-4.6,0xb5793a);}}
  else if(t<.84){ /* 公園 */
   for(let k=0;k<6;k++)PARKT.push([x0+5+(k%3)*11,z0+8+(k/3|0)*16]);for(let k=0;k<4;k++){const x=x0+6+k*7;addBox(x-1.6,g,cz-.4,x+1.6,g+.9,cz+.4,0x3f8f3a);}cyl(cx,cz+8,.12,4.5,0x3a3f45,0xffe9a8);}
  else if(t<.93){ /* 駐車場：車と低い塀 */
   for(let k=0;k<6;k++)car(x0+5+k*4.4,z0+8,1);for(let k=0;k<5;k++)car(x0+6+k*5,z1-8,1);addBox(x0+1,g,cz-.3,x1-1,g+1,cz+.3,0xb0aca2);}
  else{ /* 工事現場：柱と床だけの建物、コンテナ、土のう */
   const fy=[g+3.2,g+6.4];for(let a=0;a<4;a++)for(let b=0;b<4;b++)addBox(x0+3+a*8.5-.3,g-.3,z0+3+b*8.5-.3,x0+3+a*8.5+.3,g+9.4,z0+3+b*8.5+.3,0xbdb8ad);
   addBox(x0+2.5,fy[0]-.3,z0+2.5,x1-2.5,fy[0],cz,0xb0aca2);addBox(x0+2.5,fy[1]-.3,cz,x1-2.5,fy[1],z1-2.5,0xb0aca2);stairsX(x1-2.5+Math.ceil(3.2/.3)*.32-.32,cz-4,1.4,g,fy[0],-1);
   cont(x0+8,z1-6,0,2);for(let a=0;a<5;a++){const x=cx-6+a*3;addBox(x-1.4,g-.3,z1-3.2,x+1.4,g+1.05,z1-2.4,0xc9a86a);}}}
 /* 外周：北は長屋、東西は集合住宅と家、南は港（倉庫・コンテナ・桟橋） */
 for(let x=-128;x<=112;x+=16){B(x+1,-170,x+15,-158,2,false);used.push([x+8,-164,9]);if(x%32===0){B(x+2,-196,x+14,-184,1+(rr()*2|0)+1,false);used.push([x+8,-190,8]);}}
 for(const sx of[-1,1])for(let z=-112;z<=96;z+=26){const xa=sx>0?142:-172,xb=xa+30;if(rr()<.75){B(xa,z,xb,z+14,3,rr()<.4);used.push([xa+15,z+7,18]);}else{for(let k=0;k<3;k++)car(xa+5+k*9,z+7,1);used.push([xa+15,z+7,16]);}}
 {const zc=168;for(const wx of[-110,-40,40,110])if(Math.abs(wx)<120){bld(wx-18,zc-10,wx+18,zc+10,8,0x8d99a6,0x55606a,{N:[[wx,10,0,6]],S:[[wx-8,2.4,0,2.8]],E:[[zc,2.4,0,2.8]],W:[[zc,2.4,0,2.8]]},.5,false);used.push([wx,zc,22]);}
  for(const[x,z,r,n]of[[-75,150,0,2],[-75,186,0,1],[0,150,1,2],[8,186,0,1],[75,152,0,1],[75,184,1,2],[-150,150,1,1],[150,152,0,2]]){cont(x,z,r,n);used.push([x,z,5]);}
  for(const px of[-80,0,80]){const z0=196,z1=246,y=g+.15;addBox(px-2,y-.4,z0,px+2,y,z1,0x8b6a43);for(let z=z0+4;z<z1;z+=7){addBox(px-2.1,-3.5,z-.3,px-1.5,y-.4,z+.3,0x5a4630);addBox(px+1.5,-3.5,z-.3,px+2.1,y-.4,z+.3,0x5a4630);}}}
 /* 通りの街灯と、外周の小物 */
 for(let k=-100;k<=60;k+=40)for(const q of[-120,-80,-40,0,40,80,120]){cyl(k+20,q+4.8,.12,5.2,0x3a3f45,0xffe9a8);}
 for(let i=0;i<40;i++){const s2=spot(1.4,14);if(!s2)continue;const[x,z]=s2,h=H(x,z),q=.65;addBox(x-q,h-.3,z-q,x+q,h+1,z+q,0xb5793a);}
 for(let i=0;i<30;i++){const s2=spot(2.4,14);if(!s2)continue;const[x,z]=s2,h=H(x,z),rot=rnd()<.5,a=rot?.32:1.6,b=rot?1.6:.32;addBox(x-a,h-.5,z-b,x+a,h+1.05,z+b,0xc9a86a);}
 for(let i=0;i<14;i++){const s2=spot(3.2,14);if(!s2)continue;const[x,z]=s2,h=H(x,z),rot=rnd()<.5,a=rot?.22:2.3,b=rot?2.3:.22;addBox(x-a,h-.6,z-b,x+a,h+2.5,z+b,0xbdb8ad);}}
'''
INS_BEFORE("/* 野原の花 */", CITY)

# 屋上に上れるビル：屋根を穴あきの床にして、最上階から階段をもう1本。手すり壁は撃ち合いの遮蔽になる
R(" if(rs)roofG(X0,Z0,X1,Z1,top,rc,wc,", " if(rs==='open'){}\n else if(rs)roofG(X0,Z0,X1,Z1,top,rc,wc,")
R("const fl=bld(X0,Z0,X1,Z1,FH*n,wc,rc,ops,t,o.flat?false:undefined);\n for(let k=0;k<n-1;k++){const y=fl+FH*k,lane=k%2,lx=sx+lane*lw,ys=fl+FH*(k+1);",
  "const fl=bld(X0,Z0,X1,Z1,FH*n,wc,rc,ops,t,o.roof?'open':o.flat?false:undefined);\n for(let k=0;k<(o.roof?n:n-1);k++){const y=fl+FH*k,lane=k%2,lx=sx+lane*lw,ys=fl+FH*(k+1),ex=k===n-1?-.4:t;")
R("  if(lx>X0+t+.01)addBox(X0+t,yb,Z0+t,lx,ys,Z1-t,fc);addBox(lx+lw,yb,Z0+t,X1-t,ys,Z1-t,fc);addBox(lx,yb,Z0+t,lx+lw,ys,hz0,fc);addBox(lx,yb,hz1,lx+lw,ys,Z1-t,fc);\n  LOOTP.push([X1-2,ys,cz]);}",
  "  const rf=k===n-1?rc:fc;if(lx>X0+ex+.01)addBox(X0+ex,yb,Z0+ex,lx,ys,Z1-ex,rf);addBox(lx+lw,yb,Z0+ex,X1-ex,ys,Z1-ex,rf);addBox(lx,yb,Z0+ex,lx+lw,ys,hz0,rf);addBox(lx,yb,hz1,lx+lw,ys,Z1-ex,rf);\n  LOOTP.push([X1-2,ys,cz]);}\n if(o.roof){const y=fl+FH*n,pc=0x9c968c,q=.3,e=.4;addBox(X0-e,y,Z0-e,X1+e,y+1.1,Z0-e+q,pc);addBox(X0-e,y,Z1+e-q,X1+e,y+1.1,Z1+e,pc);addBox(X0-e,y,Z0-e+q,X0-e+q,y+1.1,Z1+e-q,pc);addBox(X1+e-q,y,Z0-e+q,X1+e,y+1.1,Z1+e-q,pc);}")
# 木：市街地は公園と街路樹、外周に少し
R("for(let i=0;i<900;i++){const s=i<420?", "for(const[x,z]of PARKT){const h=H(x,z),th=3.4+rnd(),k=1+rnd()*.4;trunk.push([x,h-.3,z,2.4,th+.3,2.4,rnd()*6.28,0x6b4a2b]);crownA.push([x,h+th*.55,z,k,k,k,rnd()*6.28,0xffffff]);obs.push([x-.55,h-1,z-.55,x+.55,h+th,z+.55,1]);}\n for(let i=0;i<(CITY_ON?70:900);i++){const s=i<420?")
R(" {const Z=ZN('saw');for(let i=0;i<46;i++)", " {const Z=ZN('saw');if(Z)for(let i=0;i<46;i++)")
R("for(let i=0;i<200;i++){const s=spot(3,9,", "for(let i=0;i<(CITY_ON?20:200);i++){const s=spot(3,9,")
# 遮蔽地点：中にいるかの判定を近くの障害物だけに（市街地は障害物が多いので）
R("{const inside=(x,z,gy)=>obs.some(b=>b[6]&&x>b[0]-.35&&x<b[3]+.35&&z>b[2]-.35&&z<b[5]+.35&&b[4]>gy+.4);",
  "{const inside=(x,z,gy)=>obsAt(x,z).some(b=>b[6]&&x>b[0]-.35&&x<b[3]+.35&&z>b[2]-.35&&z<b[5]+.35&&b[4]>gy+.4);")
# ブルーゾーン・出現・落ちている物の数
R("const PH=[[60,40,400,1],[45,30,230,2],[35,25,125,4],[25,20,60,6],[18,15,22,8],[12,12,0,10]];",
  "const PH=CITY_ON?[[40,25,170,1],[30,20,95,2],[25,18,50,4],[20,15,22,6],[15,12,8,8],[10,10,0,10]]:[[60,40,400,1],[45,30,230,2],[35,25,125,4],[25,20,60,6],[18,15,22,8],[12,12,0,10]];")
R("function landSpot(){for(let k=0;k<400;k++){const x=-520+Math.random()*1040,z=-500+Math.random()*1150;",
  "function landSpot(){for(let k=0;k<400;k++){const x=CITY_ON?-150+Math.random()*300:-520+Math.random()*1040,z=CITY_ON?-150+Math.random()*300:-500+Math.random()*1150;")
R("function stormReset(){st={cx:0,cz:40,r:820,ph:0,t:0,mode:0,from:null,to:null,tick:0,fin:landSpot()};st.to=nextC(0,40,820,PH[0][2]);}",
  "function stormReset(){const c0=CITY_ON?0:40,r0=CITY_ON?320:820;st={cx:0,cz:c0,r:r0,ph:0,t:0,mode:0,from:null,to:null,tick:0,fin:landSpot()};st.to=nextC(0,c0,r0,PH[0][2]);}")
R("for(let i=0;i<240;i++){const q=inB();dropGun(rndGun(),q[0],q[2],null,null,q[1]);}for(let i=0;i<90;i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}",
  "for(let i=0;i<(CITY_ON?220:280);i++){const q=inB();dropGun(rndGun(),q[0],q[2],null,null,q[1]);}for(let i=0;i<(CITY_ON?30:100);i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}")
R("cam.position.set(Math.cos(a)*720,280,40+Math.sin(a)*640);cam.lookAt(0,0,40);", "if(CITY_ON){cam.position.set(Math.cos(a)*330,150,Math.sin(a)*330);cam.lookAt(0,0,0);}else{cam.position.set(Math.cos(a)*720,280,40+Math.sin(a)*640);cam.lookAt(0,0,40);}")
# メニュー
R(" <div class=\"opt\"><div>ボットの数", " <div class=\"opt\"><div>ステージ<small>切り替えると読み込み直す</small></div><div class=\"seg\" id=\"sSt\"></div></div>\n <div class=\"opt\"><div>ボットの数")
R("seg('sMd',[[1,'Vanguard'],[0,'仮モデル']],'md');", "seg('sSt',[['island','ノヴァ島（広い）'],['city','市街地（狭い・密集）']],'stage');$('sSt').addEventListener('click',()=>{if((S.stage==='city'?'city':'island')!==STG){$('ld').textContent='ステージを読み込み直しています…';setTimeout(()=>location.reload(),50);}});\nseg('sMd',[[1,'Vanguard'],[0,'仮モデル']],'md');")
R("<p class=\"sub\">v0.3 銃10種・グレネード・専用フィールド・FPS／TPS切り替え</p>", "<p class=\"sub\">v0.4 銃16種・市街地ステージ・銃ごとの銃声</p>")

# =====================================================================
# 銃を16種に（リボルバー・マシンピストル・グレネードランチャーはコードで作った形）
# =====================================================================
R("function pistolGun(){", r'''/* 形の部品を集めて長さ1に正規化した銃を作る（ハンドガン以外のコード製の銃にも使う） */
function normGun(parts){const g=mergeCol(parts);g.computeBoundingBox();const bb=g.boundingBox,c=bb.getCenter(new T.Vector3()),sz=bb.getSize(new T.Vector3());g.translate(-c.x,-c.y,-c.z);g.scale(1/sz.z,1/sz.z,1/sz.z);
 const m=new T.Mesh(g,gunMat());m.castShadow=true;const root=new T.Group();root.add(m);const w=new T.Group();w.add(root);w.userData={len:1,top:sz.y/2/sz.z,geo:g};return w;}
function procGun(kind){const B=(w,h,d)=>new T.BoxGeometry(w,h,d),C=(r,l,n)=>{const g=new T.CylinderGeometry(r,r,l,n||12);g.rotateX(Math.PI/2);return g;},ST=0x8c8e90,DK=0x5c5d5c,WD2=0x7a5a3c,OL=0x6a6e5a;
 if(kind==='rev')return normGun([[C(.009,.13),ST,MX(0,.032,-.09)],[B(.014,.008,.13),ST,MX(0,.043,-.09)],[C(.022,.045,10),ST,MX(0,.026,-.005)],[B(.022,.042,.075),ST,MX(0,.024,.0)],
  [B(.026,.1,.04),WD2,MX(0,-.045,.055,.35,0,0)],[B(.006,.004,.045),DK,MX(0,-.012,-.01)],[B(.008,.02,.012),DK,MX(0,.052,.04)],[B(.004,.009,.006),DK,MX(0,.05,-.152)]]);
 if(kind==='mp')return normGun([[B(.03,.032,.17),0x6e7072,MX(0,.03,0)],[B(.027,.022,.15),DK,MX(0,.006,.01)],[B(.027,.1,.042),DK,MX(0,-.05,.05,.2,0,0)],[B(.022,.11,.034),0x4e4f50,MX(0,-.15,.07,.2,0,0)],
  [B(.006,.004,.05),DK,MX(0,-.02,-.006)],[C(.009,.04),0x4e4f50,MX(0,.03,-.1)],[B(.004,.006,.006),DK,MX(0,.049,-.08)],[B(.018,.007,.007),DK,MX(0,.049,.078)]]);
 /* グレネードランチャー：太い筒・機関部・グリップ・肩当て・照準 */
 return normGun([[C(.026,.32,14),OL,MX(0,.035,-.12)],[C(.019,.33,10),0x3a3c36,MX(0,.035,-.12)],[B(.05,.065,.12),0x4a4e42,MX(0,.03,.1)],[B(.028,.1,.04),DK,MX(0,-.04,.15,.25,0,0)],
  [B(.032,.065,.2),OL,MX(0,.02,.3)],[B(.012,.035,.012),DK,MX(0,.08,-.02)],[B(.026,.06,.03),DK,MX(0,-.02,-.12)],[B(.006,.004,.05),DK,MX(0,-.02,.1)]]);}
function pistolGun(){''')
R("   A.guns.push(pistolGun(),variant(0,0x6e5a46),variant(0,0x4c5244),variant(4,0x7a5a3c),variant(1,0x5e4a3c));",
  "   A.guns.push(pistolGun(),variant(0,0x6e5a46),variant(0,0x4c5244),variant(4,0x7a5a3c),variant(1,0x5e4a3c));\n   /* m=10〜15：リボルバー・マシンピストル・カービン・対物ライフル・セミオートショットガン・グレネードランチャー */\n   A.guns.push(procGun('rev'),procGun('mp'),variant(0,0x56544c),variant(2,0x3e4038),variant(1,0x2e3032),procGun('gl'));")
R(" {n:'ダブルバレル',s:'ショットガン',dmg:14,hm:2,rate:2.5,mag:2,rel:2.4,sp:.08,spA:.065,bl:0,pel:9,rng:35,fov:66,res:12,add:8,m:9,len:.8,th:1.1,fgY:.03,bs:[1.25,1.2,.75],rc:.035}];",
  """ {n:'ダブルバレル',s:'ショットガン',dmg:14,hm:2,rate:2.5,mag:2,rel:2.4,sp:.08,spA:.065,bl:0,pel:9,rng:35,fov:66,res:12,add:8,m:9,len:.8,th:1.1,fgY:.03,bs:[1.25,1.2,.75],rc:.035,snd:'db'},
 {n:'リボルバー',s:'HG',dmg:42,hm:2,rate:1.6,mag:6,rel:2.6,sp:.09,spA:.01,bl:0,pel:1,rng:130,fov:66,res:24,add:12,m:10,len:.27,th:1,fgY:.02,bs:[.5,.6,.35],rc:.03,fo:[25,70,.6],vm:[.15,-.16,-.38],snd:'rev'},
 {n:'マシンピストル',s:'SMG',dmg:8,hm:1.5,rate:14,mag:25,rel:1.6,sp:.14,spA:.035,bl:0,pel:1,rng:100,fov:68,res:100,add:50,m:11,len:.24,th:1,fgY:.02,bs:[.5,.6,.3],rc:.004,fo:[14,45,.45],vm:[.15,-.17,-.38],snd:'mp'},
 {n:'カービン',s:'AR',dmg:13,hm:1.5,rate:6.2,mag:30,rel:1.9,sp:.13,spA:.006,bl:0,pel:1,rng:220,fov:58,res:90,add:60,m:12,len:.7,th:.95,fgY:.05,bs:[.95,.95,.9],rc:.006,sight:'ar',snd:'ar'},
 {n:'対物ライフル',s:'スナイパー',dmg:160,hm:2,rate:.45,mag:3,rel:3.6,sp:.11,spA:0,bl:0,pel:1,rng:600,fov:12,res:6,add:3,scope:1,m:13,len:1.4,th:1.3,fgY:.04,bs:[1,1,1.7],rc:.07,snd:'amr'},
 {n:'セミオートショットガン',s:'ショットガン',dmg:10,hm:2,rate:3,mag:8,rel:3.6,sp:.085,spA:.065,bl:0,pel:8,rng:40,fov:65,res:24,add:12,m:14,len:.9,th:1.1,fgY:.03,bs:[1.3,1.25,.85],rc:.025,snd:'asg'},
 {n:'グレネードランチャー',s:'GL',dmg:0,hm:1,rate:.8,mag:1,rel:2.6,sp:.02,spA:.01,bl:0,pel:1,rng:200,fov:62,res:5,add:3,m:15,len:.75,th:1.15,fgY:.04,bs:[1.2,1.2,.8],rc:.04,gl:1,snd:'gl'}];""")
# 既存10種の銃声の種類
for a, b in [("rc:.007,sight:'ar'},", "rc:.007,sight:'ar',snd:'ar'},"), ("bs:[1.3,1.25,.8],rc:.03},", "bs:[1.3,1.25,.8],rc:.03,snd:'pump'},"),
             ("bs:[.9,.9,1.5],rc:.045},", "bs:[.9,.9,1.5],rc:.045,snd:'sr'},"), ("fo:[18,55,.5],sight:'dot'},", "fo:[18,55,.5],sight:'dot',snd:'smg'},"),
             ("bs:[.95,.95,1.3],rc:.02},", "bs:[.95,.95,1.3],rc:.02,snd:'dmr'},"), ("vm:[.15,-.16,-.38]},\n {n:'バトルライフル'", "vm:[.15,-.16,-.38],snd:'hg'},\n {n:'バトルライフル'"),
             ("rc:.011,sight:'ar'},", "rc:.011,sight:'ar',snd:'br'},"), ("rc:.009,sight:'ar'},", "rc:.009,sight:'ar',snd:'lmg'},"), ("bs:[.95,.95,1.35],rc:.035},", "bs:[.95,.95,1.35],rc:.035,snd:'sr'},")]:
    R(a, b)
R("const GW=[.14,.1,.04,.12,.07,.17,.1,.05,.06,.08];", "const GW=[.12,.08,.035,.1,.06,.13,.08,.045,.05,.06,.06,.07,.08,.02,.05,.025];")
R(" setGun(a.man,WD[isP?0:rndGun()]);return a;}", " let gi=0;if(!isP){do gi=rndGun();while(WD[gi].gl);}a.gw=gi;setGun(a.man,WD[gi]);return a;}")
# グレネードランチャー：撃つと弾が放物線で飛び、何かに当たると爆発（3m以内は不発で転がる）
R("function shoot(){const W=WD[P.cur],ws=P.w[P.cur];ws.mag--;P.fcd=1/W.rate;",
  "function shoot(){const W=WD[P.cur],ws=P.w[P.cur];ws.mag--;P.fcd=1/W.rate;\n if(W.gl){cam.getWorldDirection(fv);tipOf(P,tipA);const k=42;spawnG(tipA[0],tipA[1],tipA[2],fv.x*k,fv.y*k+1.5,fv.z*k,6,P,1);P.pitch+=W.rc;P.kick=.9;P.shotT=.3;VM.kick=Math.min(1.4,VM.kick+1);VM.fl=.05;gunSnd(W.snd,0);return;}")
R("function spawnG(x,y,z,vx,vy,vz,fuse,src){", "function spawnG(x,y,z,vx,vy,vz,fuse,src,imp){")
R("GRN.push({p:new T.Vector3(x,y,z),v:new T.Vector3(vx,vy,vz),fuse,src,m,rest:false,bt:0});", "GRN.push({p:new T.Vector3(x,y,z),v:new T.Vector3(vx,vy,vz),fuse,src,m,rest:false,bt:0,imp:!!imp,o:new T.Vector3(x,y,z),col:0});")
R("     if(gP0.x<b[0]-r||gP0.x>b[3]+r){g.p.x=", "     g.col=1;if(gP0.x<b[0]-r||gP0.x>b[3]+r){g.p.x=")
R("const gy=H(g.p.x,g.p.z)+r;if(g.p.y<gy){g.p.y=gy;", "const gy=H(g.p.x,g.p.z)+r;if(g.p.y<gy){g.col=1;g.p.y=gy;")
R("    if(g.p.y<-.6){g.v.multiplyScalar(.3);}", "    if(g.p.y<-.6){g.v.multiplyScalar(.3);}\n    if(g.imp){if(g.p.distanceToSquared(g.o)>9){if(g.col)g.fuse=0;for(const a of actors){if(a.alive&&a!==g.src&&Math.abs(a.pos.x-g.p.x)<.55&&Math.abs(a.pos.z-g.p.z)<.55&&g.p.y>a.pos.y&&g.p.y<a.pos.y+1.85)g.fuse=0;}}else if(g.col)g.imp=false;}g.col=0;")

# =====================================================================
# 銃声：銃ごとに「衝撃音（超音速の破裂音）・本体の発砲音・低い衝撃・残響」を重ね、遠いほど小さく低くこもり、少し遅れて届く
# =====================================================================
R("function snd(vol,freq,dur){", r'''let nW=null,MG=null,RV=null;
/* 銃ごとの音：v=音量 hp/ck/cv=破裂音の高さ・長さ・強さ bd/lp=発砲音の長さ・こもり具合 tl=残響の長さ th/thd/tv=低い衝撃の高さ・長さ・強さ mech=ボルトやポンプの機械音[秒,高さ] */
const GS={ar:{v:.55,hp:3000,ck:.025,cv:.6,bd:.11,lp:2200,tl:.5,th:110,thd:.08,tv:.5},br:{v:.62,hp:2600,ck:.03,cv:.6,bd:.14,lp:1700,tl:.6,th:92,thd:.1,tv:.62},
 lmg:{v:.6,hp:2800,ck:.025,cv:.55,bd:.12,lp:1900,tl:.55,th:100,thd:.09,tv:.56},smg:{v:.42,hp:3500,ck:.015,cv:.5,bd:.06,lp:2800,tl:.3,th:150,thd:.05,tv:.34},
 mp:{v:.36,hp:4000,ck:.012,cv:.45,bd:.05,lp:3100,tl:.25,th:170,thd:.04,tv:.28},hg:{v:.45,hp:3200,ck:.015,cv:.55,bd:.07,lp:2400,tl:.35,th:130,thd:.06,tv:.4},
 rev:{v:.66,hp:2500,ck:.02,cv:.65,bd:.15,lp:1500,tl:.7,th:82,thd:.11,tv:.62},pump:{v:.8,hp:1800,ck:.02,cv:.4,bd:.22,lp:1100,tl:.8,th:68,thd:.14,tv:.82,mech:[[.38,1900],[.52,1250]]},
 asg:{v:.75,hp:1900,ck:.02,cv:.4,bd:.18,lp:1200,tl:.7,th:72,thd:.12,tv:.75},db:{v:.85,hp:1700,ck:.02,cv:.4,bd:.24,lp:1000,tl:.9,th:62,thd:.15,tv:.88},
 sr:{v:.9,hp:3800,ck:.035,cv:.9,bd:.18,lp:1300,tl:1.2,th:58,thd:.16,tv:.85,mech:[[.55,2300],[.78,1500]]},dmr:{v:.75,hp:3400,ck:.03,cv:.8,bd:.15,lp:1500,tl:.9,th:74,thd:.12,tv:.7},
 amr:{v:1,hp:3200,ck:.045,cv:1,bd:.26,lp:950,tl:1.6,th:44,thd:.22,tv:1,mech:[[.7,2000],[.95,1300]]},gl:{v:.5,hp:1500,ck:.01,cv:.15,bd:.1,lp:650,tl:.4,th:95,thd:.12,tv:.75},
 boom:{v:1.25,hp:900,ck:.05,cv:.5,bd:.6,lp:700,tl:2.2,th:42,thd:.5,tv:1.3}};
function gunSnd(k,dist){if(!AC||!nW)return;const p=GS[k]||GS.ar;dist=dist||0;const att=1/(1+dist/22)*(dist>350?0:1);if(att<.015)return;
 try{const t0=AC.currentTime+Math.min(.8,dist/343),lp=Math.max(320,p.lp*(1-Math.min(.85,dist/240)));
  const out=AC.createGain();out.gain.value=p.v*att;out.connect(MG);const wet=AC.createGain();wet.gain.value=.22+Math.min(.55,dist/180);out.connect(wet);wet.connect(RV);
  const ns=(dur,type,f,q,vol,t)=>{const s=AC.createBufferSource();s.buffer=nW;s.playbackRate.value=.85+Math.random()*.3;const fl=AC.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;
   const g=AC.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+.0025);g.gain.exponentialRampToValueAtTime(.001,t+dur);s.connect(fl);fl.connect(g);g.connect(out);s.start(t,Math.random()*.4);s.stop(t+dur+.03);};
  if(dist<220)ns(p.ck,'highpass',p.hp,.7,p.cv*(1-dist/220),t0);
  ns(p.bd,'lowpass',lp,.8,1,t0);ns(p.tl,'lowpass',lp*.32,.5,.32,t0+.012);
  const o=AC.createOscillator(),og=AC.createGain();o.type='sine';o.frequency.setValueAtTime(p.th*2.3,t0);o.frequency.exponentialRampToValueAtTime(p.th*.55,t0+p.thd);
  og.gain.setValueAtTime(p.tv*(1-Math.min(.7,dist/300)),t0);og.gain.exponentialRampToValueAtTime(.001,t0+p.thd);o.connect(og);og.connect(out);o.start(t0);o.stop(t0+p.thd+.03);
  if(p.mech&&dist<50)for(const[d0,f]of p.mech)ns(.035,'bandpass',f,5,.35*(1-dist/50),t0+d0);
  setTimeout(()=>{try{out.disconnect();wet.disconnect();}catch(e){}},(p.tl+1.6+dist/343)*1000);}catch(e){}}
function snd(vol,freq,dur){''')
R("function initAudio(){if(AC)return;try{AC=new(window.AudioContext||window.webkitAudioContext)();",
  "function initAudio(){if(AC)return;try{AC=new(window.AudioContext||window.webkitAudioContext)();\n {const sr=AC.sampleRate,n1=sr|0;nW=AC.createBuffer(1,n1,sr);const w=nW.getChannelData(0);for(let i=0;i<n1;i++)w[i]=Math.random()*2-1;\n  MG=AC.createGain();MG.gain.value=.9;MG.connect(AC.destination);\n  /* 残響：屋外で銃声が反射して長く尾を引く感じ（1.8秒の減衰するノイズを畳み込む） */\n  RV=AC.createConvolver();const ln=(sr*1.8)|0,ir=AC.createBuffer(2,ln,sr);for(let c=0;c<2;c++){const d=ir.getChannelData(c);for(let i=0;i<ln;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/ln,3.2)*(i<sr*.02?.3:1);}RV.buffer=ir;const rg=AC.createGain();rg.gain.value=.5;RV.connect(rg);rg.connect(AC.destination);}")
R(" snd(W.scope?.9:W.pel>1?.8:.5,W.scope?900:W.pel>1?1400:2200,W.scope?.35:.18);}", " gunSnd(W.snd,0);}")
R("const pd=Math.hypot(a.pos.x-P.pos.x,a.pos.z-P.pos.z);if(pd<120&&sndT<=0){snd(.35*(1-pd/120),1100,.12);sndT=.05;}}",
  "const pd=Math.hypot(a.pos.x-P.pos.x,a.pos.z-P.pos.z);if(pd<350&&sndT<=0){gunSnd((WD[a.gw||0]||WD[0]).snd,pd);sndT=pd<60?.04:.09;}}")
R(" snd(clamp(1.3-pd/160,0,1.3),240,1.4);snd(clamp(1-pd/120,0,1),1400,.35);}", " gunSnd('boom',pd);}")
R("・ <b>G 長押しでグレネードのピンを抜き、離して投げる</b>", "・ <b>G 長押しでグレネードのピンを抜き、離して投げる</b>・ メニューで<b>ステージ</b>（ノヴァ島／市街地）を選べる")
open(P, 'w', encoding='utf-8').write(s)
print('patch6 ok', len(s))
