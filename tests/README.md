# 冒煙測試

一鍵確認主要功能沒有壞掉：開頁、範例卡、三語切換、SVG 淨化、AI 匯入、多工作區域（分頁／合併）、拖放加入、原始圖層刪除與復原、攝影棚、跨場景復原、匯出 PNG、外部檔案詢問、存檔還原。

## 第一次

```
cd tests
npm install
npx playwright install chromium
```

## 執行

```
npm test                         # 測 ../index.html
node smoke.js ../index.html --headed        # 開視窗看著跑
node smoke.js --only=攝影棚               # 只跑名稱含「攝影棚」的項目
```

每一項會顯示 ✓ 或 ✗；有失敗時，畫面截圖存在 `tests/out/`。全部通過時結束代碼為 0，可放進 CI。

## 測試檔（fixtures/）

| 檔案 | 用途 |
|---|---|
| `test-layers.ai` | 依圖層名稱自動建立效果（紙、燙箔、印刷、燙雷射） |
| `legacy.ai` | 沒有 PDF 相容資料的舊版 .ai，應顯示白話錯誤 |
| `two-artboards.pdf` | 兩個相同尺寸的工作區域，應詢問是否合併 |
| `two-sizes.pdf` | 兩個不同尺寸的頁面 |
| `evil.svg` | 含事件屬性、javascript:、foreignObject、外部連結，應全部被移除 |
