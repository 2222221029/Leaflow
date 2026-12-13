<div align="center">

<br />

<img src="assets/app-icon.png" width="128" height="128" alt="Leaflow App Icon" />

<h1>Leaflow</h1>

<p><strong>專為 iOS &amp; iPadOS 26 打造的原生液態玻璃全能閱讀器</strong></p>

<p>內嵌 OpenJDK Mobile 原生 Legado 引擎 &nbsp;·&nbsp; 區域網路 MCP AI 輔助寫源 &nbsp;·&nbsp; 視覺化主題與排版工坊</p>

<p align="center"><img src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-26%2B-0F766E?style=flat-square&logo=apple&logoColor=white" alt="iOS / iPadOS 26+" />&nbsp;<img src="https://img.shields.io/badge/Swift-6.0-F05138?style=flat-square&logo=swift&logoColor=white" alt="Swift 6.0" />&nbsp;<img src="https://img.shields.io/badge/Engine-OpenJDK%20Mobile-0284C7?style=flat-square&logo=openjdk&logoColor=white" alt="OpenJDK Mobile" />&nbsp;<img src="https://img.shields.io/badge/MCP-Built--in%20Server-6D28D9?style=flat-square" alt="MCP Server" />&nbsp;<a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-D97706?style=flat-square" alt="GPL-3.0" /></a>&nbsp;<a href="https://t.me/+PeskoXCZDwg2ODNh"><img src="https://img.shields.io/badge/Telegram-%E4%BA%A4%E6%B5%81%E7%BE%A4%E7%B5%84-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram" /></a></p>

<p><a href="README.md">English</a> &nbsp;|&nbsp; <a href="README.zh-CN.md">简体中文</a> &nbsp;|&nbsp; <b>繁體中文</b> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a></p>

<p>
  <a href="#核心特色">核心特色</a> &nbsp;·&nbsp;
  <a href="#架構一覽">架構一覽</a> &nbsp;·&nbsp;
  <a href="#支援格式與連結協議">支援格式</a> &nbsp;·&nbsp;
  <a href="#快速開始">快速開始</a> &nbsp;·&nbsp;
  <a href="docs/legado-core-engine-build.md">引擎建置指南</a> &nbsp;·&nbsp;
  <a href="#開源授權">開源授權</a>
</p>

</div>

---

> [!IMPORTANT]
> **免責聲明**：本儲存庫**不包含任何內建書源、擷取內容或版權書籍**。Leaflow 僅作為開源本機閱讀與通用規則解析工具發佈，無廣告、無內購、無第三方追蹤 SDK。請遵守當地法律規範並支持正版內容。

---

## 核心特色

<table>
  <tr>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>處理程序內嵌 OpenJDK Mobile</strong>
      <br /><br />
      於 iOS 應用程式內原生執行上游原版 Legado Kotlin/Java 核心、Rhino 1.8、OkHttp 5、Jsoup、XPath 與 BouncyCastle。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>區域網路 MCP AI 寫源</strong>
      <br /><br />
      透過區域網路讓 Claude、Cursor 或 Codex 直連你的 iPhone/iPad，即時撰寫、實機除錯並驗證書源規則。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>視覺化主題工坊</strong>
      <br /><br />
      自由設計章節標題版面、九宮格背景圖、自訂字體與工具列圖示，並一鍵打包分享 <code>.qitheme</code> 主題包。
      <br /><br />
    </td>
  </tr>
</table>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>原生 Legado JVM 解析引擎</h3>
      <p>不同於脆弱的正則或局部 JS 模擬，Leaflow 直接在處理程序內嵌入 <strong>OpenJDK Mobile (Zero VM)</strong> 與上游原版 <strong>Legado Kotlin/Java 核心</strong>。</p>
      <ul>
        <li>高度相容複雜書源規則、JS 擴充、XPath / CSS / JsonPath 及 SM2/SM3/SM4/AES/RSA 加解密</li>
        <li>完整支援探索分類、跨源搜尋、換源、批次校驗與互動式書源除錯器</li>
        <li>支援 Cookie 與登入狀態保存、背景 WebView 執行與人機驗證互動</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>內建區域網路書源 MCP 服務</h3>
      <p>開啟本機 <strong>HTTP MCP Server</strong>，即可讓區域網路內的桌面 AI 開發助手直接協作實機引擎。</p>
      <ul>
        <li>向相容 MCP 的 AI 用戶端提供書源管理與實機即時除錯工具</li>
        <li>內建完整 Legado 規則 / JS / XPath / 正則參考文件查詢</li>
        <li>純區域網路通訊，書源與登入憑證絕不外傳至第三方雲端</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>全場景沉浸式閱讀</h3>
      <p>針對小說、漫畫與本機文件深度打磨的原生排版與手勢體驗。</p>
      <ul>
        <li><strong>本機書籍</strong>：支援 TXT、EPUB、PDF，透過檔案 App 安全複製匯入</li>
        <li><strong>多元翻頁</strong>：擬真捲頁（Page Curl）、覆蓋/平移、上下捲動與音量鍵翻頁</li>
        <li><strong>進階增強</strong>：段評 SVG 氣泡解析、正文淨化替換規則、自訂語法高亮、書籤與閱讀統計</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>主題與排版視覺工坊</h3>
      <p>從書架卡片到章節標題、從圖示到配色，每個視覺細節都能自由編排與匯出分享。</p>
      <ul>
        <li>內建視覺化 <strong>章節標題設計器</strong> 與 <strong>九宮格背景圖編輯器</strong></li>
        <li>支援自訂字體匯入、卡片/混色背景、預設封面、啟動畫面、分頁與工具列圖示自訂</li>
        <li>一鍵匯出與匯入主題包（<code>.qitheme</code>）及閱讀預設（<code>.qipreset</code>）</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>聽書與自訂 TTS 朗讀</h3>
      <p>支援背景音訊播放與多來源語音合成，適合通勤與護眼聆聽。</p>
      <ul>
        <li>同時支援系統語音朗讀、自訂 <strong>HTTP TTS 引擎</strong> 與有聲書源</li>
        <li>內建 HTTP TTS 編輯除錯器與完整撰寫指南</li>
        <li>支援音訊預載快取與朗讀進度流暢同步</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>本機優先與多端同步</h3>
      <p>資料預設儲存在本機 SQLite 資料庫，無帳號綁定限制，備份管道完全自主。</p>
      <ul>
        <li>支援 <strong>iCloud Drive</strong> 自動同步與 <strong>WebDAV</strong> 備份還原</li>
        <li>可依資料分類精細勾選同步項目與自動備份策略</li>
        <li>匯出完整可攜式備份檔（<code>.qibackup</code>），換機遷移輕鬆無痛</li>
      </ul>
    </td>
  </tr>
