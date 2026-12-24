#!/usr/bin/env python3
"""產生效果樣本卡（每一類一張）：swatch/swatch-foil-metal.svg、swatch-foil-pigment.svg、swatch-holo.svg、swatch-ink.svg、swatch-finish.svg 與 swatches.json。
版面（單位 px，1px = 1/96 in）：
  上：左 logo、右 樣本卡標題（16px 粗體一行，齊右，與 logo 同為燙霧銀）
  下：樣本 80×80（形狀取自 swatch/sample-shape.svg），一行 4 個、欄距 16、列距 24，名稱 12px、色號 10px 置中在樣本下方（IBM Plex Sans TC）
  不放副標、英文標題與頁尾字，讓版面自己說明
  上下間距 40；四邊留白 40；圓角 40；卡片依內容決定大小；紙：黑色銅版紙 0.5mm
每格是一個依「工法_色碼+加工」命名的 <g>，載入燙印打樣室會自動建立對應效果。"""
import pathlib, re, json
ROOT=pathlib.Path(__file__).resolve().parent.parent
OUT=ROOT/'swatch'; OUT.mkdir(exist_ok=True)
PAD=40; GAP=40; CELL=80; CGAP=16; RGAP=24; COLS=4; NAME=12; NAME2=10; NAME_GAP=10; TITLE=16; LOGO_H=24; RADIUS=40
FONT="'IBM Plex Sans TC', 'IBM Plex Sans', Helvetica, Arial, sans-serif"
def tw(t,fs): return sum((fs if ord(c)>0x2e7f else fs*0.58) for c in t)  # 估字寬：CJK 1em、拉丁 0.58em
PAPER='#121212'
W=PAD*2+COLS*CELL+(COLS-1)*CGAP   # 448

metals=[('亮金 G-22','#c9a640'),('青口亮金 G-24','#d1c26c'),('紅口亮金 G-31','#c99a34'),('紅口亮金 G-40','#c39b2c'),('亮紅金 RE-90','#c31420'),('亮古銅金 CG-45','#c67c3c'),('玫瑰金 CG-71','#cf9d8a'),('亮黑 CK-11','#2b2b31'),('亮銀 S-01','#c9cbcd'),
        ('青口霧金 MG-22','#e3c463'),('霧金 MG-04','#e2a94a'),('霧淺古銅金 MG-25','#d8a17c'),('霧深古銅金 MG-76','#e28a5f'),('霧黑 8800','#141416'),('霧鐵灰 CK-10','#7b7672'),('霧銀 MS-03','#c7cbcb'),('霧銀 MS-01','#d3d7d8'),('霧白 7801','#f4f4f2')]
pigments=[('亮紅','#d1202c'),('亮橘','#e0581c'),('亮粉','#e56a9a'),('亮紫','#5b2d8e'),('亮藍','#2f56b5'),('亮湖水綠','#1f8f8a'),('亮綠','#1f7a4d'),
          ('霧紅','#c8303a'),('霧橘','#d9602a'),('霧粉','#e07aa3'),('霧紫','#63397f'),('霧藍','#3b5ea8'),('霧湖水綠','#2d8c88'),('霧綠','#2d7a53')]
holos=[('線條','#888888'),('直條反轉','#888888'),('放射交叉','#888888'),('彩虹','#888888'),('幻彩流動','#888888'),('碎片亮粉','#888888'),('金蔥亮粉','#b8924a'),
       ('星空宇宙','#888888'),('星塵線條','#888888'),('閃鑽 V','#888888'),('碎冰','#888888'),('碎鑽','#888888'),('砂點','#888888'),('皺紋','#888888'),('星芒','#888888'),('珍珠箔','#f1eff0'),('透明','#ffffff')]
inks=[('白墨','#f3f1ec'),('黑墨','#161616'),('銀墨','#a9abae'),('金墨','#b8975a'),('古銅墨','#8f6b4d'),('玫瑰金墨','#b48a7f'),('香檳金墨','#c8b48e'),
      ('185C','#e4002b'),('專色黃','#fedd00'),('877C','#9a9c9e'),('871C','#9b8557'),('806C','#ff3eb5'),('811C','#ff6a39'),('803C','#ffe900')]
fins=[('亮面UV','亮面 UV'),('霧面UV','霧面 UV'),('磨砂UV','磨砂 UV'),('立體UV','立體 UV'),('亮粉UV','亮粉 UV'),('打凸','打凸'),('打凹','打凹')]

