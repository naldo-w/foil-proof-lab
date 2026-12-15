#!/usr/bin/env python3
"""把目前的 index.html 反推回 foil-proof.template.html，並把內嵌的樣本卡寫回 swatch/swatches.json。
直接改 index.html 之後執行，讓範本與 build.py 保持同步：python3 tools/untemplate.py
執行後會再用 build.py 的規則重建一次，確認與 index.html 完全一致。"""
import pathlib,re,json,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
CREDIT='效果樣本卡（swatch/*.svg）為本工具自製的示範圖，隨程式碼一併以 MIT 授權釋出。'
LINK='原始碼：<a href="https://github.com/naldo-w/foil-proof-lab" target="_blank" rel="noopener">github.com/naldo-w/foil-proof-lab</a>'
PRE='<!doctype html>\n<html lang="zh-Hant">\n'
h=(ROOT/'index.html').read_text(); assert h.startswith(PRE),'index.html 開頭不符'
t=h[len(PRE):]
def cut(t,i,ph):
    m=re.search(r'(<script type="application/json" id="%s">)(.*?)(</script>)'%i,t,re.S); return t[:m.start(2)]+ph+t[m.end(2):], m.group(2)
t,sw=cut(t,'swatchSvg','__SWATCH_SVG__'); t,pt=cut(t,'paperTex','__PAPER_TEX__')
for a,b in [('<dt>樣本卡</dt><dd>'+CREDIT+'</dd>','<dt>樣本卡</dt><dd>__SAMPLE_CREDIT__</dd>'),('<div class="mb"><span>'+LINK+'</span>','<div class="mb"><span>__SOURCE_LINK__</span>')]:
    assert t.count(a)==1,'找不到：'+a[:20]; t=t.replace(a,b)
s=PRE+t.replace('__PAPER_TEX__',pt).replace('__SWATCH_SVG__',sw).replace('__SAMPLE_CREDIT__',CREDIT).replace('__SOURCE_LINK__',LINK)
if s!=h: sys.exit('重建結果與 index.html 不一致，未寫入')
(ROOT/'foil-proof.template.html').write_text(t); (ROOT/'swatch'/'swatches.json').write_text(sw)
for k,v in json.loads(sw).items(): (ROOT/'swatch'/k).write_text(v)
if (ROOT/'swatch'/'paper-tex.json').read_text()!=pt: (ROOT/'swatch'/'paper-tex.json').write_text(pt); print('paper-tex.json 已更新')
print('✓ 範本與樣本卡已同步')
