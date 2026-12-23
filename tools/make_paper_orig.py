#!/usr/bin/env python3
"""先前 9 款白紙＋新百代各色：改用 N 補的原圖近拍（samples/missing-originals 分支 sample-upload/missing-originals/）切紙紋。
原圖是整張名片（寬 90mm）→ px/mm＝圖寬÷90（約 42；DSC01425 是縮過的去背景圖，約 33）。
每張挑沒有印刷、燙印、壓凹的區塊（CROP，人工確認過），去掉大於約 6mm 的光影，正規化後做成四邊接得起來的高度圖。
新百代：有近拍的色號各用自己的紋理；沒近拍的色號（15/22/25/28/29/30/41/45/48/52）用明度最接近的色號；紙材本身用 02。
顏色起伏強度（camp）照原圖校準，寫在 tools/paper-camp-orig.json（量測見回報）；在 make_paper_kk.py 之後跑。
紙色不變（紙色規則：只有馬諦斯照原圖原值）。
彩虹色紙 90g（typo90）：N 的手機照片（90g-01 那頁的空白處，約 9 px/mm），只看得到少許纖維點（照片裡 1mm 以上的明暗是燈光與壓縮，去掉）；當紙紋用、強度照片校準。
用法：python3 tools/make_paper_orig.py <missing-originals 資料夾> [彩虹色紙照片 IMG_3273]"""
import sys, json, math, pathlib
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from make_paper_big import height_map, seamless
WHITE={'sakemat':'DSC01423','beercard':'DSC01428','beerUS':'DSC01429','scent':'DSC01436','vanilla':'DSC01437',
       'country':'DSC01438','cotton622':'DSC01440','chipboard':'DSC01441','beercardA':'DSC01442'}
KK={'01':'DSC01431','02':'DSC01425','03':'DSC01427','08':'DSC01498','10':'DSC01499','13':'DSC01500','14':'DSC01460','21':'DSC01501',
    '23':'DSC01502','24':'DSC01503','26':'DSC01505','27':'DSC01506','31':'DSC01507','32':'DSC01509','33':'DSC01511','34':'DSC01508',
    '35':'DSC01512','36':'DSC01513','37':'DSC01514','38':'DSC01515','39':'DSC01516','40':'DSC01517','42':'DSC01518','43':'DSC01519',
    '44':'DSC01461','46':'DSC01463','47':'DSC01459','49':'DSC01455','50':'DSC01456','51':'DSC01458'}
# (x, y, 邊長)：避開印刷與壓凹字的乾淨區（原圖座標）
CROP={'DSC01423':(3200,40,560),'DSC01425':(900,500,1000),'DSC01427':(1700,60,640),'DSC01442':(2400,600,650),'DSC01463':(460,980,1000),
      'DSC01501':(420,1000,1000),'DSC01508':(1500,760,560),'DSC01515':(420,380,780),'DSC01519':(1200,1300,900)}
def crop_of(name,W,H): return CROP.get(name,(int(.30*W),int(.52*H),1000))
def L(h):
    f=lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return max(1e-4,.2126*f(r)+.7152*f(g)+.0722*f(b))
