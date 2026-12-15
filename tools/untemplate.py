#!/usr/bin/env python3
"""直接改了離線單檔版之後，反推回範本與資料檔：
  foil-proof-lab-offline.html → foil-proof.template.html、swatch/swatches.json（＋各張 swatch/*.svg）、swatch/paper-tex.json、i18n/i18n.json
會先依 build.py 的規則重建一次，確認與原檔完全一致才寫入。用法：python3 tools/untemplate.py [離線版.html]"""
import pathlib,re,json,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
SRC=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'foil-proof-lab-offline.html'
CREDIT='效果樣本卡（swatch/*.svg）為本工具自製的示範圖，隨程式碼一併以 MIT 授權釋出。'
LINK='原始碼：<a href="https://github.com/naldo-w/foil-proof-lab" target="_blank" rel="noopener">github.com/naldo-w/foil-proof-lab</a>'
PRE='<!doctype html>\n<html lang="zh-Hant">\n'
h=SRC.read_text(); assert h.startswith(PRE),'開頭不符'
t=h[len(PRE):]
def cut(t,pat,ph):
    m=re.search(pat,t,re.S); assert m,'找不到 '+ph; return t[:m.start(1)]+ph+t[m.end(1):], m.group(1)
t,sw=cut(t,r'<script type="application/json" id="swatchSvg">(.*?)</script>','__SWATCH_SVG__')
t,pt=cut(t,r'<script type="application/json" id="paperTex">(.*?)</script>','__PAPER_TEX__')
t,di=cut(t,r'<script id="fpI18nDict">window\.FP_I18N=(.*?);</script>','__I18N__')
for a,b in [('<dt>樣本卡</dt><dd>'+CREDIT+'</dd>','<dt>樣本卡</dt><dd>__SAMPLE_CREDIT__</dd>'),('<div class="mb"><span>'+LINK+'</span>','<div class="mb"><span>__SOURCE_LINK__</span>')]:
    assert t.count(a)==1,'找不到：'+a[:20]; t=t.replace(a,b)
i18n=di.replace('<\\/','</')
s=PRE+t.replace('__SAMPLE_CREDIT__',CREDIT).replace('__SOURCE_LINK__',LINK).replace('__PAPER_TEX__',pt).replace('__SWATCH_SVG__',sw).replace('__I18N__',i18n.replace('</','<\\/'))
if s!=h: sys.exit('重建結果與原檔不一致，未寫入')
(ROOT/'foil-proof.template.html').write_text(t); (ROOT/'swatch'/'swatches.json').write_text(sw); (ROOT/'swatch'/'paper-tex.json').write_text(pt)
(ROOT/'i18n').mkdir(exist_ok=True); (ROOT/'i18n'/'i18n.json').write_text(i18n)
for k,v in json.loads(sw).items(): (ROOT/'swatch'/k).write_text(v)
print('✓ 範本、樣本卡、紙紋、語言字典已同步；接著執行 python3 tools/build.py')