</table>

---

## 架構一覽

Leaflow 將蘋果原生介面與上游規則引擎明確分層：**Swift 6** 負責介面、排版、手勢、音訊與本機儲存，**ObjC++ JNI** 直接橋接至內嵌的 `LegadoCoreEngine.xcframework`（執行 **OpenJDK Mobile** 與 **LegadoJvmEngine**）。

<div align="center">
  <img src="assets/architecture.svg" width="100%" alt="Leaflow 系統架構圖" />
</div>

---

## 支援格式與連結協議

| 類別 | 支援項目 | 說明 |
| :--- | :--- | :--- |
| **本機書籍** | `.txt` `.epub` `.pdf` | 支援系統檔案選擇器與分享選單安全複製匯入 |
| **規則與設定** | `.json` `.qitheme` `.qipreset` `.qihighlight` `.styles` | 書源、替換規則、主題包、閱讀預設、高亮規則、章節標題樣式 |
| **資料備份** | `.qibackup` | 本機全量可攜備份，相容 WebDAV 與 iCloud 同步 |
| **URL Scheme** | `leaflow://` `qireader://` `yuedu://` | 支援 `import?src=<encoded_url>` 一鍵匯入書源或設定 |

---

## 快速開始

### 環境需求

- **macOS** + **Xcode 26.5+**
- **目標系統**：iOS / iPadOS 26.0+（支援 Mac Catalyst）
- **JDK 21**（用於編譯 `LegadoJvmEngine`）

### 1. 建置 `LegadoCoreEngine.xcframework`

`Leaflow.xcodeproj` 相依於 `LegadoJvmEngine/dist/LegadoCoreEngine.xcframework`（約 127 MB，未納入 Git）。請參閱 [docs/legado-core-engine-build.md](docs/legado-core-engine-build.md) 準備 JDK 21 並由原始碼建置：

```bash
bash OpenJdkMobile/scripts/setup_toolchain.sh
bash OpenJdkMobile/scripts/build_openjdk_ios.sh all
bash LegadoJvmEngine/scripts/build_xcframework.sh
```

### 2. 使用 Xcode 開啟並執行

1. 開啟 `Leaflow.xcodeproj`，等待 Swift Package Manager 解析 `ZIPFoundation`。
2. 實機執行時請在 **Signing & Capabilities** 選擇你的 Apple Development Team，並按需調整 Bundle ID（預設 `com.leaflow.app`）及 [Leaflow/Leaflow.entitlements](Leaflow/Leaflow.entitlements) / [Info.plist](Info.plist) 中的 iCloud 容器識別碼（預設 `iCloud.com.leaflow.app`）。
3. 選擇 `Leaflow` Scheme 編譯執行；如需建置未簽章 IPA，可執行 `bash Tools/build-ipa.sh`。

---

## 致謝與開源授權

感謝 [gedoor/legado](https://github.com/gedoor/legado)、[openjdk/mobile](https://github.com/openjdk/mobile)、[weichsel/ZIPFoundation](https://github.com/weichsel/ZIPFoundation) 與 [daybrush/moveable](https://github.com/daybrush/moveable) 等優秀開源專案。

本專案依據 **[GNU General Public License v3.0](LICENSE)** 授權條款開源發佈。

<br />

<div align="center">
  <sub>Crafted with Swift 6 &amp; OpenJDK Mobile &nbsp;·&nbsp; <a href="https://t.me/+PeskoXCZDwg2ODNh">加入 Telegram 交流群組</a></sub>
</div>