def make(src,key,name,root):
    f=next(src.glob(f'*/{name}.jpg')); im=Image.open(f).convert('RGB'); W,H=im.size; px=W/90; x,y,n=crop_of(name,W,H)
    pad=int(px*8); X0,Y0,X1,Y1=max(0,x-pad),max(0,y-pad),min(W,x+n+pad),min(H,y+n+pad)
    g=im.crop((X0,Y0,X1,Y1)).convert('L').filter(ImageFilter.GaussianBlur(.6))
    hh=height_map(g,px)   # 去掉大於約 6mm 的光影
    h=hh[y-Y0:y-Y0+n,x-X0:x-X0+n]; sig=float(h.std()) or 1.0
    z=(h-h.mean())*(40/sig); z=50*np.tanh(z/50)   # 斜光陰影的深暗尾巴壓柔
    hm=seamless(np.clip(128+z,0,255).astype(np.uint8),max(32,n//6))
    out=Image.fromarray(hm); m=min(n,1024)
    if m!=n: out=out.resize((m,m),Image.LANCZOS)
    p=root/'swatch'/'paper'/(key.replace('@','_')+'.webp'); out.convert('RGB').save(p,'WEBP',quality=82,method=6)
    lum=float(np.asarray(im.crop((x,y,x+n,y+n)).convert('L'),dtype=np.float32).mean())
    return {'file':'swatch/paper/'+p.name,'mm':round(n/px,2),'src':name+'.jpg','crop':[x,y,n,n],'sigma':round(sig,2),'rel':round(sig/max(lum,1),4),'regular':False,'pxmm':round(px,2)}
def main():
    root=pathlib.Path(__file__).resolve().parent.parent; src=pathlib.Path(sys.argv[1]); jp=root/'swatch'/'paper-tex.json'; meta=json.loads(jp.read_text())
    cp=root/'tools'/'paper-camp-orig.json'; camp=json.loads(cp.read_text()) if cp.exists() else {}
    for key,name in WHITE.items():
        m=dict(meta[key]); m.pop('uri',None); m.update(make(src,key,name,root))
        if key in camp: m['camp']=camp[key]
        meta[key]=m; print(f"{key:12} {m['mm']:5.1f}mm σ {m['sigma']:5.2f} camp {m.get('camp')}")
    for code,name in KK.items():
        k='shinbaidai@'+code; m=dict(meta[k]); m.pop('alias',None); m.update(make(src,k,name,root))
        if k in camp: m['camp']=camp[k]
        meta[k]=m; print(f"{k:14} {m['mm']:5.1f}mm σ {m['sigma']:5.2f} camp {m.get('camp')}")
    tpl=(root/'foil-proof.template.html').read_text(); s=tpl[tpl.index('const KEAYKOLOUR='):]; s=s[:s.index('];')]
    import re; col={c:h for c,h in re.findall(r"\['(\d\d)','[^']*','[^']*','(#[0-9a-f]{6})'",s)}
    have=[c for c in KK if c in col]
    for c,h in col.items():
        if c in KK: continue
        nb=min(have,key=lambda d:abs(math.log(L(col[d]))-math.log(L(h))))   # 明度最接近、有近拍的色號
        k='shinbaidai@'+c; m=dict(meta[k]); m.pop('alias',None)
        for f in ('file','mm','src','crop','sigma','rel','pxmm'): m[f]=meta['shinbaidai@'+nb][f]
        m['camp']=camp.get(k,meta['shinbaidai@'+nb].get('camp')); meta[k]=m; print(f'{k:14} 沒近拍 → 用 {nb} 的紋理 camp {m["camp"]}')
    b=meta['shinbaidai@02']; m=dict(meta['shinbaidai'])
    for f in ('mm','src','crop','sigma','rel','pxmm','camp'): m[f]=b[f]
    p=root/'swatch'/'paper'/'shinbaidai.webp'; p.write_bytes((root/b['file']).read_bytes()); m['file']='swatch/paper/shinbaidai.webp'; meta['shinbaidai']=m
    if len(sys.argv)>2:   # 彩虹色紙：90g-01 頁左側空白（避開「衆」字與下方表格）
        TP=9.0; x,y,n=120,400,300; im=Image.open(sys.argv[2]).convert('RGB'); W,H=im.size
        g=im.convert('L').filter(ImageFilter.GaussianBlur(.5)); hh=height_map(g,TP); hh=hh-np.asarray(Image.fromarray(np.clip(hh+128,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(TP*1.2)),dtype=np.float32)+128; hh=hh[y:y+n,x:x+n]; sig=float(hh.std()) or 1.0
        z=(hh-hh.mean())*(40/sig); z=50*np.tanh(z/50); hm=seamless(np.clip(128+z,0,255).astype(np.uint8),n//6)
        out=Image.fromarray(hm).resize((2*n,2*n),Image.LANCZOS); p=root/'swatch'/'paper'/'typo90.webp'; out.convert('RGB').save(p,'WEBP',quality=82,method=6)
        m=dict(meta.get('typo90',{})); [m.pop(f,None) for f in ('flat','note')]
        m.update({'file':'swatch/paper/typo90.webp','mm':round(n/TP,2),'src':'IMG_3273.jpeg','crop':[x,y,n,n],'sigma':round(sig,2),'regular':False,'pxmm':TP,'bsig':0.6,'camp':camp.get('typo90',1.0)})
        meta['typo90']=m; print('typo90',m['mm'],'mm σ',m['sigma'])
    jp.write_text(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__': main()
