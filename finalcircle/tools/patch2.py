# ファイナルサークル その2：キャラ・銃の材質、FPS視点、PUBG風の遊びとHUD
import re, sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()

def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit(f'found {n} (want {cnt}): {old[:100]!r}')
    s = s.replace(old, new)

def CUT(start, end, new):
    global s
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

# タイトルが折り返さないように
R('font-size:clamp(38px,8vw,64px);line-height:1.05;', 'font-size:clamp(30px,6.4vw,56px);line-height:1.05;word-break:keep-all;')

# ---------- キャラ：元のテクスチャのまま、装甲だけ迷彩系のくすんだ色に。物理ベースの材質で空が少し映る ----------
CUT('/* キャラの材質：', "m.customProgramCacheKey=()=>'chr';return m;}", '''/* キャラの材質：元のテクスチャを活かし、明るい肌色っぽい装甲だけを迷彩系のくすんだ色に塗り替える（物理ベースの材質） */
function charMat(src,col){const m=new T.MeshStandardMaterial({map:src.map,normalMap:src.normalMap,skinning:true,roughness:.8,metalness:.05,envMapIntensity:.5});
 const tint={value:new T.Color(col)};m.userData.tint=tint;
 m.onBeforeCompile=sh=>{sh.uniforms.tint=tint;sh.fragmentShader='uniform vec3 tint;\\n'+sh.fragmentShader
  .replace('#include <map_fragment>',`#include <map_fragment>
  {vec3 c=pow(max(diffuseColor.rgb,0.),vec3(.4545));float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),d=mx-mn+1e-4,s=d/(mx+1e-4);
   float h=mx==c.r?mod((c.g-c.b)/d,6.):(mx==c.g?(c.b-c.r)/d+2.:(c.r-c.g)/d+4.);h/=6.;
   float k=smoothstep(.02,.05,h)*(1.-smoothstep(.11,.15,h))*smoothstep(.15,.25,s)*(1.-smoothstep(.6,.75,s))*smoothstep(.35,.5,mx);
   float l=dot(diffuseColor.rgb,vec3(.3,.59,.11));diffuseColor.rgb=mix(diffuseColor.rgb,tint*(.35+l*1.15),k);}`);};
 m.customProgramCacheKey=()=>'chr';return m;}''')
R("if(/visor/i.test(o.name)){o.material=new T.MeshPhongMaterial({map:sm.map,skinning:true,shininess:90,specular:0x99bbdd});}",
  "if(/visor/i.test(o.name)){o.material=new T.MeshStandardMaterial({map:sm.map,skinning:true,roughness:.22,metalness:.55,color:0x8a9096,envMapIntensity:.8});}")
R("else{A.bodySrc=sm;o.material=A.body=charMat(sm,0x3f8cff);}", "else{A.bodySrc=sm;o.material=A.body=charMat(sm,0x5f6046);}")
# バイザーの材質はキャラごとに複製（FPSで自分の体だけ影専用にするため）
R("m.traverse(o=>{if(o.isSkinnedMesh&&o.material===A.body)o.material=bm;});", "m.traverse(o=>{if(o.isSkinnedMesh)o.material=o.material===A.body?bm:o.material.clone();});")
R("if(man.bm&&man.bm.emissive){man.bm.emissive.setRGB(k*.9,k*.9,k*.9);}", "if(man.bm&&man.bm.emissive){man.bm.emissive.setRGB(k*.32,k*.06,k*.04);}")
R("P=mkActor(true,sp[0],sp[1],0x3f8cff,'あなた');", "P=mkActor(true,sp[0],sp[1],0x5f6046,'あなた');")
R("const tr=rndTier(),b=mkActor(false,s[0],s[1],tr.col,", "const tr=rndTier(),b=mkActor(false,s[0],s[1],CAMO[i%CAMO.length],")
R("const rr=a=>a[0]+Math.random()*(a[1]-a[0]);", "const rr=a=>a[0]+Math.random()*(a[1]-a[0]);\n/* ボットの装備の色（迷彩系）。強さは見た目では分からない */\nconst CAMO=[0x7a6e54,0x5d604a,0x56595c,0x3e4042,0x6e6150,0x646a52,0x4f5546];")

