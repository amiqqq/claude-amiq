# ファイナルサークル その4：射撃後の黒いもや修正、銃の種類を10種に、グレネード
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt: raise SystemExit(f'found {n} (want {cnt}): {old[:100]!r}')
    s = s.replace(old, new)

# ---------- 黒いもや：着弾の土ぼこりは色を黒くしていくのではなく、透明にしていく ----------
R("const SN=48,sPos=new Float32Array(SN*3),sCol=new Float32Array(SN*3),", "const SN=48,sPos=new Float32Array(SN*3),sCol=new Float32Array(SN*4),")
R("sg.setAttribute('color',new T.BufferAttribute(sCol,3));", "sg.setAttribute('color',new T.BufferAttribute(sCol,4));")
R("for(let c=0;c<3;c++)sCol[i*3+c]=sBase[i*3+c]*k;}", "for(let c=0;c<3;c++)sCol[i*4+c]=sBase[i*3+c];sCol[i*4+3]=k*.8;}")

# ---------- 銃の材質を色違いでも作れるように ----------
R("function gunMat(){if(A.gunM)return A.gunM;const m=new T.MeshStandardMaterial({vertexColors:true,color:0x5a5a5a,",
  "function gunMat(col){if(col==null&&A.gunM)return A.gunM;const m=new T.MeshStandardMaterial({vertexColors:true,color:col==null?0x5a5a5a:col,")
R(" m.customProgramCacheKey=()=>'gunpbr';return A.gunM=m;}", " m.customProgramCacheKey=()=>'gunpbr';if(col!=null)return m;return A.gunM=m;}")
# 床置き用の形は userData に入れず別の配列に（clone のたびに形が文字列化されて重いので）
R("  A.guns=[prepGun(g1),prepGun(g2),prepGun(g3),prepGun(g4),prepGun(g5)];A.ok=true;",
  """  A.guns=[prepGun(g1),prepGun(g2),prepGun(g3),prepGun(g4),prepGun(g5)];
   /* 追加の銃：ハンドガンはコードで作った形、ほかは元の5丁の色違い・大きさ違い（m=5〜9） */
   A.guns.push(pistolGun(),variant(0,0x6e5a46),variant(0,0x4c5244),variant(4,0x7a5a3c),variant(1,0x5e4a3c));
   A.ggeo=A.guns.map(w=>w.userData.geo);A.gmat=A.guns.map(w=>w.userData.mat||gunMat());A.guns.forEach(w=>{delete w.userData.geo;delete w.userData.mat;});A.ok=true;""")
R("function loadAll(){", """/* 色違いの銃：元のモデルを複製して材質の色だけ変える */
function variant(i,col){const src=A.guns[i],mat=gunMat(col),geo=src.userData.geo;delete src.userData.geo;const w=src.clone();src.userData.geo=geo;
 w.traverse(o=>{if(o.isMesh)o.material=mat;});w.userData={len:src.userData.len,top:src.userData.top,geo,mat};return w;}
/* ハンドガン：スライド・フレーム・グリップ・用心金・照準を箱で組み、長さ1に正規化（ほかの銃と同じ扱い） */
function pistolGun(){const B=(w,h,d)=>new T.BoxGeometry(w,h,d),C=(r,l)=>{const g=new T.CylinderGeometry(r,r,l,10);g.rotateX(Math.PI/2);return g;};
 const g=mergeCol([[B(.03,.032,.19),0x7a7c7e,MX(0,.03,0)],[B(.027,.022,.16),0x66686a,MX(0,.006,.012)],[B(.027,.105,.044),0x5c5d5c,MX(0,-.05,.06,.22,0,0)],
  [B(.006,.004,.05),0x5c5d5c,MX(0,-.02,-.006)],[B(.006,.026,.004),0x5c5d5c,MX(0,-.008,-.03)],[C(.0065,.012),0x4e4f50,MX(0,.03,-.099)],
  [B(.004,.006,.006),0x55575a,MX(0,.049,-.087)],[B(.018,.007,.007),0x55575a,MX(0,.049,.087)],[B(.02,.004,.03),0x6a6c6e,MX(0,.047,.04)]]);
 g.computeBoundingBox();const bb=g.boundingBox,c=bb.getCenter(new T.Vector3()),sz=bb.getSize(new T.Vector3());g.translate(-c.x,-c.y,-c.z);g.scale(1/sz.z,1/sz.z,1/sz.z);
 const m=new T.Mesh(g,gunMat());m.castShadow=true;const root=new T.Group();root.add(m);const w=new T.Group();w.add(root);w.userData={len:1,top:sz.y/2/sz.z,geo:g};return w;}
function loadAll(){""")
R("function fgInit(){if(fgM)return;fgM=WD.map((w,i)=>{const geo=A.ok?A.guns[w.m].userData.geo:new T.BoxGeometry(.12,.18,1);\n  const m=new T.InstancedMesh(geo,A.ok?gunMat():new T.MeshLambertMaterial({color:0x444a55}),160);",
  "function fgInit(){if(fgM)return;fgM=WD.map((w,i)=>{const geo=A.ok?A.ggeo[w.m]:new T.BoxGeometry(.12,.18,1);\n  const m=new T.InstancedMesh(geo,A.ok?A.gmat[w.m]:new T.MeshLambertMaterial({color:0x444a55}),160);")

