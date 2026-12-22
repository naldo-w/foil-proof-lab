#!/usr/bin/env python3
"""從 foil-proof.template.html 產出兩個版本：
  index.html                     線上版（GitHub Pages）：樣本卡、實拍紙紋、語言字典放在獨立檔案，開頁更快
  foil-proof-lab-offline.html    離線單檔版：全部內嵌，直接雙擊開啟就能用（不需要伺服器）
資料來源：swatch/swatches.json、swatch/paper-tex.json、i18n/i18n.json
用法：python3 tools/build.py"""
import pathlib,json,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
T=(ROOT/'foil-proof.template.html').read_text()
CREDIT='效果樣本卡（swatch/*.svg）為本工具自製的示範圖，隨程式碼一併以 MIT 授權釋出。'
LINK='原始碼：<a href="https://github.com/naldo-w/foil-proof-lab" target="_blank" rel="noopener">github.com/naldo-w/foil-proof-lab</a>'
PRE='<!doctype html>\n<html lang="zh-Hant">\n'
rd=lambda p,d: (ROOT/p).read_text() if (ROOT/p).exists() else d
swatch,papertex,i18n=rd('swatch/swatches.json','{}'),rd('swatch/paper-tex.json','{}'),rd('i18n/i18n.json','{"en":{},"ja":{}}')
import base64
_pt=json.loads(papertex)
# 離線版：原圖大張紋理（swatch/paper/*.webp）內嵌成 data URI；線上版保留路徑，選到那款紙才下載
# 逐色紙紋（key 有 @，例 matisse@F6137）只放線上版；離線版用紙材的底紋，檔案才不會大到 20MB 以上
_off={k:(dict(v,uri='data:image/webp;base64,'+base64.b64encode((ROOT/v['file']).read_bytes()).decode()) if v.get('file') and (ROOT/v['file']).exists() else v) for k,v in _pt.items() if '@' not in k}
papertex_off=json.dumps(_off,ensure_ascii=False,separators=(',',':'))
import subprocess,datetime
def _git(*a):
  try: return subprocess.check_output(['git',*a],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
  except Exception: return ''
# 版本：r＋這次提交後的提交數、建置時間（+08:00）、建置時所在的 commit（提交後在「關於」裡由 GitHub 換成這次提交的 commit）
_n=int(_git('rev-list','--count','HEAD') or 0)+1
BUILD={'ver':f'r{_n}','time':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%dT%H:%M:%S+08:00'),'base':_git('rev-parse','--short','HEAD')}
(ROOT/'version.json').write_text(json.dumps(BUILD,ensure_ascii=False)+'\n')
base=T.replace('__SAMPLE_CREDIT__',CREDIT).replace('__SOURCE_LINK__',LINK).replace('__BUILD_JSON__',json.dumps(BUILD,ensure_ascii=False))
off=PRE+base.replace('__PAPER_TEX__',papertex_off).replace('__SWATCH_SVG__',swatch).replace('__I18N__',i18n.replace('</','<\\/'))
(ROOT/'foil-proof-lab-offline.html').write_text(off)
meta={k:{x:v[x] for x in ('mm','color','file','flat','regular','rel','sigma','bsig','camp') if x in v} for k,v in _pt.items()}
on=base.replace('<script type="application/json" id="swatchSvg">__SWATCH_SVG__</script>','')
on=on.replace('<script type="application/json" id="paperTex">__PAPER_TEX__</script>','<script type="application/json" id="paperTexMeta">'+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+'</script>')
on=on.replace('window.FP_I18N=__I18N__;',"window.FP_I18N=null; window.FP_I18N_URL='i18n/i18n.json';")
for ph in ('__SWATCH_SVG__','__PAPER_TEX__','__I18N__'): assert ph not in on, ph+' 沒有被替換'
(ROOT/'index.html').write_text(PRE+on)
print('→ index.html',len((ROOT/'index.html').read_bytes())//1024,'KB；foil-proof-lab-offline.html',len(off.encode())//1024,'KB')
