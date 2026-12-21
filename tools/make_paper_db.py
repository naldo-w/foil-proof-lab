#!/usr/bin/env python3
"""有紙色資料庫的紙材（馬諦斯 Colors Matt、Colors Cotton）逐色切紙紋，另加 Gmund Hanf 三款。
每色用自己那張照片：key＝<紙材>@<色號>（例：matisse@F6137），檔案 swatch/paper/<key>.webp；3D 依「紙材＋目前紙色」找對應紙紋，找不到就用紙材的底紋。
比例（每 mm 幾 px）：照片沒有尺，用代理商標籤字估——Cotton 單張近拍 DSC03033 的整張紙寬 148mm → 21.5 px/mm；同一套標籤字（德國馬諦斯…）在 Cotton 色卡與 Matt 大圖上的字寬換算：Cotton 色卡 ≈ 18.2、Matt 大圖 ≈ 17.1（DSC03313/16/17 另一批 ×1.81 ≈ 31）；Hanf 色片假設和 Cotton 色片一樣大（≈ 56mm）→ ≈ 8.2，最不確定。
裁切：在指定範圍內找細節最多（最清楚）的一塊，避開標籤字與色片邊緣。
用法：python3 tools/make_paper_db.py --mat <馬諦斯大圖資料夾> --hanf <Hanf 照片資料夾> [--only key,...]"""
import argparse, json, pathlib, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from make_paper_big import height_map, seamless

MAT={'DSC03040':'F6146','DSC03042':'F6184','DSC03043':'F6127','DSC03044':'F6112','DSC03045':'F6111','DSC03046':'F6136','DSC03047':'F6194','DSC03048':'F6135','DSC03049':'F6192','DSC03050':'F6154','DSC03051':'F6104','DSC03052':'F6106','DSC03053':'F6138','DSC03054':'F6137','DSC03055':'F6131','DSC03056':'F6186','DSC03057':'F6132','DSC03058':'F6128','DSC03059':'F6103','DSC03060':'F6172','DSC03061':'F6162','DSC03062':'F6144','DSC03063':'F6101','DSC03064':'F6134','DSC03065':'F6155','DSC03066':'F6159','DSC03067':'F6190','DSC03068':'F6114','DSC03069':'F6191','DSC03070':'F6160','DSC03071':'F6145','DSC03072':'F6125','DSC03073':'F6185','DSC03074':'F6123','DSC03075':'F6193','DSC03076':'F6157','DSC03077':'F6163','DSC03078':'F6189','DSC03079':'F6187','DSC03080':'F6188','DSC03081':'F6110','DSC03313':'F6107','DSC03316':'F6116','DSC03317':'F6121','F6149':'F6149','F6150':'F6150','F6199':'F6199'}
# key → (目錄, 檔名, px/mm, 搜尋範圍（佔整張的比例 x0,y0,x1,y1）, 邊長 px, 紙色從照片取並以白紙底白平衡的範圍或 None)
def jobs(a):
    J={}
    for f,c in MAT.items():
        big=f in ('DSC03313','DSC03316','DSC03317')
        J['matisse' if c=='F6150' else 'matisse@'+c]=(a.mat,f+'.png',31.0 if big else 17.1,(.06,.12,.62,.9),1024 if big else 768,None)
    # Colors Cotton：底紋用 FCC03 單張近拍（最清楚）；其餘四色用色卡上的色片
    # 色卡上的色片照得太柔（同一色 FCC03：色片 σ 5.2、單張近拍 11.4），看不出紋理，所以 5 色共用單張近拍這一張
    J['cotton']=(a.mat,'DSC03033.png',21.5,(.31,.69,.72,.93),1024,None)
    for c,box in {'hanf10':(560,122,1011,582),'hanf50':(562,773,1015,1226),'hanf100':(567,1422,1017,1880)}.items():
        x0,y0,x1,y1=box; J[c]=(a.hanf,'0c116f8b-caaf-4c83-ab01-667dea4bbf21',8.2,('px',x0+22,y0+22,x1-22,y1-22),400,(1100,1000,1500,1400))
    return J