# ---------- 武器を10種に ----------
R("rc:.007},\n {n:'ショットガン'", "rc:.007,sight:'ar'},\n {n:'ショットガン'")
R("rc:.004,fo:[18,55,.5]},", "rc:.004,fo:[18,55,.5],sight:'dot'},")
R("bs:[.95,.95,1.3],rc:.02}];", """bs:[.95,.95,1.3],rc:.02},
 {n:'ハンドガン',s:'HG',dmg:18,hm:2,rate:4,mag:15,rel:1.4,sp:.1,spA:.012,bl:0,pel:1,rng:120,fov:68,res:45,add:30,m:5,len:.21,th:1,fgY:.02,bs:[.5,.6,.3],rc:.012,fo:[20,60,.6],vm:[.15,-.16,-.38]},
 {n:'バトルライフル',s:'BR',dmg:19,hm:1.6,rate:4.4,mag:30,rel:2.4,sp:.17,spA:.006,bl:0,pel:1,rng:280,fov:55,res:90,add:60,m:6,len:.86,th:1.05,fgY:.05,bs:[1,1,1.05],rc:.011,sight:'ar'},
 {n:'軽機関銃',s:'LMG',dmg:15,hm:1.5,rate:6.5,mag:75,rel:5,sp:.19,spA:.012,bl:0,pel:1,rng:280,fov:58,res:150,add:75,m:7,len:.98,th:1.2,fgY:.06,bs:[1.1,1.1,1.2],rc:.009,sight:'ar'},
 {n:'ボルトアクション',s:'ボルト',dmg:85,hm:2.2,rate:.8,mag:5,rel:3,sp:.09,spA:0,bl:0,pel:1,rng:500,fov:22,res:15,add:5,scope:1,m:8,len:1.1,th:1,fgY:.03,bs:[.95,.95,1.35],rc:.035},
 {n:'ダブルバレル',s:'ショットガン',dmg:14,hm:2,rate:2.5,mag:2,rel:2.4,sp:.08,spA:.065,bl:0,pel:9,rng:35,fov:66,res:12,add:8,m:9,len:.8,th:1.1,fgY:.03,bs:[1.25,1.2,.75],rc:.035}];""")
R("const FGC=[0xd8d4c8,0xd8d4c8,0xd8d4c8,0xd8d4c8,0xd8d4c8];", "const FGC=WD.map(()=>0xd8d4c8);")
R("/* 出やすさ：AR 30%・ショットガン 25%・SMG 20%・マークスマン 15%・スナイパー 10%（落ちている数は今までと同じ） */\nconst GW=[.3,.25,.1,.2,.15];function rndGun(){let r=Math.random();for(let i=0;i<GW.length;i++){if((r-=GW[i])<0)return i;}return 0;}",
  "/* 出やすさ（WDの順）：AR・ショットガン・スナイパー・SMG・マークスマン・ハンドガン・バトルライフル・軽機関銃・ボルトアクション・ダブルバレル */\nconst GW=[.14,.1,.04,.12,.07,.17,.1,.05,.06,.08];function rndGun(){let r=Math.random()*GW.reduce((a,b)=>a+b,0);for(let i=0;i<GW.length;i++){if((r-=GW[i])<0)return i;}return 0;}")