CARDS=[ # (檔名, 標題, 項目, 類型)
  ('swatch-foil-metal.svg',   '燙箔金屬色',  metals,   'foil'),
  ('swatch-foil-pigment.svg', '燙箔純色',     pigments, 'foil'),
  ('swatch-holo.svg',         '燙雷射',      holos,    'holo'),
  ('swatch-ink.svg',          '油墨', inks, 'ink'),
  ('swatch-finish.svg',       '表面處理',            fins,     'fin'),
]

def esc(s): return s.replace('&','&amp;').replace('<','&lt;')

# 樣本形狀：取 sample-shape.svg 裡的 path
shape_src=(OUT/'sample-shape.svg').read_text()
SHAPE_D=re.search(r'<path d="([^"]+)"', shape_src).group(1)
SHAPE_VB=re.search(r'viewBox="([^"]+)"', shape_src).group(1).split(); SHAPE_S=float(SHAPE_VB[2])

logo_inner=None
lp=ROOT/'logo.svg'
if lp.exists():
    src=lp.read_text(); vb=re.search(r'viewBox="([^"]+)"',src).group(1).split(); vx,vy,vw,vh=map(float,vb)
    logo_inner=(re.sub(r'^.*?<svg[^>]*>','',src,flags=re.S).replace('</svg>','').strip(), vx,vy,vw,vh)

def cell(gid, fill, x, y):
    k=CELL/SHAPE_S
    return f'  <g id="{esc(gid)}"><path transform="translate({x} {y}) scale({k:.5f})" d="{SHAPE_D}" fill="{fill}"/></g>'

def make(fname, title, items, kind):
    rows=(len(items)+COLS-1)//COLS
    row_h=CELL+NAME_GAP+NAME+NAME2+2
    grid_h=rows*row_h+(rows-1)*RGAP
    H=PAD+LOGO_H+GAP+grid_h+PAD
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'  <g id="刀模"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="none" stroke="#ff5511" stroke-width="1"/></g>',
         f'  <g id="紙_銅版紙 {PAPER} 0.5mm"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="{PAPER}"/></g>']
    labels=[]
    y0=PAD+LOGO_H+GAP
    for i,(name,val) in enumerate(items):
        col=i%COLS; row=i//COLS; x=PAD+col*(CELL+CGAP); yy=y0+row*(row_h+RGAP)
        if kind=='foil': gid=f'燙箔_{name}'; fill=val; lab=name
        elif kind=='holo': gid=f'燙雷射_{name}'; fill=val; lab=name
        elif kind=='ink': gid=f'印刷_{name}'; fill=val; lab=name
        else: gid=f'加工_{name}'; fill=PAPER; lab=val
        out.append(cell(gid,fill,x,yy))
        # 名稱：有編號就拆兩行（名稱 12px、編號 9px），超寬的名稱自動縮字
        m=re.match(r'^(.*?)\s+([A-Z]{1,3}-?\d+|\d{4})$', lab)
        name, code = (m.group(1), m.group(2)) if m else (lab, '')
        fs=NAME; maxw=CELL+CGAP-4
        while tw(name,fs)>maxw and fs>9: fs-=1
        ty=yy+CELL+NAME_GAP+fs*0.85
        labels.append(f'    <text x="{x+CELL/2}" y="{ty:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{fs}" fill="#f3f1ec">{esc(name)}</text>')
        if code: labels.append(f'    <text x="{x+CELL/2}" y="{ty+NAME2+2:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{NAME2}" fill="#a7a5a0">{esc(code)}</text>')
    logo=''
    if logo_inner:
        inner,vx,vy,vw,vh=logo_inner; k=LOGO_H/vh
        logo=f'    <g id="logo" transform="translate({PAD} {PAD}) scale({k:.5f}) translate({-vx} {-vy})" fill="#b9bbc2">{inner}</g>'
    # 標題：一行，齊右，基線對齊 logo 的垂直中心
    tt=[f'    <text x="{W-PAD}" y="{PAD+LOGO_H/2+TITLE*0.36:.1f}" text-anchor="end" font-family="{FONT}" font-size="{TITLE}" font-weight="600" fill="#b9bbc2">{esc(title)}</text>']
    out.append('  <g id="燙箔_霧銀 MS-03">'); out.append(logo); out+=tt
    out.append('  </g>')
    out.append('  <g id="印刷_白墨 標籤">'); out+=labels
    out.append('  </g>'); out.append('</svg>')
    s='\n'.join(out)+'\n'; (OUT/fname).write_text(s); print('→',OUT/fname, f'{W}×{H}px', len(items),'cells'); return s

bundle={fname: make(fname,title,items,kind) for fname,title,items,kind in CARDS}
(OUT/'swatches.json').write_text(json.dumps(bundle, ensure_ascii=False))
print('→',OUT/'swatches.json')