# ---------- 銃：金属と樹脂の物理ベース材質（木の部分は金属感なし） ----------
R("s.traverse(o=>{if(o.isMesh){o.material=new T.MeshToonMaterial({vertexColors:true,gradientMap:A.gd});o.castShadow=true;}});",
  "s.traverse(o=>{if(o.isMesh){o.material=gunMat();o.castShadow=true;}});")
R("s.position.sub(c);const w=new T.Group();w.add(root);w.userData.len=sz.z;", "s.position.sub(c);const w=new T.Group();w.add(root);w.userData.len=sz.z;w.userData.top=sz.y/2;")
R("function prepGun(gltf){", '''/* 銃の材質：色の薄い（灰色の）部分は金属、色のある部分（木・樹脂）は金属感なし。空が映る */
function gunMat(){if(A.gunM)return A.gunM;const m=new T.MeshStandardMaterial({vertexColors:true,metalness:.65,roughness:.38,envMapIntensity:1});
 m.onBeforeCompile=sh=>{sh.fragmentShader=sh.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
  {float sat=max(vColor.r,max(vColor.g,vColor.b))-min(vColor.r,min(vColor.g,vColor.b));float w=smoothstep(.025,.07,sat);roughnessFactor=mix(roughnessFactor,.72,w);}`)
  .replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
  {float sat2=max(vColor.r,max(vColor.g,vColor.b))-min(vColor.r,min(vColor.g,vColor.b));metalnessFactor*=1.-smoothstep(.025,.07,sat2);}`);};
 m.customProgramCacheKey=()=>'gunpbr';return A.gunM=m;}
function prepGun(gltf){''')
R("const m=new T.InstancedMesh(geo,A.ok?new T.MeshToonMaterial({vertexColors:true,gradientMap:A.gd}):new T.MeshLambertMaterial({color:0x444a55}),80);",
  "const m=new T.InstancedMesh(geo,A.ok?gunMat():new T.MeshLambertMaterial({color:0x444a55}),80);")
# 床の銃は横に寝かせて置く。光る輪はうっすら
R("function dropGun(t,x,z,mag,res){fg.push({t,x,z,y:H(x,z),", "function dropGun(t,x,z,mag,res){fg.push({t,x,z,y:H(x,z),ry:Math.random()*6.28,")
R("tmpO.position.set(f.x,f.y+.6+Math.sin(gT*2.5+f.x)*.1,f.z);tmpO.rotation.set(0,gT*1.2+f.z,0);", "tmpO.position.set(f.x,f.y+.1,f.z);tmpO.rotation.set(0,f.ry,Math.PI/2);")
R("fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.8,blending:T.AdditiveBlending,", "fgR=new T.InstancedMesh(rg,new T.MeshBasicMaterial({transparent:true,opacity:.22,blending:T.AdditiveBlending,")
R("const FGC=[0x3fa9ff,0x45e07a,0xb06bff,0xffa23f,0x2fd3c0];", "const FGC=[0xd8d4c8,0xd8d4c8,0xd8d4c8,0xd8d4c8,0xd8d4c8];")
# マークスマンもスコープで覗く（照準器つきのモデルなので）
R("rng:450,fov:32,res:20,add:10,m:4,", "rng:450,fov:30,res:20,add:10,scope:1,m:4,")

# ---------- アイテム：包帯・アーマー修理キット ----------
R("const GEO_POT=potGeo(0xff4d78),GEO_SHP=potGeo(0x3fa9ff),", '''const GEO_POT=mergeCol([[new T.CylinderGeometry(.1,.1,.17,16),0xe4e0d4,MX(0,0,0,0,0,Math.PI/2)],[new T.CylinderGeometry(.04,.04,.175,10),0xb8b0a0,MX(0,0,0,0,0,Math.PI/2)],[new T.BoxGeometry(.17,.012,.07),0xd8d2c4,MX(0,-.1,.05)]]),
 GEO_SHP=mergeCol([[new T.BoxGeometry(.36,.44,.07),0x3d4234],[new T.BoxGeometry(.38,.06,.08),0x2a2d26,MX(0,.12,0)],[new T.BoxGeometry(.38,.06,.08),0x2a2d26,MX(0,-.12,0)],[new T.BoxGeometry(.12,.08,.09),0x5a5e50,MX(0,0,0)]]),''')