R(" setGun(a.man,WD[0]);return a;}", " setGun(a.man,WD[isP?0:rndGun()]);return a;}")
# FPSの覗き方：sight で決める。腰だめの位置は銃ごとに変えられる
R("if(W.s==='SMG'){VM.sightG.position.set", "if(W.sight==='dot'){VM.sightG.position.set")
R("else VM.dot.set(0,W.s==='AR'?top-.008:top+.006,0);", "else VM.dot.set(0,W.sight==='ar'?top-.008:top+.006,0);")
R("VM.gp.position.set(.19*hip+bx*hip", "const hv0=W.vm||[.19,-.185,-.44];VM.gp.position.set(hv0[0]*hip+bx*hip")
R("(-.185+by+br)*hip", "(hv0[1]+by+br)*hip")
R("-.44*hip+VM.kick*.055", "hv0[2]*hip+VM.kick*.055")
# 数を増やす
R("for(let i=0;i<150;i++){const q=inB();dropGun(rndGun(),q[0],q[2],null,null,q[1]);}for(let i=0;i<60;i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}",
  "for(let i=0;i<240;i++){const q=inB();dropGun(rndGun(),q[0],q[2],null,null,q[1]);}for(let i=0;i<90;i++){const s=freeSpot(10);dropGun(rndGun(),s[0],s[1]);}")
R("fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.22,blending:T.AdditiveBlending,depthWrite:false,fog:false}),480);for(let i=0;i<480;i++)",
  "fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.22,blending:T.AdditiveBlending,depthWrite:false,fog:false}),700);for(let i=0;i<700;i++)")

# ---------- グレネード ----------
R("const PK_GEO=[GEO_KIT,GEO_POT,GEO_AMMO,GEO_SHP],PK_SC=[1.2,1.3,1.1,1.1];",
  """/* グレネード（パイナップル型）：本体・上下のふくらみ・信管・レバー・安全ピンの輪 */
const GEO_GREN=mergeCol([[new T.CylinderGeometry(.045,.05,.09,12),0x4a5236],[new T.SphereGeometry(.05,12,8),0x4a5236,MX(0,.03,0)],[new T.SphereGeometry(.05,12,8),0x4a5236,MX(0,-.03,0)],
 [new T.CylinderGeometry(.018,.018,.04,8),0x8a8a80,MX(0,.085,0)],[new T.BoxGeometry(.02,.07,.012),0x8a8a80,MX(.035,.06,0,0,0,.35)],[new T.TorusGeometry(.018,.004,6,12),0xb0b0a8,MX(-.03,.1,0)]]);
const PK_GEO=[GEO_KIT,GEO_POT,GEO_AMMO,GEO_SHP,GEO_GREN],PK_SC=[1.2,1.3,1.1,1.1,1.6];""")
R("function pickUpd(){if(!pkM)return;const n=[0,0,0,0];", "function pickUpd(){if(!pkM)return;const n=[0,0,0,0,0];")
R("function take(t){if(t===2){", "function take(t){if(t===4){if(P.gren>=GREN_MAX)return false;P.gren++;toast('グレネードを拾った（'+P.gren+'/'+GREN_MAX+'）');snd(.25,3000,.1);return true;}\n if(t===2){")
R("else pks.push({t:Math.random()*4|0,x:t.pos.x,", "else pks.push({t:Math.random()*5|0,x:t.pos.x,")
R("const ITD=[0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3];",
  "const ITD=[0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,4,4];")
R("P.inv=[0,0,0];", "P.inv=[0,0,0];P.gren=1;P.cook=null;P.shake=0;")
R("b.heals=tr.heal>0?2:0;actors.push(b);}", "b.heals=tr.heal>0?2:0;b.gren=tr.acc>=1?2:Math.random()<.4?1:0;b.gcd=4+Math.random()*6;actors.push(b);}")
# 操作：G を押している間ピンを抜いて持ち、離すと投げる
R("if(e.code==='KeyR')reload();", "if(e.code==='KeyR')reload();if(e.code==='KeyG'&&!e.repeat)cookG();")
R("addEventListener('keyup',e=>{keys[e.code]=false;});", "addEventListener('keyup',e=>{keys[e.code]=false;if(e.code==='KeyG'&&state==='play')throwG();});")
R("$('bView').addEventListener('pointerdown',e=>{e.preventDefault();toggleView();});",
  "$('bView').addEventListener('pointerdown',e=>{e.preventDefault();toggleView();});\n{const b=$('bGren');b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);cookG();});const u=e=>{throwG();};b.addEventListener('pointerup',u);b.addEventListener('pointercancel',u);}")
