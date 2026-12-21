#!/usr/bin/env python3
"""先前 12 款紙樣（DSC014xx 近拍，原圖不在 repo）＋新百代 40 色：改用 3D 新紙紋引擎（大張、每卡錯開、小塊混合）。
原圖不在手邊，所以用 swatch/paper-tex.json 裡已經從原圖切好的 512px 高度圖（約 23mm，22 px/mm）當紋理，
顏色起伏強度 camp 用馬諦斯 47 色校準結果推：同一批 DSC014xx 拍攝裡馬諦斯（DSC01432）σ=5.3 ↔ 校準後 camp；
每款紙 camp ≈ 依紙色明度的馬諦斯曲線 × (這款紙 σ / 5.3)。
新百代：01、03 有自己的近拍（舊的 新百代 01／03 紙材），其他 38 色用 02 的近拍；每色 camp 依紙色明度。
（12-21 起新百代改由 tools/make_paper_kk.py 用 N 的實拍重做，要在這支之後跑。）
用法：python3 tools/make_paper_old.py"""
import json, re, base64, io, pathlib, math
import numpy as np
from PIL import Image
root=pathlib.Path(__file__).resolve().parent.parent
jp=root/'swatch'/'paper-tex.json'; meta=json.loads(jp.read_text()); tpl=(root/'foil-proof.template.html').read_text()
camp=json.loads((root/'tools'/'paper-camp.json').read_text())
GM=dict(re.findall(r"\['(F6\d+)','(#[0-9a-f]{6})'\]",tpl[tpl.index('const GMUND='):tpl.index('const GMUND=')+4000]))
KK=re.findall(r"\['(\d\d)','[^']*','[^']*','(#[0-9a-f]{6})'",tpl[tpl.index('const KEAYKOLOUR='):tpl.index('const KEAYKOLOUR=')+5000])
def L(h):
    f=lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return max(1e-4,.2126*f(r)+.7152*f(g)+.0722*f(b))
# 馬諦斯：紙色明度 → 校準後 camp（對 log 明度分 6 段取中位數，線性內插）
pts=sorted((math.log(L(GM[k.split('@')[1]])),v) for k,v in camp.items() if k.startswith('matisse@') and k.split('@')[1] not in ('F6107','F6116','F6121'))
xs=np.array([p[0] for p in pts]); ys=np.array([p[1] for p in pts]); edges=np.linspace(xs.min(),xs.max(),7)
bx=[];by=[]
for a,b in zip(edges[:-1],edges[1:]):
    m=(xs>=a)&(xs<=b)
    if m.any(): bx.append(float(np.median(xs[m]))); by.append(float(np.median(ys[m])))
def curve(hexc): return float(np.interp(math.log(L(hexc)),bx,by))
S0=5.3   # 同批拍攝的馬諦斯 F6150（DSC01432）σ
OLD={'sakemat':'酒墊紙','beercard':'啤酒卡','beercardA':'特A啤酒卡','beerUS':'美國啤酒紙','scent':'香氛紙','vanilla':'香草紙','country':'鄉村紙','cotton622':'查冠純棉紙 622','chipboard':'黃心模型紙板','shinbaidai':'新百代 02','shinbaidai01':'新百代 01','shinbaidai03':'新百代 03'}
REL={k:float(r) for k,r in re.findall(r"\n  (\w+) *:\s*\{label:'[^']*',\s*group:'[^']*',[^}]*?relief:([\d.]+)",tpl)}
COL={k:c for k,c in re.findall(r"\n  (\w+) *:\s*\{label:'[^']*',\s*group:'紙樣'[^}]*?color:'(#[0-9a-f]{6})'",tpl)}
def save(key):
    v=meta[key]
    if v.get('file'): return v
    im=Image.open(io.BytesIO(base64.b64decode(v['uri'].split(',')[1]))).convert('L')
    z=np.asarray(im,dtype=np.float32)-128; z=(z-z.mean())*(40/max(z.std(),1)); im=Image.fromarray(np.clip(128+60*np.tanh(z/60),0,255).astype(np.uint8))   # 斜光陰影的深暗尾巴壓柔（白紙上才不會變成黑點）
    p=root/'swatch'/'paper'/(key+'.webp'); im.convert('RGB').save(p,'WEBP',quality=82,method=6)
    v=dict(v); v.pop('uri',None); v.update(file='swatch/paper/'+p.name,regular=False,bsig=v.get('sigma',5),src=v.get('src')); meta[key]=v; return v
for key in OLD:
    if key not in meta: continue
    v=save(key); c=COL.get(key) or v.get('color','#e8e4dc')
    v['camp']=round(min(2.0,curve(c)*v['sigma']/S0),3); v['rel']=round(v['sigma']/200,4)
    # 凹凸：和馬諦斯（凹凸係數 1.1×(4.45/3)×紙材 relief .7 ≈ 1.14）同一把尺，依 σ 比例；抵掉這款紙材的 relief 參數（那是舊引擎用的）
    v['bsig']=round(3*(1.14*v['sigma']/S0)/(1.1*REL.get(key,1.0)),2)
    print(f"{key:13} σ={v['sigma']:5.1f} 紙色 {c} camp {v['camp']}")
# 新百代 40 色：key shinbaidai@01…；01／03 用自己的近拍，其他用 02
for code,c in KK:
    base='shinbaidai01' if code=='01' else 'shinbaidai03' if code=='03' else 'shinbaidai'
    # 新百代：色卡上的色片看起來是細緻的毛氈面，比照 σ 推的強度柔；凹凸與顏色起伏都 ×0.6（沒有原圖可校準，先目視）
    b=meta[base]; b['bsig']=round(0.6*3*(1.14*b['sigma']/S0)/(1.1*REL.get('shinbaidai',1.0)),2); meta['shinbaidai@'+code]=dict(b,alias=1,camp=round(0.6*min(2.0,curve(c)*b['sigma']/S0),3))
jp.write_text(json.dumps(meta,ensure_ascii=False)); print('新百代',len(KK),'色')
