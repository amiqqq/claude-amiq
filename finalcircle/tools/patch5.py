# ファイナルサークル その5：軽量化（レイ判定のマス分け、使っていない粒を画面外へ、地形シェーダーを軽く）とGPUの確認
import sys
P=sys.argv[1];s=open(P,encoding='utf-8').read()
def R(a,b,c=1):
    global s
    n=s.count(a)
    if n!=c: raise SystemExit(f'found {n}: {a[:90]!r}')
    s=s.replace(a,b)
# ---------- レイ判定：16mマスをたどって、通り道のマスの障害物だけ調べる（全部の障害物を毎回調べていた） ----------
R("function rayObs(o,d,maxT){let best=maxT;for(const b of obs){const t=slab(o,d,b,best);if(t>=0&&t<best)best=t;}return best;}",
"""let RG=null,rSt=0;
function rayObs(o,d,maxT){if(!RG){RG=new Map();for(const b of obs){b.st=0;const i0=Math.floor(b[0]/16),i1=Math.floor(b[3]/16),j0=Math.floor(b[2]/16),j1=Math.floor(b[5]/16);
  for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){const k=i*4096+j;let c=RG.get(k);if(!c)RG.set(k,c=[]);c.push(b);}}}
 const st=++rSt;let best=maxT,i=Math.floor(o[0]/16),j=Math.floor(o[2]/16);const ax=Math.abs(d[0]),az=Math.abs(d[2]),sx=d[0]>0?1:-1,sz=d[2]>0?1:-1;
 const tdx=ax>1e-9?16/ax:1e9,tdz=az>1e-9?16/az:1e9;let tmx=ax>1e-9?(sx>0?(i+1)*16-o[0]:o[0]-i*16)/ax:1e9,tmz=az>1e-9?(sz>0?(j+1)*16-o[2]:o[2]-j*16)/az:1e9;
 for(let n=0;n<200;n++){const c=RG.get(i*4096+j);if(c)for(const b of c){if(b.st===st)continue;b.st=st;const t=slab(o,d,b,best);if(t>=0&&t<best)best=t;}
  const tn=Math.min(tmx,tmz);if(best<=tn||tn>=maxT)break;if(tmx<tmz){i+=sx;tmx+=tdx;}else{j+=sz;tmz+=tdz;}}
 return best;}""")
# ---------- 使い終わった粒は画面のはるか下へ（原点に残ったままだと近くで大きな四角として描かれ続ける） ----------
R("function updHitFx(dt){for(let i=0;i<HN;i++){if(hLife[i]<=0){hCol[i*4+3]=0;continue;}",
  "function updHitFx(dt){for(let i=0;i<HN;i++){if(hLife[i]<=0){hCol[i*4+3]=0;hPos[i*3+1]=-1e5;continue;}")
R("for(let i=0;i<FN;i++){if(fLife[i]>0)fLife[i]-=dt;const k=Math.max(0,fLife[i]/.1);",
  "for(let i=0;i<FN;i++){if(fLife[i]>0)fLife[i]-=dt;else fPos[i*3+1]=-1e5;const k=Math.max(0,fLife[i]/.1);")
R("for(let i=0;i<TN;i++){const j=i*3;if(!tOn[i]){bCol[i*4+3]=0;continue;}", "for(let i=0;i<TN;i++){const j=i*3;if(!tOn[i]){bCol[i*4+3]=0;bPos[j+1]=-1e5;continue;}")
R("for(let i=0;i<SN;i++){let k=0;if(sLife[i]>0){sLife[i]-=dt;k=Math.max(0,sLife[i]/.16);}", "for(let i=0;i<SN;i++){let k=0;if(sLife[i]>0){sLife[i]-=dt;k=Math.max(0,sLife[i]/.16);}else sPos[i*3+1]=-1e5;")
R("for(let i=0;i<SMN;i++){if(smLife[i]<=0){smCol[i*4+3]=0;continue;}", "for(let i=0;i<SMN;i++){if(smLife[i]<=0){smCol[i*4+3]=0;smPos[i*3+1]=-1e5;continue;}")
# ---------- 地形：混ぜる量が0の素材は読まない、草の2枚目は遠くだけ ----------
R("""  vec3 g1=mapTexelToLinear(texture2D(map,vW)).rgb,g2=mapTexelToLinear(texture2D(map,vW*.19+.5)).rgb;
  vec3 gr=mix(g1,g2,.45)*(.7+.45*mac);""", """  vec3 gr=mapTexelToLinear(texture2D(map,vW)).rgb*(.7+.45*mac);""")