R("PK_SC=[1.25,1.5,1.1,1.5]", "PK_SC=[1.2,1.3,1.1,1.1]")
R("function itemInit(){if(pkM)return;const mat=A.gd?new T.MeshToonMaterial({vertexColors:true,gradientMap:A.gd}):new T.MeshLambertMaterial({vertexColors:true});",
  "function itemInit(){if(pkM)return;const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.75,metalness:.05});")
R("const HEAL=[{n:'医療キット',s:'医療キット',dur:4,hp:100,max:2,item:0},{n:'回復ポーション',s:'回復薬',dur:1.6,hp:25,max:4,item:1},{n:'シールドポーション',s:'シールド',dur:2,sh:50,max:3,item:3}];",
  "const HEAL=[{n:'医療キット',s:'医療キット',dur:5,hp:100,max:2,item:0},{n:'包帯',s:'包帯',dur:2.5,hp:20,max:6,item:1},{n:'アーマー修理キット',s:'アーマー',dur:3,sh:50,max:3,item:3}];")
R("toast('シールドは満タン')", "toast('アーマーは満タン')")
# 床のアイテムは置いたまま（浮かせて回さない）
R("tmpO.position.set(p.x,p.y+.55+Math.sin(gT*3+p.x)*.15,p.z);tmpO.rotation.set(0,gT*1.8+p.x,0);", "tmpO.position.set(p.x,p.y+.14,p.z);tmpO.rotation.set(0,p.x*3.7,0);")

# ---------- エフェクト：現実的な色（体＝赤い血しぶき、アーマー＝灰、地面＝土ぼこり） ----------
R("hitFx(h.p,h.hd?0xff3b6b:shHit?0x58b8ff:0xffffff,h.hd?18:12,h.hd?6:4.5);if(!a.alive)hitFx([a.pos.x,a.pos.y+1.1,a.pos.z],0xffffff,24,7);",
  "hitFx(h.p,h.hd?0x8a0c0c:shHit?0x9aa0a4:0x7a1010,h.hd?16:10,h.hd?4:3);if(!a.alive)hitFx([a.pos.x,a.pos.y+1.1,a.pos.z],0x5a0c0c,18,4);")
R("new T.PointsMaterial({size:13,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,depthTest:false,fog:false})",
  "new T.PointsMaterial({size:8,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,depthTest:false,fog:false})")
R("new T.PointsMaterial({size:44,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,depthTest:false,fog:false})",
  "new T.PointsMaterial({size:18,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,depthTest:false,fog:false})")
R("spark([tB[j],tB[j+1],tB[j+2]],0xff3fd8)", "spark([tB[j],tB[j+1],tB[j+2]],0xa89a7c)")
R("new T.PointsMaterial({size:.8,map:sTex,vertexColors:true,transparent:true,blending:T.AdditiveBlending,depthWrite:false,fog:false})",
  "new T.PointsMaterial({size:1.1,map:sTex,vertexColors:true,transparent:true,depthWrite:false,fog:false})")
R("new T.PointsMaterial({size:7,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,fog:false})",
  "new T.PointsMaterial({size:4,sizeAttenuation:false,map:sTex,vertexColors:true,transparent:true,depthWrite:false,fog:false})")

# ---------- ブルーゾーン（ストームの代わり） ----------
R("c1:{value:new T.Color(0x8a3dff)},c2:{value:new T.Color(0xd9a8ff)}", "c1:{value:new T.Color(0x1f5cff)},c2:{value:new T.Color(0x86b4ff)}")
R("toast(`ストーム収縮まで残り${Math.ceil(p[0]-st.t)}秒`,3,'#d9a8ff')", "toast(`ブルーゾーン収縮まで残り${Math.ceil(p[0]-st.t)}秒`,3,'#9cc0ff')")
R("toast('ストームの収縮が始まった！安全地帯へ急げ',3,'#d9a8ff')", "toast('ブルーゾーンが迫ってくる！安全地帯へ急げ',3,'#9cc0ff')")
R("feedAdd(src?src.name:'ストーム',", "feedAdd(src?src.name:'ブルーゾーン',")
R("tx='ストーム最終段階';else{const p=PH[st.ph];tx=st.mode===0?`ストーム収縮まで ${fmt(p[0]-st.t)}`:`ストーム収縮中 ${fmt(st.T-st.t)}`;}",
  "tx='ブルーゾーン最終段階';else{const p=PH[st.ph];tx=st.mode===0?`ブルーゾーン収縮まで ${fmt(p[0]-st.t)}`:`ブルーゾーン収縮中 ${fmt(st.T-st.t)}`;}")
