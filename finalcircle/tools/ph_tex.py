import sys,os,numpy as np,cv2
R,O,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
os.makedirs(OUT,exist_ok=True)
# old name: (ph id, rotate90, bake strength)
M={'grass':('forrest_ground_01',0,0),'dirt':('brown_mud_leaves_01',0,0),'rock':('rock_face',0,.35),'sand':('coast_sand_01',0,0),
   'brick':('red_brick_03',0,.55),'plaster':('painted_plaster_wall',0,.4),'wood':('weathered_planks',1,.5),'concrete':('concrete_floor_worn_001',0,.4),
   'asphalt':('asphalt_02',0,.3),'shingle':('roof_tiles_14',0,.6),'corr':('corrugated_iron',0,.9)}
L=np.array([-.45,.55,.70]);L/=np.linalg.norm(L)
def rd(p):return cv2.imread(p,cv2.IMREAD_COLOR)[:,:,::-1].astype(np.float32)/255
for old,(pid,rot,bk) in M.items():
    d=rd(f'{R}/{pid}/{pid}_diff_1k.jpg');n=rd(f'{R}/{pid}/{pid}_nor_gl_1k.jpg')*2-1
    if bk:
        s=np.clip((n@L)/L[2],0,1.6);d=d*(1-bk+bk*s[...,None])
    if rot:d=np.rot90(d).copy()
    if old=='dirt':g_=d.mean(2,keepdims=True);d=g_+(d-g_)*.4  # 赤みと葉の緑を抑える
    om=cv2.imread(f'{O}/{old}.jpg')[:,:,::-1].reshape(-1,3).mean(0)/255
    if old=='grass':om=np.array([84,94,60])/255.  # 元の草より落ち着いた自然な緑
    # sRGB -> linear mean matching
    lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,0),1/2.4)-.055)
    dl=lin(np.clip(d,0,1));ol=lin(om);dl*=ol/dl.reshape(-1,3).mean(0)
    out=np.clip(srgb(np.clip(dl,0,1))*255+.5,0,255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/{old}.jpg',out[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,86])
n=cv2.imread(f'{R}/forrest_ground_01/forrest_ground_01_nor_gl_1k.jpg');cv2.imwrite(f'{OUT}/grass_n.jpg',n,[cv2.IMWRITE_JPEG_QUALITY,90])
# HDRI: 1K, clamp the sun so it doesn't add light from a different direction than the game's sun
h=cv2.imread(f'{R}/../hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr',cv2.IMREAD_UNCHANGED)
h=cv2.resize(h,(1024,512),interpolation=cv2.INTER_AREA);print('hdr max',h.max(),'mean',h.mean())
h=np.minimum(h,3.0);cv2.imwrite(f'{OUT}/sky.hdr',h)