# 孔版（Riso）疊色示範：上＝三色透明疊印圓；中＝網點／顆粒／平滑三種模式（每種一條漸層圖片墨層）；下＝不同粗細線條與不同字級，看擴散與套印
def grad_png(w=280, h=64):
    import zlib, struct, base64
    rows=b''.join(b'\x00'+bytes(int(255-235*x/(w-1)) for x in range(w)) for _ in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b'')
    return 'data:image/png;base64,'+base64.b64encode(png).decode()
def make_riso(fname='swatch-riso.svg'):
    R=96; cx=W/2; top=PAD+LOGO_H+GAP; cy0=top+R
    pts=[(cx-R*0.62, cy0), (cx+R*0.62, cy0), (cx, cy0+R*1.07)]
    SQH=40; LW=72; GW=W-PAD*2-LW; rows_y0=int(top+R*1.07+R*2+GAP)
    lines_y0=rows_y0+3*SQH+2*12+GAP
    widths=[0.25,0.5,1,2,4,8]; text_sizes=[6,8,10,14,20,28]
    text_y0=lines_y0+len(widths)*14+GAP*0.6
    ty=text_y0; tys=[]
    for fs in text_sizes: ty+=fs*1.25; tys.append(ty)
    H=int(ty+PAD)
    paper='#fffdf5'
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'  <g id="刀模"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="none" stroke="#ff5511" stroke-width="1"/></g>',
         f'  <g id="紙_道林 {paper} 0.3mm"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="{paper}"/></g>']
    for (x,y),(name,hexv) in zip(pts,[('藍','#0078BF'),('螢光粉','#FF48B0'),('黃','#FFE800')]):
        out.append(f'  <g id="孔版_{name} {hexv}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="{hexv}"/></g>')
    g=grad_png(); labels=[]
    for ri,word in enumerate(['網點','顆粒','平滑']):
        y=rows_y0+ri*(SQH+12)
        labels.append(f'    <text x="{PAD}" y="{y+SQH/2+5:.1f}" font-family="{FONT}" font-size="13" font-weight="600" fill="#000">{word}</text>')
        out.append(f'  <g id="孔版_藍 #0078BF {word} 45°"><image href="{g}" x="{PAD+LW}" y="{y}" width="{GW}" height="{SQH}" preserveAspectRatio="none"/></g>')
    blk=[]
    for i,sw in enumerate(widths):
        y=lines_y0+i*14
        blk.append(f'    <line x1="{PAD+LW}" y1="{y}" x2="{W-PAD}" y2="{y}" stroke="#000" stroke-width="{sw}"/>')
        blk.append(f'    <text x="{PAD}" y="{y+4}" font-family="{FONT}" font-size="10" fill="#000">{sw}px</text>')
    for fs,y in zip(text_sizes,tys):
        blk.append(f'    <text x="{PAD}" y="{y:.1f}" font-family="{FONT}" font-size="{fs}" fill="#000">{fs}px 孔版 Riso 永</text>')
    logo=''
    if logo_inner:
        inner,vx,vy,vw,vh=logo_inner; k=LOGO_H/vh
        logo=f'    <g id="logo" transform="translate({PAD} {PAD}) scale({k:.5f}) translate({-vx} {-vy})">{inner}</g>'
    out.append('  <g id="孔版_黑 #000000">'); out.append(logo); out+=labels; out+=blk
    out.append(f'    <text x="{W-PAD}" y="{PAD+LOGO_H/2+TITLE*0.36:.1f}" text-anchor="end" font-family="{FONT}" font-size="{TITLE}" font-weight="600" fill="#000">孔版疊色</text>')
    out.append('  </g>'); out.append('</svg>')
    s='\n'.join(out)+'\n'; (OUT/fname).write_text(s); print('→',OUT/fname,f'{W}×{H}px'); return s

bundle['swatch-riso.svg']=make_riso()
(OUT/'swatches.json').write_text(json.dumps(bundle, ensure_ascii=False))
print('→',OUT/'swatches.json (+riso)')