R("c.fillStyle='rgba(155,77,255,.5)';", "c.fillStyle='rgba(40,90,255,.42)';")
R("c.fillStyle='#ffd23f';c.strokeStyle='#1a1300';", "c.fillStyle='#f2b13a';c.strokeStyle='#1a1300';")
R("if(cd<0)col=[47,159,214];else if(cd<7)col=[232,211,154];else{const e=[regAt(x+3,z),regAt(x,z+3)];col=e.some(v=>v&&v!==rg)?[196,173,120]:MEAD.some(m=>Math.hypot(x-m.x,z-m.z)<m.r)?[143,216,98]:(RC[rg]||[108,191,74]);}",
  "if(cd<0)col=[40,72,84];else if(cd<7)col=[176,164,134];else{const e=[regAt(x+3,z),regAt(x,z+3)];col=e.some(v=>v&&v!==rg)?[132,116,90]:MEAD.some(m=>Math.hypot(x-m.x,z-m.z)<m.r)?[112,128,74]:(RC[rg]||[96,110,64]);}")
R("c.fillStyle='#e9e2d4';houses.forEach", "c.fillStyle='#c4bfb4';houses.forEach")

# ---------- FPS視点 ----------
R("ren.shadowMap.enabled=true;", "ren.shadowMap.enabled=true;ren.info.autoReset=false; /* FPSでは2回描くので、描画数は1フレーム分まとめて数える */")
R("if(e.code==='KeyR')reload();", "if(e.code==='KeyR')reload();if(e.code==='KeyV'&&!e.repeat)toggleView();")
R("$('bRel').addEventListener('pointerdown',e=>{e.preventDefault();reload();});",
  "$('bRel').addEventListener('pointerdown',e=>{e.preventDefault();reload();});\n$('bView').addEventListener('pointerdown',e=>{e.preventDefault();toggleView();});")
R("seg('sMd',[[1,'Vanguard'],[0,'仮モデル']],'md');", "seg('sMd',[[1,'Vanguard'],[0,'仮モデル']],'md');seg('sVw',[['tps','三人称'],['fps','一人称']],'view');$('bView').classList.toggle('on',S.view==='fps');")
R("function tipOf(a,out){const man=a.man;", "function tipOf(a,out){const man=a.man;\n if(a.isP&&VM.on&&VM.gun){VM.gun.updateWorldMatrix(true,false);tipV.copy(VM.muz);VM.gun.localToWorld(tipV);out[0]=tipV.x;out[1]=tipV.y;out[2]=tipV.z;return out;}")
R("flash.visible=!scoped;flashT=.05;", "flash.visible=!scoped&&!VM.on;VM.fl=.05;flashT=.05;VM.kick=Math.min(1.4,VM.kick+(W.scope?1:W.pel>1?1:.42));")
R("else{if(man.itm)man.itm.visible=false;man.piv.visible=!!man.spec;holdGun(", "else{if(man.itm)man.itm.visible=false;man.piv.visible=!!man.spec&&!(a.isP&&P._so);holdGun(")
R("if(scoped){cam.position.set(P.pos.x,py,P.pos.z);P.camD=.5;P.man.g.visible=false;}",
  "const fps=fpsOn();bodyShadowOnly(fps);\n if(fps){const ey=py+.03-(P.sliding?.08:0);VM.ey=VM.ey==null||Math.abs(VM.ey-ey)>1.5?ey:VM.ey+(ey-VM.ey)*Math.min(1,dt*16);cam.position.set(P.pos.x+fv.x*.12,VM.ey,P.pos.z+fv.z*.12);P.camD=.05;P.man.g.visible=true;}\n else if(scoped){cam.position.set(P.pos.x,py,P.pos.z);P.camD=.5;P.man.g.visible=false;}")