R("""  vec3 dt=mapTexelToLinear(texture2D(tD,vW*.8)).rgb,rk=mapTexelToLinear(texture2D(tR,vW*.45)).rgb,sd=mapTexelToLinear(texture2D(tS,vW*1.3)).rgb;
  float wd=clamp(vS.x+(mac2-.5)*.7,0.,1.);
  vec3 c=mix(gr,dt,smoothstep(.32,.68,wd));c=mix(c,rk,smoothstep(.35,.65,vS.y));c=mix(c,sd,smoothstep(.3,.7,vS.z));c=mix(c,mapTexelToLinear(texture2D(tA,vW*.6)).rgb*.62,smoothstep(.35,.6,vR));""",
"""  float wd=smoothstep(.32,.68,clamp(vS.x+(mac2-.5)*.7,0.,1.)),wr=smoothstep(.35,.65,vS.y),ws=smoothstep(.3,.7,vS.z),wa=smoothstep(.35,.6,vR);vec3 c=gr;
  if(wd>.001)c=mix(c,mapTexelToLinear(texture2D(tD,vW*.8)).rgb,wd);
  if(wr>.001)c=mix(c,mapTexelToLinear(texture2D(tR,vW*.45)).rgb,wr);
  if(ws>.001)c=mix(c,mapTexelToLinear(texture2D(tS,vW*1.3)).rgb,ws);
  if(wa>.001)c=mix(c,mapTexelToLinear(texture2D(tA,vW*.6)).rgb*.62,wa);""")
R("const TL=new T.TextureLoader(),ANI=Math.min(8,ren.capabilities.getMaxAnisotropy());", "const TL=new T.TextureLoader(),ANI=Math.min(4,ren.capabilities.getMaxAnisotropy());")
# ---------- 使っているGPUを確認（ブラウザがソフトウェア描画になっていると極端に遅い） ----------
R("addEventListener('resize',resize);", """addEventListener('resize',resize);
const GPU=(()=>{try{const gl=ren.getContext(),e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);}catch(e){return '不明';}})();
const GPU_SOFT=/swiftshader|llvmpipe|software|basic render|microsoft basic/i.test(GPU);""")
R("影 ${ren.shadowMap.enabled?'あり':'なし'}`;", "影 ${ren.shadowMap.enabled?'あり':'なし'}\\nGPU ${GPU.replace(/ANGLE \\(|\\)$|Direct3D11 vs_5_0 ps_5_0, D3D11|, /g,' ').trim().slice(0,46)}`;")
R("""<div id="ld">モデル読み込み中…<div><i id="ldB"></i></div></div>""", """<div id="ld">モデル読み込み中…<div><i id="ldB"></i></div></div>
 <p id="gpuW" class="help hidden" style="color:#ffb4a8"></p>""")
R("applyQuality();requestAnimationFrame(loop);loadAll();", "applyQuality();requestAnimationFrame(loop);loadAll();\nif(GPU_SOFT){const w=$('gpuW');w.classList.remove('hidden');w.textContent='注意：ブラウザがグラフィックボードを使わずに描いています（'+GPU.slice(0,40)+'）。このままだと極端に遅くなります。ブラウザの設定で「グラフィック アクセラレーション」を有効にしてください。';}")
open(P,'w',encoding='utf-8').write(s);print('patch5 ok')
