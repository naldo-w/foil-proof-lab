#!/usr/bin/env python3
"""新百代（Keaykolour）紙紋：從 N 的實拍（多張名片並排，柔光）切紙紋，取代舊 23mm 小圖推來的紋理。
照片沒有尺：名片寬 90mm 換算 ≈ 12.7 px/mm。避開燙印字與插畫。
01、03 原本有自己的近拍，但那是舊 23mm 小圖推來的（看起來像粉光牆，不像毛氈），改成和其他色號一樣用 24 的實拍紋理。
在 tools/make_paper_old.py 之後跑。
用法：python3 tools/make_paper_kk.py <實拍檔>"""
import sys, json, pathlib
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from make_paper_big import height_map
from make_paper_db import seamless
PX=12.7
CAMP={'shinbaidai@24':1.85,'shinbaidai@35':2.0,'shinbaidai@42':2.05,'shinbaidai@21':1.6,'shinbaidai@26':1.45}   # 26：實拍右上紅卡（沒印編號，最像 26 辣紅）
CROPS={'shinbaidai@24':(1110,700,576),'shinbaidai@21':(2030,870,300)}   # (x, y, 邊長)：24 杉綠名片右下、21 印度黃名片中段
def main():
    root=pathlib.Path(__file__).resolve().parent.parent; jp=root/'swatch'/'paper-tex.json'; meta=json.loads(jp.read_text())
    full=Image.open(sys.argv[1]).convert('RGB'); W,H=full.size; g=full.convert('L').filter(ImageFilter.GaussianBlur(.6))
    for key,(x,y,n) in CROPS.items():
        pad=int(PX*12); X0,Y0=max(0,x-pad),max(0,y-pad); sub=g.crop((X0,Y0,min(W,x+n+pad),min(H,y+n+pad)))
        hh=height_map(sub,PX); lo=np.asarray(Image.fromarray(np.clip(hh+128,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(PX*3)),dtype=np.float32)-128
        h=(hh-lo)[y-Y0:y-Y0+n,x-X0:x-X0+n]; sig=float(h.std()) or 1.0   # 照片光線有大片明暗，再去掉大於約 7mm 的起伏，接縫才不會出現亮帶
        z=(h-h.mean())*(40/sig); z=45*np.tanh(z/45)   # 實拍是斜光，凹處陰影很深，直接用會在淺色紙上變成一道道灰黑痕：兩端壓柔
        hm=seamless(np.clip(128+z,0,255).astype(np.uint8),max(24,n//5))
        p=root/'swatch'/'paper'/(key.replace('@','_')+'.webp'); Image.fromarray(hm).convert('RGB').save(p,'WEBP',quality=82,method=6)
        lum=float(np.asarray(full.crop((x,y,x+n,y+n)).convert('L'),dtype=np.float32).mean())
        m=dict(meta.get(key,{})); m.pop('alias',None)
        m.update({'file':'swatch/paper/'+p.name,'mm':round(n/PX,2),'src':'kk_photo','crop':[x,y,n,n],'sigma':round(sig,2),'rel':round(sig/max(lum,1),4),'regular':False,'pxmm':PX})
        meta[key]=m; print(key,round(n/PX,1),'mm σ',round(sig,2),'rel',m['rel'])
    # 01、03 有自己的近拍、21 有自己的實拍；其他色號和紙材本身都用 24 的紋理（同一款紙，凹凸一樣）
    base=meta['shinbaidai@24']
    for k in [k for k in meta if k=='shinbaidai' or k.startswith('shinbaidai@')]:
        if k in ('shinbaidai@21','shinbaidai@24'): continue
        for f in ('file','mm','src','crop','sigma','rel','pxmm'): meta[k][f]=base[f]
    # 顏色起伏強度（camp）：用實拍 24、21、35、42、紅卡校準（同比例渲染和實拍量細紋起伏），其他色號取中間值 1.7
    for k in [k for k in meta if k=='shinbaidai' or k.startswith('shinbaidai@')]:
        meta[k]['camp']=CAMP.get(k,1.7); meta[k]['bsig']=1.4
    for k in ('shinbaidai01','shinbaidai03'): meta.pop(k,None)
    jp.write_text(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__': main()