def sharpest(g,box,n):
    """範圍內 1.5px 高通能量最大的 n×n（步長 n/8）"""
    a=np.asarray(g,dtype=np.float32); hp=np.abs(a-np.asarray(g.filter(ImageFilter.GaussianBlur(1.5)),dtype=np.float32))
    x0,y0,x1,y1=box; best=None; st=max(8,n//8)
    for y in range(y0,y1-n+1,st):
        for x in range(x0,x1-n+1,st):
            e=hp[y:y+n,x:x+n].mean()
            if best is None or e>best[0]: best=(e,x,y)
    return best[1],best[2]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--mat',required=True); ap.add_argument('--hanf',required=True); ap.add_argument('--only'); a=ap.parse_args()
    root=pathlib.Path(__file__).resolve().parent.parent; jp=root/'swatch'/'paper-tex.json'; meta=json.loads(jp.read_text())
    for key,(d,fn,pxmm,box,n,wb) in jobs(a).items():
        if a.only and key not in a.only.split(','): continue
        full=ImageOps.exif_transpose(Image.open(pathlib.Path(d)/fn)).convert('RGB'); W,H=full.size; g=full.convert('L')
        if box[0]=='px': bx=box[1:]
        else: bx=(int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H))
        n=min(n,bx[2]-bx[0],bx[3]-bx[1])
        x,y=sharpest(g,bx,n)
        pad=int(pxmm*12); X0,Y0=max(0,x-pad),max(0,y-pad); sub=g.crop((X0,Y0,min(W,x+n+pad),min(H,y+n+pad)))
        h=height_map(sub,pxmm)[y-Y0:y-Y0+n,x-X0:x-X0+n]; sig=float(h.std()) or 1.0
        hm=seamless(np.clip(128+(h-h.mean())*(40/sig),0,255).astype(np.uint8),max(24,n//16))
        p=root/'swatch'/'paper'/(key.replace('@','_')+'.webp'); Image.fromarray(hm).convert('RGB').save(p,'WEBP',quality=80,method=6)
        im=full.crop((x,y,x+n,y+n)); rgb=np.median(np.asarray(im.resize((64,64),Image.BOX)).reshape(-1,3),axis=0)
        lum=float(np.asarray(im.convert('L'),dtype=np.float32).mean())
        m={'file':'swatch/paper/'+p.name,'mm':round(n/pxmm,2),'src':fn[:12],'crop':[x,y,n,n],'sigma':round(sig,2),'rel':round(sig/max(lum,1),4),'regular':False,'pxmm':pxmm}
        if wb:  # 以色卡白紙底白平衡（白紙當 #f2f1ee），取紙色
            bg=np.median(np.asarray(full.crop(wb)).reshape(-1,3),axis=0); c=np.clip(rgb*np.array([242,241,238])/bg,0,255)
            m['color']='#%02x%02x%02x'%tuple(int(v) for v in c)
        m['lum']=round(lum,1); meta[key]=m
        print(f'{key:16} {n/pxmm:5.1f}mm @{x},{y} σ={sig:5.2f} rel={m["rel"]:.4f} {p.stat().st_size/1024:6.1f}KB {m.get("color","")}')
    # 起伏強度：同一款紙不分顏色，實體凹凸一樣；深色照片的高通多半是纖維反光與雜訊，所以用這款紙淺色照片的 σ 中位數當起伏（bsig）
    # Cotton 只有深灰 FCC03 的清楚照片：起伏用色卡上淺色片（FCC01／02 σ≈2.0、相對 0.0112）×2.2（同色色片和近拍的清晰度比）≈ 和馬諦斯相近
    if 'cotton' in meta: meta['cotton']['bsig']=4.4; meta['cotton']['brel']=0.035
    for k in [k for k in meta if k.startswith('cotton@')]: del meta[k]
    # Hanf 照片解析度低（約 8 px/mm），細紋流失，顏色起伏 ×1.4 補回和原圖相近（量 3D 近拍對原圖的相對起伏）
    for k in ('hanf10','hanf50','hanf100'):
        if k in meta: meta[k]['brel']=round(meta[k]['rel']*1.4,4)
    for base in ('matisse',):
        ks=[k for k in meta if k==base or k.startswith(base+'@')]; light=[meta[k]['sigma'] for k in ks if meta[k].get('lum',0)>150 and meta[k].get('pxmm',0)<25]
        if light:
            b=round(float(np.median(light)),2)
            r=round(float(np.median([meta[k]['rel'] for k in ks if meta[k].get('lum',0)>150 and meta[k].get('pxmm',0)<25])),4)   # 顏色起伏也一樣：深色照片的相對起伏被暗部雜訊放大，改用淺色照片的中位數
            for k in ks: meta[k]['bsig']=b; meta[k]['brel']=r
    for k in [k for k in meta if k.startswith('matisseF')]: del meta[k]   # 舊的 4 張 512px 小磚（改成逐色）
    jp.write_text(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__': main()