# 刮刮膜與加工：上＝三種顏色的刮刮膜（膜下印著獎項字，攝影棚試刮看得到）；中＝軋形（1pt 封閉路徑挖孔）；下＝騎縫線（1pt 線條，切 3 留 1）與存根
def make_process(fname='swatch-process.svg'):
    paper='#f4f2ec'; ink='#1c1c1c'; mute='#6d6a64'; knife='#ff5511'; PT=1.333  # 1pt = 1.333px
    top=PAD+LOGO_H+GAP; IW=W-PAD*2
    fw=(IW-2*CGAP)/3; fh=64; fy=top+22
    hy=fy+fh+24+16+36+GAP          # 軋形段落起點
    sy=hy+22                        # 軋形圖形
    py=sy+64+24+16+36+GAP           # 騎縫線 y
    H=int(py+20+16+48+PAD)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'  <g id="刀模"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="none" stroke="{knife}" stroke-width="1"/></g>',
         f'  <g id="紙_銅版紙 {paper} 0.35mm"><rect x="0" y="0" width="{W}" height="{H}" rx="{RADIUS}" fill="{paper}"/></g>']
    hidden=[]; films=[]; txt=[]
    def T(x,y,s,fs=12,fill=ink,anchor='start',w=400):
        txt.append(f'    <text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{FONT}" font-size="{fs}" font-weight="{w}" fill="{fill}">{esc(s)}</text>')
    # 1 刮刮膜
    T(PAD,fy-10,'刮刮膜',12,ink,w=600)
    for i,(nm,prize) in enumerate([('銀','頭獎'),('金','NT$100'),('黑','再來一張')]):
        x=PAD+i*(fw+CGAP)
        hidden.append(f'    <text x="{x+fw/2:.1f}" y="{fy+fh/2+7:.1f}" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="700" fill="{ink}">{esc(prize)}</text>')
        films.append(f'  <g id="刮刮膜_{nm}"><rect x="{x:.1f}" y="{fy}" width="{fw:.1f}" height="{fh}" rx="10" fill="#9a9a9a"/></g>')
        T(x+fw/2,fy+fh+18,f'刮刮膜_{nm}',11,mute,'middle')
    T(PAD,fy+fh+48,'圖層命名「刮刮膜_顏色」：銀／金／黑或 #色碼；色塊＝刮開範圍。',10,mute)
    T(PAD,fy+fh+64,'攝影棚雙擊卡片 → 試刮；每張卡的刮痕分開記錄。',10,mute)
    # 2 軋形
    T(PAD,hy,'軋形',12,ink,w=600)
    cut=[f'    <circle cx="{PAD+32}" cy="{sy+32}" r="28"/>',
         f'    <rect x="{PAD+92}" y="{sy+8}" width="120" height="48" rx="24"/>',
         f'    <path d="M{PAD+268} {sy+4} L{PAD+296} {sy+60} L{PAD+240} {sy+60} Z"/>',
         f'    <rect x="{PAD+320}" y="{sy+8}" width="48" height="48" rx="4"/>']
    out.append(f'  <g id="軋形" fill="none" stroke="{knife}" stroke-width="{PT}">'); out+=cut; out.append('  </g>')
    T(PAD,sy+64+24,'1pt 封閉路徑，圖層命名「軋形」＝挖空成孔。',10,mute)
    T(PAD,sy+64+40,'線條本身不印，打樣和 3D 卡片都會切開。',10,mute)
    # 3 騎縫線
    T(PAD,py-14,'騎縫線',12,ink,w=600)
    out.append(f'  <g id="騎縫線_3-1"><line x1="0" y1="{py}" x2="{W}" y2="{py}" stroke="{knife}" stroke-width="{PT}"/></g>')
    T(PAD,py+22,'1pt 線條，命名「騎縫線_切-留」（mm）：3-1＝切 3 留 1。',10,mute)
    T(PAD,py+22+28,'存根 No.0001',12,ink)
    T(W-PAD,py+22+28,'沿線撕下',10,mute,'end')
    logo=''
    if logo_inner:
        inner,vx,vy,vw,vh=logo_inner; k=LOGO_H/vh
        logo=f'    <g id="logo" transform="translate({PAD} {PAD}) scale({k:.5f}) translate({-vx} {-vy})">{inner}</g>'
    out.insert(3,'  <g id="印刷_黑墨 獎項">'); out.insert(4,'\n'.join(hidden)); out.insert(5,'  </g>')
    out+=films
    out.append('  <g id="印刷_黑墨 說明">'); out.append(logo); out+=txt
    out.append(f'    <text x="{W-PAD}" y="{PAD+LOGO_H/2+TITLE*0.36:.1f}" text-anchor="end" font-family="{FONT}" font-size="{TITLE}" font-weight="600" fill="{ink}">刮刮膜與加工</text>')
    out.append('  </g>'); out.append('</svg>')
    s='\n'.join(out)+'\n'; (OUT/fname).write_text(s); print('→',OUT/fname,f'{W}×{H}px'); return s

bundle['swatch-process.svg']=make_process()
(OUT/'swatches.json').write_text(json.dumps(bundle, ensure_ascii=False))
print('→',OUT/'swatches.json (+process)')
