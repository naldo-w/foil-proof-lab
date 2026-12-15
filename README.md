# 燙印打樣室 · Foil Proof Lab

**線上使用：https://naldo-w.github.io/foil-proof-lab/**

在瀏覽器裡把設計稿模擬成紙本印刷打樣：燙箔、燙雷射（30 種圖紋）、油墨、網版、孔版、凸版、打凸／打凹、各種 UV 與紙質，再放進 3D 攝影棚擺拍、打光、多機位匯出 PNG。純前端，不需要安裝，檔案只在你的瀏覽器裡處理。要離線使用，下載 [`foil-proof-lab-offline.html`](foil-proof-lab-offline.html)（單一檔案，雙擊即可開啟）。

介面支援 **繁體中文／English／日本語**（⋯ 選單 → 語言）。

## 開始使用

1. 把 **SVG、AI、PDF、PNG／JPG／WebP／TIFF** 拖進畫布，或點「加入檔案」。可以一次選多個；拖放一律「加入」，不會取代現有檔案。
2. 依圖層名稱自動建立效果（例：`燙箔_霧金 MG-04`、`燙雷射_碎鑽+打凸`、`印刷_白墨+亮面UV`、`紙_黑卡 #141414`、`刀模`）；其他圖形依顏色歸類。完整寫法見 ⋯ →「圖層命名規則」。
3. 在「效果」調整每個效果圖層；在「原始圖層」看原稿結構，點右側的效果名稱可改對應的效果圖層。
4. 切到「攝影棚」擺拍與匯出。

### Illustrator 檔（.ai／.pdf）

- 需要「建立 PDF 相容檔案」（Illustrator 預設會勾）；Illustrator 圖層會變成具名群組，名稱照樣能自動對應效果。
- **多個工作區域**：尺寸不同時自動分成多頁（每頁一份檔案）；尺寸全部相同時會詢問「分成 N 頁」或「合併為圖層」——合併時每個工作區域是同一份檔案裡的一個效果圖層，預設只顯示第一個。
- 灰階影像自動轉成亮度遮罩；影像最長邊縮到 2400px 以控制檔案大小。

## 主要功能

- **卡片**：滑鼠帶動傾斜與光源（反光柔和，參考 pokemon-cards-css）；翻面看背面；多份檔案並列比較；正反面綁定（同尺寸）。
- **效果圖層**：工法（燙箔／燙雷射／印刷／網版／孔版／凸版／不上色／不印）＋顏色＋可疊加的加工（打凸、打凹、亮面／霧面／磨砂／立體／亮粉 UV、發泡、植絨）；整列拖曳排序、雙擊改名；分版挖空；邊緣溢出與不規則。
- **燙雷射**：30 種圖紋（彩虹、風車、碎石、圓點、碎玻璃、沙點、圓圈圈、碎鑽、珍珠、橫光柱、拉絲斜光柱、愛心、星形、電音、小玉、閃星、菱形、閃銀、馬賽克、髮絲紋、羽絲紋、火焰紋、浮油、貝殼光澤、手揉圖紋、透明、花火…），GPU 繞射模型；著色器只編入用到的圖紋。⋯ →「雷射校準」可全域微調繞射亮度、色帶密度、薄膜虹彩、彩度、高光條、掠射暗邊、縫隙壓暗（存在這台瀏覽器）。
- **點陣印刷**：柯式 CMYK 網點、網版目數、數位碳粉；孔版疊色與分色工具。
- **紙張**：程序式紙質＋ 17 種實拍紙樣，可上傳自己的紙樣照片；紙厚與透印。
- **3D 攝影棚**（three.js）：棚景、主燈、反光板、環境光，另可新增面光源／聚光燈／點光源／平行光；PCSS 柔和陰影；光暈；每台相機各自的曝光、光圈景深、對焦（點畫面對焦）。
- **擺法**：整齊格狀、錯開、隨機、扇形（起點／終點角度與半徑）、階梯、路徑；每張卡旋轉統一或隨機。
- **多場景、多相機**：每個場景各自保存擺法、燈光、相機；匯出清單可跨場景混選；每台相機各自的檔名與倍率（1–4×），單張或批次（ZIP）匯出。
- **復原／重做**（⌘Z／⇧⌘Z）：包含原稿圖層的移動、刪除、改名，以及跨場景的操作。
- **存檔**：自動存在瀏覽器（IndexedDB，大檔也存得下）；參數 JSON 匯出／匯入；分享網址（小檔）。

## 快捷鍵

長按 ⌘（Windows：Ctrl）顯示完整列表。