R("<button class=\"tb\" id=\"bView\">視点</button>", "<button class=\"tb\" id=\"bView\">視点</button><button class=\"tb\" id=\"bGren\">投げる</button>")
R("#bView.on{", "#bGren{right:268px;bottom:110px;width:58px;height:58px;font-size:12px;background:rgba(90,100,60,.55)}\n#bView.on{")
# 構えている間は撃てない・時間切れで手元で爆発
R(" if(P.alive&&P.cur>=0&&(lmb||tFire)&&P.fcd<=0&&P.relT<=0){", " if(P.cook!=null){P.cook+=dt;if(P.cook>=FUSE){P.cook=null;P.gren--;explode(P.pos.x,P.pos.y+1.2,P.pos.z,P);}}\n if(P.alive&&P.cur>=0&&(lmb||tFire)&&P.fcd<=0&&P.relT<=0&&P.cook==null){")
# HUD：ホットバーに個数、構え中は導火線の残り
R("HEAL.map((h,i)=>`<div class=\"slot h\" data-h=\"${i}\"><span><i>${i+1}</i> ${h.s}</span><b id=\"hc${i}\">0</b></div>`).join('');",
  "HEAL.map((h,i)=>`<div class=\"slot h\" data-h=\"${i}\"><span><i>${i+1}</i> ${h.s}</span><b id=\"hc${i}\">0</b></div>`).join('')+'<div class=\"slot h\" id=\"gS\"><span><i>G</i> グレネード</span><b id=\"gC\">0</b></div>';")
R("const hv=P.heal;el.relBox.classList.toggle('hidden',!(P.relT>0||hv));",
  "const hv=P.heal;el.relBox.classList.toggle('hidden',!(P.relT>0||hv||P.cook!=null));setT('gC',P.gren+'/'+GREN_MAX);{const gs=$('gS'),off=P.gren<=0;if(gs.classList.contains('off')!==off)gs.classList.toggle('off',off);}")
R("if(hv){setT('relTx',HEAL[hv.i].n+'を使用中');", "if(P.cook!=null){setT('relTx','ピンを抜いた（離すと投げる）');el.relBar.style.width=(1-P.cook/FUSE)*100+'%';}else if(hv){setT('relTx',HEAL[hv.i].n+'を使用中');")
# 画面のゆれ（爆発）
R(" tv.copy(cam.position).add(fv);cam.lookAt(tv);", " if(P.shake>0){P.shake=Math.max(0,P.shake-dt*1.6);const k=P.shake*P.shake*.35;cam.position.x+=(Math.random()-.5)*k;cam.position.y+=(Math.random()-.5)*k;cam.position.z+=(Math.random()-.5)*k;}\n tv.copy(cam.position).add(fv);cam.lookAt(tv);")
# FPS：構えている間は銃を下げ、右手にグレネード
R("VM.hk+=((P.heal?1:0)-VM.hk)*Math.min(1,dt*8);", "VM.hk+=((P.heal||P.cook!=null?1:0)-VM.hk)*Math.min(1,dt*8);if(VM.gren){VM.gren.visible=P.cook!=null;if(VM.gren.visible){VM.gren.position.set(.13,-.12+Math.sin(gT*3)*.004,-.3);VM.gren.rotation.set(.3,gT*.5,.2);}}")
# ボット：遮蔽物に隠れている間、ときどき相手の方へ投げる
R("   if(a.mag<12&&!(a.relA>0)){a.mag=25;a.relA=2.4;c.t=Math.max(c.t,2.4);}",
  "   if(a.mag<12&&!(a.relA>0)){a.mag=25;a.relA=2.4;c.t=Math.max(c.t,2.4);}\n   if(a.gren>0&&a.gcd<=0&&d>8&&d<34&&Math.random()<dt*.6){botThrow(a,s);}")
R("function botUpdate(a,dt){if(a.tgt&&!a.tgt.alive)a.tgt=null;a.think-=dt;", "function botUpdate(a,dt){if(a.tgt&&!a.tgt.alive)a.tgt=null;a.think-=dt;a.gcd=(a.gcd||0)-dt;")

