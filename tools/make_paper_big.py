#!/usr/bin/env python3
"""從原圖切「大張」紙紋（不是小磚）：每款紙一個檔 swatch/paper/<key>.webp，並把尺寸／紙色等資料寫進 swatch/paper-tex.json。
3D 攝影棚用小塊混合（tiling and blending）取樣，所以紋理不必很大也不會看出重複；這裡只負責「原圖 → 去光影的高度圖」。
用法：python3 tools/make_paper_big.py --src <原圖資料夾> [--only key1,key2] [--out-size 1024]
MAP：key → (檔名, (x, y) 裁切左上角, 每 mm 幾 px, 規則紋路的週期 (px,py) 或 False)
手機近拍景深很淺，只有一條帶狀區域是清楚的：裁切位置取原圖裡細節最多（最清楚）的 1024 見方（tools 內 sharpest 的算法：1.5px 高通能量最大）。
規則紋路（條紋、格紋）不做小塊混合，只整張位移，線條才不會被打斷；裁切邊長取週期的整數倍，接縫才對得上。
不縮小：保留原圖每 mm 22px 的細節（約 46mm 見方），重複由 3D 的小塊混合處理。"""
import argparse, json, pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter

MAP = {
  # 光速印 美術紙樣：N 的 vivo X200 Ultra 230mm 近拍，1536×2260，底部浮水印（y≥2030 不用）；萊妮紋週期 ≈ 21.8px ≈ 1mm → 22 px/mm
  'gspIvory':   ('gsp_143940_ivory.jpg',   (496,984), 22, False),  # 手感象牙
  # gspSnow 雪銅：原圖過曝只剩 5 階灰，沒有可用紋理 → paper-tex.json 標 flat，不切紋理
  'gspMuguang': ('gsp_144516_muguang.jpg', (0,600), 22, False),  # 沐光紙
  'gspNingxue': ('gsp_144739_ningxue.jpg', (0,312), 22, False),  # 凝雪映畫
  'gspGrid':    ('gsp_144848_grid.jpg',    (56,0), 22, (49.31,79.61)),   # 細格紙：格子週期（自相關量的，px）
  'gspLiqi':    ('gsp_145015_liqi.jpg',    (496,896), 22, False),  # 麗綺紙
  'gspLaid':    ('gsp_145117_laid.jpg',    (496,896), 22, (39.62,21.79)),   # 萊妮紙：橫紋週期 21.79px
  'gspCountry': ('gsp_145211_country.jpg', (416,824), 22, False),  # 鄉村
  'gspCrystal': ('gsp_145352_crystal.jpg', (88,712), 22, False),  # 晶鑽紙（白）
  'gspStar':    ('gsp_145443_star.jpg',    (56,984), 22, False),  # 星幻紙
}

def height_map(g, pxmm):
    """灰階 → 去掉大於約 6mm 的光影（回傳浮點，正規化在裁切後做）"""
    a=np.asarray(g,dtype=np.float32)
    r=max(8,pxmm*4)  # 只去掉大於約 6mm 的光影：紙的雲紋（2–5mm）要留著
    low=np.asarray(g.filter(ImageFilter.GaussianBlur(r)).filter(ImageFilter.GaussianBlur(r)),dtype=np.float32)
    return a-low

def seamless(h, band):
    """四邊接得起來：位移半張讓接縫落在十字中線，中線 ±band 內與原圖交叉淡入（保變異數：淡入帶不會變糊、變淡）"""
    H,W=h.shape; sh=np.roll(np.roll(h,H//2,0),W//2,1).astype(np.float32)-128; o=h.astype(np.float32)-128
    d=np.minimum(np.abs(np.arange(H)-H//2)[:,None]+0*np.arange(W)[None,:], np.abs(np.arange(W)-W//2)[None,:]+0*np.arange(H)[:,None])
    t=np.clip(d/band,0,1); w=1-t*t*(3-2*t)
    return np.clip(128+(o*w+sh*(1-w))/np.sqrt((1-w)**2+w**2),0,255).astype(np.uint8)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--src',required=True); ap.add_argument('--only'); ap.add_argument('--out-size',type=int,default=1024)
    root=pathlib.Path(__file__).resolve().parent.parent; a=ap.parse_args(); src=pathlib.Path(a.src)
    jp=root/'swatch'/'paper-tex.json'; meta=json.loads(jp.read_text()) if jp.exists() else {}
    for key,(fn,(x,y),pxmm,regular) in MAP.items():
        if a.only and key not in a.only.split(','): continue
        f=src/fn
        if not f.exists(): print(key,'缺原圖',f); continue
        n=a.out_size
        if regular: cw,ch=round(round(n/regular[0])*regular[0]),round(round(n/regular[1])*regular[1])
        else: cw=ch=n
        full=ImageOps.exif_transpose(Image.open(f)).convert('RGB').crop((0,0,1536,2024))
        h=height_map(full.convert('L'),pxmm)[y:y+ch,x:x+cw]   # 先在整張上去光影，再裁（邊緣不受模糊影響）
        im=full.crop((x,y,x+cw,y+ch)); sig=float(h.std()) or 1.0
        hm=np.clip(128+(h-h.mean())*(40/sig),0,255).astype(np.uint8)   # 正規化：平均 128、標準差 40
        hm=seamless(hm,max(32,n//16))
        out=Image.fromarray(hm).resize((n,n),Image.LANCZOS) if (cw,ch)!=(n,n) else Image.fromarray(hm)
        p=root/'swatch'/'paper'/f'{key}.webp'; out.convert('RGB').save(p,'WEBP',quality=82,method=6)
        med=np.median(np.asarray(im.resize((64,64),Image.BOX)).reshape(-1,3),axis=0)
        lum=float(np.asarray(im.convert('L'),dtype=np.float32).mean())
        meta[key]={'file':f'swatch/paper/{key}.webp','mm':round((cw+ch)/2/pxmm,2),'color':'#%02x%02x%02x'%tuple(int(v) for v in med),
                   'src':fn,'crop':[x,y,cw,ch],'sigma':round(sig,2),'rel':round(sig/max(lum,1),4),'regular':bool(regular)}
        print(f'{key:12} {(cw+ch)/2/pxmm:5.1f}mm  σ={sig:5.2f}  rel={sig/max(lum,1):.4f}  {p.stat().st_size/1024:6.1f}KB  {"規則" if regular else ""}')
    jp.write_text(json.dumps(meta,ensure_ascii=False))
if __name__=='__main__': main()