| 按鍵 | 動作 |
|---|---|
| M／R | 攝影棚：移動／旋轉 |
| W／S／A／D | 俯視／正視／左視／右視 |
| F | 全部框入 |
| C | 切換編輯視角／鏡頭視角 |
| 雙擊卡片 | 編輯單張 |
| 欄位名稱左右拖曳 | 調整數值（⇧ 十倍、⌥ 十分之一） |
| ⌘Z／⇧⌘Z | 復原／重做 |

攝影棚操作同 Blender：中鍵旋轉、右鍵平移、滾輪縮放。

## 隱私與安全

- 檔案只在本機瀏覽器處理，不會上傳到任何伺服器。
- 匯入的 SVG 會先淨化（移除腳本、事件屬性、`javascript:`、foreignObject 與外部連結）。
- 分享參數若含外部檔案網址，下載前會先詢問，且只接受 https。
- 所有 CDN 程式庫（three.js、PDF.js、JSZip、UTIF）都有 SRI 完整性檢查。

## 開發

- 原始檔是 `foil-proof.template.html`；`python3 tools/build.py` 產出兩個版本：
  - `index.html`：線上版（GitHub Pages），樣本卡 `swatch/swatches.json`、實拍紙紋 `swatch/paper-tex.json`、語言字典 `i18n/i18n.json` 是獨立檔案，開頁只需約 1.2MB，紙紋與字典在背景或需要時才下載。
  - `foil-proof-lab-offline.html`：離線單檔版，全部內嵌（約 2.7MB），不需要伺服器。
- 直接改了離線單檔版時，執行 `python3 tools/untemplate.py` 反推回範本與資料檔（會先驗證重建結果完全一致才寫入），再執行 `python3 tools/build.py`。
- 實拍紙紋：`python3 tools/make_paper_tex.py <紙樣照片資料夾>` → `swatch/paper-tex.json`。
- 效果樣本卡：`python3 tools/make_swatch.py` → `swatch/*.svg` 與 `swatch/swatches.json`。注意：燙雷射樣本卡（`swatch-holo.svg`，30 格）目前是手動維護，重跑產生器前請先備份。
- **冒煙測試**：`cd tests && npm install && npx playwright install chromium && npm test`，16 項（含 SRI 竄改測試）；`node smoke.js ../foil-proof-lab-offline.html` 測離線版；失敗截圖在 `tests/out/`。詳見 `tests/README.md`。
- 程式裡被略過的錯誤會收在 `FP_ERRS`（主控台輸入 `FP_ERRS` 查看），同一種錯誤只提示一次。

## 已知限制

- 文字請先在 Illustrator／Affinity **建立外框**再上傳，否則以系統字型顯示。
- 卡片模式的 PNG 匯出建議用 Chrome／Edge；Safari 對 `foreignObject` + `mask` 支援不完整（攝影棚匯出不受影響）。
- 畫面效果為視覺近似，實際成品以印刷廠打樣為準。

## 版權與授權

- 程式碼 © 2026 n_do（[naldo-w](https://github.com/naldo-w)），以 [MIT License](LICENSE) 釋出。
- 燙箔依箔廠色樣編號：亮金 G-22、青口亮金 G-24、紅口亮金 G-31／G-40、亮紅金 RE-90、亮古銅金 CG-45、玫瑰金 CG-71、亮黑 CK-11、亮銀 S-01；青口霧金 MG-22、霧金 MG-04、霧淺古銅金 MG-25、霧深古銅金 MG-76、霧黑 8800、霧鐵灰 CK-10、霧銀 MS-03／MS-01、霧白 7801（圖層名寫編號即可對到）。
- 效果樣本卡 `swatch/*.svg` 為本工具自製示範圖，同樣以 MIT 授權釋出。
- `logo.svg`（NALDO.DESIGN 標誌）© NALDO.DESIGN 保留所有權利，**不在 MIT 授權範圍內**，僅供本工具顯示使用，未經許可不得使用。
- 卡片傾斜、反光與全息效果的手法參考 [pokemon-cards-css](https://github.com/simeydotme/pokemon-cards-css)（© simeydotme，MIT License）。
- 3D 使用 [three.js](https://threejs.org)（MIT）；PDF／AI 解析使用 [PDF.js](https://mozilla.github.io/pdf.js/)（Apache-2.0）。
- 介面字型 IBM Plex、Noto Sans TC（SIL Open Font License），由 Google Fonts 載入。
- 使用者上傳的檔案只在本機瀏覽器處理；其著作權仍屬原設計者所有。