GREN = r'''
/* ---------- グレネード ----------
   投げると放物線で飛び、地面や壁で跳ね返って転がる。4秒（ピンを抜いてから）で爆発し、半径8mにダメージ（壁の向こうには届かない） */
const GREN_MAX=4,FUSE=4,GRN=[],grPool=[];
function cookG(){if(state!=='play'||!P||!P.alive||P.gren<=0||P.cook!=null||P.heal)return;P.cook=0;P.relT=0;snd(.22,3800,.06);}
function throwG(){if(P.cook==null||!P.alive){P.cook=null;return;}const f=FUSE-P.cook;P.cook=null;P.gren--;
 const y=P.pos.y+1.5-.6*P.crouchK,k=P.sprinting?18.5:16.5;spawnG(P.pos.x+fv.x*.5,y+fv.y*.5,P.pos.z+fv.z*.5,fv.x*k,fv.y*k+3.2,fv.z*k,f,P);snd(.2,900,.12);}
function botThrow(a,t){const dx=t.pos.x-a.pos.x,dz=t.pos.z-a.pos.z,d=Math.hypot(dx,dz),tt=Math.max(.6,d/14),y0=a.pos.y+1.5,vy=(t.pos.y+.3-y0+.5*20*tt*tt)/tt;
 a.gren--;a.gcd=10+Math.random()*8;spawnG(a.pos.x,y0,a.pos.z,dx/tt,vy,dz/tt,tt+.5+Math.random()*.6,a);}
function spawnG(x,y,z,vx,vy,vz,fuse,src){let m=grPool.pop();if(!m){m=new T.Mesh(GEO_GREN,A.itemMat||new T.MeshStandardMaterial({vertexColors:true}));m.castShadow=true;m.scale.setScalar(1.4);}
 scene.add(m);GRN.push({p:new T.Vector3(x,y,z),v:new T.Vector3(vx,vy,vz),fuse,src,m,rest:false,bt:0});}
const gP0=new T.Vector3();
function grenUpd(dt){for(let i=GRN.length-1;i>=0;i--){const g=GRN[i];g.fuse-=dt;g.bt-=dt;
  const bounce=()=>{if(g.bt<=0&&g.v.length()>3){const pd=Math.hypot(g.p.x-P.pos.x,g.p.z-P.pos.z);if(pd<40)snd(.12*(1-pd/40)+.03,2400,.05);g.bt=.1;}};
  if(!g.rest){for(let s2=0;s2<2;s2++){const h=dt/2;g.v.y-=20*h;gP0.copy(g.p);g.p.addScaledVector(g.v,h);const r=.07;
    for(const b of obsAt(g.p.x,g.p.z)){if(!b[6])continue;if(g.p.x<b[0]-r||g.p.x>b[3]+r||g.p.y<b[1]-r||g.p.y>b[4]+r||g.p.z<b[2]-r||g.p.z>b[5]+r)continue;
     if(gP0.x<b[0]-r||gP0.x>b[3]+r){g.p.x=gP0.x<b[0]?b[0]-r:b[3]+r;g.v.x*=-.35;g.v.z*=.7;bounce();}
     else if(gP0.z<b[2]-r||gP0.z>b[5]+r){g.p.z=gP0.z<b[2]?b[2]-r:b[5]+r;g.v.z*=-.35;g.v.x*=.7;bounce();}
     else{if(gP0.y>=b[4]){g.p.y=b[4]+r;if(g.v.y<0){if(g.v.y<-2)bounce();g.v.y*=-.3;g.v.x*=.6;g.v.z*=.6;}}else{g.p.y=b[1]-r;if(g.v.y>0)g.v.y*=-.3;}}}
    const gy=H(g.p.x,g.p.z)+r;if(g.p.y<gy){g.p.y=gy;if(g.v.y<-2)bounce();g.v.y=Math.abs(g.v.y)*.3;g.v.x*=.6;g.v.z*=.6;}
    if(g.p.y<-.6){g.v.multiplyScalar(.3);}
    if(g.v.lengthSq()<.04&&Math.abs(g.v.y)<.3)g.rest=true;}
   g.m.rotation.x+=g.v.length()*dt*2;g.m.rotation.z+=g.v.x*dt;}
  g.m.position.copy(g.p);
  if(g.fuse<=0){explode(g.p.x,g.p.y,g.p.z,g.src);scene.remove(g.m);grPool.push(g.m);GRN.splice(i,1);}}}
/* 爆発：閃光・火花・煙、近くの人にダメージ、画面のゆれと音 */
const EXF=[];for(let i=0;i<3;i++){const sp=new T.Sprite(new T.SpriteMaterial({map:sTex,color:0xffb060,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}));sp.visible=false;scene.add(sp);EXF.push({sp,t:0});}
const SMN=96,smPos=new Float32Array(SMN*3),smVel=new Float32Array(SMN*3),smCol=new Float32Array(SMN*4),smLife=new Float32Array(SMN);let smI=0;
const smG=new T.BufferGeometry();smG.setAttribute('position',new T.BufferAttribute(smPos,3));smG.setAttribute('color',new T.BufferAttribute(smCol,4));
const smM=new T.Points(smG,new T.PointsMaterial({size:3.2,map:sTex,vertexColors:true,transparent:true,depthWrite:false}));smM.frustumCulled=false;smM.renderOrder=2;scene.add(smM);
function explode(x,y,z,src){const R=8;
 {const f=EXF.find(e=>e.t<=0)||EXF[0];f.t=.3;f.sp.position.set(x,y+.6,z);f.sp.visible=true;}
 hitFx([x,y+.3,z],0xffa040,26,9);hitFx([x,y+.3,z],0x6a5a44,14,6);
 for(let k=0;k<16;k++){const i=smI;smI=(smI+1)%SMN;smPos[i*3]=x+(Math.random()-.5)*1.5;smPos[i*3+1]=y+.3+Math.random();smPos[i*3+2]=z+(Math.random()-.5)*1.5;
  smVel[i*3]=(Math.random()-.5)*2.4;smVel[i*3+1]=.6+Math.random()*1.4;smVel[i*3+2]=(Math.random()-.5)*2.4;smLife[i]=2.2+Math.random()*1.2;}
 for(const a of actors){if(!a.alive)continue;const cx=a.pos.x,cy=a.pos.y+1-.4*(a.crouchK||0),cz=a.pos.z,d=Math.hypot(cx-x,cy-y,cz-z);if(d>R)continue;
  const o=[x,y+.35,z],dv=[cx-o[0],cy-o[1],cz-o[2]],L=Math.hypot(dv[0],dv[1],dv[2])||1;if(L>.6&&rayObs(o,[dv[0]/L,dv[1]/L,dv[2]/L],L)<L-.5)continue;
  const dm=Math.round(130*Math.pow(1-d/R,1.4)+4);hurt(a,dm,src,false);if(!a.isP){a.flashT=.12;if(src===P)hitMark(!a.alive);}else{vigA=1;dmgF=.3;}}
 const pd=Math.hypot(P.pos.x-x,P.pos.y-y,P.pos.z-z);P.shake=Math.max(P.shake||0,clamp(1.1-pd/35,0,1));
 snd(clamp(1.3-pd/160,0,1.3),240,1.4);snd(clamp(1-pd/120,0,1),1400,.35);}
function exUpd(dt){for(const f of EXF){if(f.t<=0)continue;f.t-=dt;const k=Math.max(0,f.t/.3);f.sp.scale.setScalar(4+8*(1-k));f.sp.material.opacity=k;if(f.t<=0)f.sp.visible=false;}
 for(let i=0;i<SMN;i++){if(smLife[i]<=0){smCol[i*4+3]=0;continue;}smLife[i]-=dt;for(let c=0;c<3;c++){smPos[i*3+c]+=smVel[i*3+c]*dt;smVel[i*3+c]*=1-dt*.8;}
  const a=Math.min(1,smLife[i]/1.2)*.55;smCol[i*4]=.42;smCol[i*4+1]=.41;smCol[i*4+2]=.39;smCol[i*4+3]=a;}
 smG.attributes.position.needsUpdate=true;smG.attributes.color.needsUpdate=true;}
'''
R("\n/* ---------- HUD ---------- */", GREN + "\n/* ---------- HUD ---------- */")
R("camUpd(dt);vmUpd(dt);", "grenUpd(dt);camUpd(dt);vmUpd(dt);")
R("if(flashT>0){flashT-=dt;if(flashT<=0)flash.visible=false;}updTracers(dt);", "if(flashT>0){flashT-=dt;if(flashT<=0)flash.visible=false;}updTracers(dt);exUpd(dt);")
# FPSの右手のグレネード
R(" VM.sightG=sg;", " VM.sightG=sg;\n VM.gren=new T.Mesh(GEO_GREN,new T.MeshStandardMaterial({vertexColors:true,roughness:.7,metalness:.1,envMapIntensity:.3}));VM.gren.scale.setScalar(1.3);VM.gren.visible=false;VM.cam.add(VM.gren);")
# 試合の始めとメニューでグレネードを片付ける
R("function startGame(){applyQuality();initAudio();", "function startGame(){applyQuality();initAudio();for(const g of GRN){scene.remove(g.m);grPool.push(g.m);}GRN.length=0;")
# 説明
R("・ 1〜3 回復（撃つと中断）", "・ 1〜3 回復（撃つと中断）・ <b>G 長押しでグレネードのピンを抜き、離して投げる</b>")
open(P, 'w', encoding='utf-8').write(s)
print('patch4 ok', len(s))