R("el.cross.style.opacity=scoped?0:1;", "el.cross.style.opacity=scoped||(VM.on&&adsT>.55)?0:1;")
R("camUpd(dt);for(const a of actors)animMan(a,dt);", "camUpd(dt);vmUpd(dt);for(const a of actors)animMan(a,dt);")
R("const t1=performance.now();ren.render(scene,cam);perf(", "const t1=performance.now();ren.info.reset();ren.render(scene,cam);\n  if(VM.on&&(state==='play'||state==='pause')){ren.autoClear=false;ren.clearDepth();ren.render(VM.scene,VM.cam);ren.autoClear=true;}\n  perf(")
R("function toMenu(){state='menu';", "function toggleView(){S.view=S.view==='fps'?'tps':'fps';save();if(segSet.view)segSet.view();$('bView').classList.toggle('on',S.view==='fps');if(state==='play')toast(S.view==='fps'?'一人称視点（FPS）':'三人称視点（TPS）',1.2,'#fff');}\nfunction toMenu(){state='menu';")
R("window.__SL={ren,scene,", "window.__SL={P:()=>P,S,cam,VM,A,ren,scene,")

VMCODE = r'''
/* ---------- 一人称視点（FPS） ----------
   腕と銃は別のシーンに置き、景色を描いた後に奥行きだけ消して手前に重ねて描く（壁に銃がめり込まない）。
   自分の体は見えない材質（影だけ落とす）にする。腕は迷彩の袖と手袋をコードで作り、2本の骨のIKで肘の位置を決める */
const fpsOn=()=>S.view==='fps'&&!!P&&P.alive;
function bodyShadowOnly(on){if(!P||P.man.box||P._so===on)return;P._so=on;P.man.m.traverse(o=>{if(o.isSkinnedMesh&&o.material){o.material.colorWrite=!on;o.material.depthWrite=!on;}});}
const VM={scene:new T.Scene(),cam:new T.PerspectiveCamera(64,1,.01,30),gp:new T.Group(),gun:null,gi:-1,muz:new T.Vector3(),dot:new T.Vector3(),kick:0,sw:new T.Vector2(),ph:0,spK:0,hk:0,fl:0,on:false,ey:null,sight:null};
VM.scene.add(VM.cam);VM.cam.add(VM.gp);VM.scene.environment=scene.environment;
VM.scene.add(new T.HemisphereLight(0xc4d4e4,0x5b5544,.75));
VM.sun=new T.DirectionalLight(0xfff0dc,2.3);VM.scene.add(VM.sun,VM.sun.target);
{const armM=new T.MeshStandardMaterial({map:TX.camo,roughness:.92,metalness:0}),glvM=new T.MeshStandardMaterial({color:0x2a2a27,roughness:.72,metalness:.04});
 const lg=new T.CylinderGeometry(.8,1,1,14,1,true);lg.translate(0,.5,0);
 const mk=()=>{const o=new T.Mesh(lg,armM);VM.cam.add(o);return o;};
 const hand=(l)=>{const g=new T.Group(),pm=new T.Mesh(new T.BoxGeometry(.075,.085,.1),glvM),fg=new T.Mesh(new T.BoxGeometry(.082,.04,.07),glvM),th=new T.Mesh(new T.BoxGeometry(.025,.025,.06),glvM),cf=new T.Mesh(new T.CylinderGeometry(.043,.047,.07,12),armM);
  fg.position.set(l?.0:0,-.05,-.035);th.position.set(l?-.04:.04,.02,-.04);cf.rotation.x=Math.PI/2;cf.position.set(0,0,.08);g.add(pm,fg,th,cf);VM.cam.add(g);return g;};
 VM.arm={rU:mk(),rF:mk(),lU:mk(),lF:mk(),rH:hand(0),lH:hand(1)};
 /* ドットサイト（SMG用）：赤い点が画面の真ん中に来るように覗く */
 const sg=new T.Group(),sm=new T.MeshStandardMaterial({color:0x1d1e1f,roughness:.5,metalness:.6});
 const bx=(w,h,d,x,y,z)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),sm);o.position.set(x,y,z);sg.add(o);};
 bx(.03,.012,.055,0,.006,0);bx(.005,.034,.008,-.016,.027,-.012);bx(.005,.034,.008,.016,.027,-.012);bx(.037,.005,.008,0,.046,-.012);
 const dot=new T.Mesh(new T.SphereGeometry(.0013,8,6),new T.MeshBasicMaterial({color:0xff2020,toneMapped:false}));dot.position.set(0,.026,-.012);sg.add(dot);
 const ln=new T.Mesh(new T.PlaneGeometry(.028,.03),new T.MeshStandardMaterial({color:0x6a8090,transparent:true,opacity:.14,roughness:.05,metalness:.3}));ln.position.set(0,.027,-.012);sg.add(ln);
 VM.sightG=sg;
 const fs=new T.Sprite(new T.SpriteMaterial({map:sTex,color:0xffc070,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}));fs.scale.setScalar(.16);fs.visible=false;VM.flash=fs;VM.gp.add(fs);}
/* 2本の骨のIK：肩S→手首Wの間で、肘を pole の側に曲げる */
const kS=new T.Vector3(),kW=new T.Vector3(),kE=new T.Vector3(),kD=new T.Vector3(),kP=new T.Vector3(),kY=new T.Vector3(0,1,0),kQ=new T.Quaternion();
function ik2(S0,W0,l1,l2,pole,out){kD.subVectors(W0,S0);const d=Math.min(kD.length(),l1+l2-.002);kD.normalize();const x=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-x*x));
 kP.copy(pole);kP.addScaledVector(kD,-kP.dot(kD)).normalize();return out.copy(S0).addScaledVector(kD,x).addScaledVector(kP,h);}
function limb(m,a,b,r){kD.subVectors(b,a);const L=kD.length();m.position.copy(a);m.quaternion.setFromUnitVectors(kY,kD.multiplyScalar(1/L));m.scale.set(r,L,r);}
function vmGun(){const i=P.cur;if(i===VM.gi)return;VM.gi=i;if(VM.gun){VM.gp.remove(VM.gun);VM.gun=null;}if(VM.sightG.parent)VM.gp.remove(VM.sightG);if(i<0||!A.ok)return;
 const W=WD[i],src=A.guns[W.m],g=src.clone(),k=W.len/src.userData.len,sy=k*W.th;g.scale.set(sy,sy,k);
 VM.gp.add(g);VM.gun=g;const top=src.userData.top*sy;VM.top=top;
 VM.muz.set(0,.012/sy,-src.userData.len*.5);VM.flash.position.set(0,.012,-W.len*.52);
 /* 覗く高さ：ARはキャリングハンドルと照星、ショットガンは銃身の上の照星、SMGはドットサイト */
 if(W.s==='SMG'){VM.sightG.position.set(0,top-.004,W.len*.06);VM.gp.add(VM.sightG);VM.dot.set(0,top-.004+.026,W.len*.06-.012);}
 else VM.dot.set(0,W.s==='AR'?top-.008:top+.006,0);
 VM.rG=new T.Vector3(0,-.075,W.len*.14);VM.lG=new T.Vector3(0,-.045,-Math.min(.36,W.len*.33));}
const vH=new T.Vector3(),vB2=new T.Vector3(),vC2=new T.Vector3(),vE=new T.Vector3(),vQ=new T.Quaternion(),vEu=new T.Euler(),SHR=new T.Vector3(.2,-.3,.2),SHL=new T.Vector3(-.23,-.33,.14),POR=new T.Vector3(.7,-1,.1),POL=new T.Vector3(-.6,-1,-.1);
function vmUpd(dt){const W=curW();VM.on=fpsOn()&&state==='play'&&P.cur>=0&&!scoped&&A.ok;if(!VM.on){VM.flash.visible=false;return;}vmGun();if(!VM.gun){VM.on=false;return;}
 VM.cam.position.copy(cam.position);VM.cam.quaternion.copy(cam.quaternion);if(VM.cam.aspect!==cam.aspect){VM.cam.aspect=cam.aspect;VM.cam.updateProjectionMatrix();}
 const vf=64-18*adsT;if(Math.abs(VM.cam.fov-vf)>.05){VM.cam.fov=vf;VM.cam.updateProjectionMatrix();}
 VM.sun.position.copy(cam.position).addScaledVector(SUND,10);VM.sun.target.position.copy(cam.position);
 const a=adsT*adsT*(3-2*adsT),hip=1-a*.88;
 /* 視点を回したとき銃が少し遅れてついてくる */
 VM.sw.x+=((-mdx*.0009-tdx*.0016)-VM.sw.x)*Math.min(1,dt*10);VM.sw.y+=((-mdy*.0009-tdy*.0016)-VM.sw.y)*Math.min(1,dt*10);VM.sw.clampScalar(-.06,.06);
 /* 歩くと揺れる（走るともっと） */
 const mv=Math.min(1.4,P.ground?P.mv:0);VM.ph+=dt*(5+mv*6)*Math.min(1,mv*2);const bx=Math.sin(VM.ph)*.011*mv,by=-Math.abs(Math.cos(VM.ph))*.009*mv;
 VM.spK+=((P.sprinting&&P.mv>.5?1:0)-VM.spK)*Math.min(1,dt*8);VM.kick*=Math.exp(-dt*11);
 const rel=P.relT>0?1-P.relT/W.rel:-1,rk=rel>=0?Math.sin(Math.min(1,rel)*Math.PI):0;VM.hk+=((P.heal?1:0)-VM.hk)*Math.min(1,dt*8);
 const br=(.6+.4*Math.sin(gT*1.3))*.002*(1-a);
 VM.gp.position.set(.165*hip+bx*hip-.03*VM.spK-.02*rk+VM.sw.x*.3, (-.17+by+br)*hip-.07*VM.spK-.06*rk-.38*VM.hk-VM.sw.y*.25+(P.ground?0:clamp(-P.vy*.002,-.02,.02)), -.36*hip+VM.kick*.055+.04*VM.spK);
 const ap=new T.Vector3(-VM.dot.x,-VM.dot.y,-.3-VM.dot.z);VM.gp.position.lerp(ap,a);VM.gp.position.z+=VM.kick*.05*a;
 vEu.set(VM.kick*.07+VM.sw.y*.8-.35*VM.spK-.25*rk+(1-a)*.02, -.035*hip+VM.sw.x*1.2+.5*VM.spK, .25*VM.spK+.6*rk-VM.sw.x*.6*hip,'YXZ');VM.gp.quaternion.setFromEuler(vEu);
 VM.fl=Math.max(0,VM.fl-dt);VM.flash.visible=VM.fl>0;if(VM.flash.visible)VM.flash.material.rotation=Math.random()*6.28;
 /* 腕：手は銃の握り（右）と前の握り（左）。リロード中は左手が弾倉を抜き差しする */
 VM.gp.updateMatrix();
 const rH=vH.copy(VM.rG).applyMatrix4(VM.gp.matrix),lT=vB2.copy(VM.lG);
 if(rel>=0){const t=rel;let mg=new T.Vector3(0,-.13,VM.rG.z-.07);if(t<.18)lT.lerp(mg,t/.18);else if(t<.45)lT.copy(mg).add(new T.Vector3(-.05,-.22*Math.sin((t-.18)/.27*Math.PI),.05*Math.sin((t-.18)/.27*Math.PI)));else if(t<.62)lT.copy(mg);else lT.lerp(mg,1-(t-.62)/.38);}
 lT.applyMatrix4(VM.gp.matrix);
 const AR=VM.arm;VM.gp.getWorldQuaternion(vQ);AR.rH.position.copy(rH);AR.lH.position.copy(lT);AR.rH.quaternion.copy(VM.gp.quaternion);AR.lH.quaternion.copy(VM.gp.quaternion);
 const wr=vC2.set(0,-.01,.1).applyQuaternion(VM.gp.quaternion).add(rH),wl=new T.Vector3(.0,-.012,.1).applyQuaternion(VM.gp.quaternion).add(lT);
 ik2(SHR,wr,.3,.29,POR,vE);limb(AR.rU,SHR,vE,.058);limb(AR.rF,vE,wr,.05);
 const e2=ik2(SHL,wl,.3,.3,POL,new T.Vector3());limb(AR.lU,SHL,e2,.058);limb(AR.lF,e2,wl,.05);}
'''
R("\n/* ---------- HUD ---------- */", VMCODE + "\n/* ---------- HUD ---------- */")
open(P, 'w', encoding='utf-8').write(s)
print('patch2 ok', len(s))
