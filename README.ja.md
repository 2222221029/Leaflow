<div align="center">

<br />

<img src="assets/app-icon.png" width="128" height="128" alt="Leaflow App Icon" />

<h1>Leaflow</h1>

<p><strong>iOS &amp; iPadOS 26 向けネイティブ Liquid Glass リーダー</strong></p>

<p>OpenJDK Mobile 内蔵 Legado エンジン &nbsp;·&nbsp; LAN 内 MCP サーバーによる AI ソース作成 &nbsp;·&nbsp; ビジュアルテーマ工房</p>

<p align="center"><img src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-26%2B-0F766E?style=flat-square&logo=apple&logoColor=white" alt="iOS / iPadOS 26+" />&nbsp;<img src="https://img.shields.io/badge/Swift-6.0-F05138?style=flat-square&logo=swift&logoColor=white" alt="Swift 6.0" />&nbsp;<img src="https://img.shields.io/badge/Engine-OpenJDK%20Mobile-0284C7?style=flat-square&logo=openjdk&logoColor=white" alt="OpenJDK Mobile" />&nbsp;<img src="https://img.shields.io/badge/MCP-Built--in%20Server-6D28D9?style=flat-square" alt="MCP Server" />&nbsp;<a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-D97706?style=flat-square" alt="GPL-3.0" /></a>&nbsp;<a href="https://t.me/+PeskoXCZDwg2ODNh"><img src="https://img.shields.io/badge/Telegram-%E3%82%B3%E3%83%9F%E3%83%A5%E3%83%8B%E3%83%86%E3%82%A3-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram" /></a></p>

<p><a href="README.md">English</a> &nbsp;|&nbsp; <a href="README.zh-CN.md">简体中文</a> &nbsp;|&nbsp; <a href="README.zh-TW.md">繁體中文</a> &nbsp;|&nbsp; <b>日本語</b></p>

<p>
  <a href="#主な特徴">主な特徴</a> &nbsp;·&nbsp;
  <a href="#アーキテクチャ">アーキテクチャ</a> &nbsp;·&nbsp;
  <a href="#対応フォーマットと-url-スキーム">対応フォーマット</a> &nbsp;·&nbsp;
  <a href="#クイックスタート">クイックスタート</a> &nbsp;·&nbsp;
  <a href="docs/legado-core-engine-build.md">エンジンビルド手順</a> &nbsp;·&nbsp;
  <a href="#ライセンス">ライセンス</a>
</p>

</div>

---

> [!IMPORTANT]
> **免責事項**：本リポジトリには**内蔵ブックソース、スクレイピング済みコンテンツ、著作権のある書籍は一切含まれていません**。広告・アプリ内課金・サードパーティ製トラッキング SDK も一切ありません。地域の法令を遵守し、正規コンテンツをご支援ください。

---

## 主な特徴

<table>
  <tr>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>プロセス内蔵 OpenJDK Mobile</strong>
      <br /><br />
      iOS アプリ内で本家 Legado Kotlin/Java コア、Rhino 1.8、OkHttp 5、Jsoup、XPath、BouncyCastle をネイティブ実行。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>LAN 内 MCP サーバー</strong>
      <br /><br />
      同一 Wi-Fi 上の Claude / Cursor / Codex から実機の Leaflow に直接接続し、ソース作成と実機デバッグを自動化。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>ビジュアルテーマ工房</strong>
      <br /><br />
      章タイトルデザイン、9-Slice 背景、カスタムフォント、ツールバーアイコンまで自在に編集し <code>.qitheme</code> で共有。
      <br /><br />
    </td>
  </tr>
</table>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>ネイティブ Legado JVM 解析エンジン</h3>
      <p>簡易的な正規表現や部分的な JS 模倣ではなく、<strong>OpenJDK Mobile (Zero VM)</strong> と本家 <strong>Legado Kotlin/Java コア</strong>をプロセス内に直接組み込んでいます。</p>
      <ul>
        <li>複雑な JS 拡張、XPath / CSS / JsonPath、SM2/SM3/SM4/AES/RSA 暗号化まで高い互換性を実現</li>
        <li>ディスカバリー、横断検索、ソース切替、一括チェック、対話型デバッガーを標準搭載</li>
        <li>Cookie・ログイン状態の永続化、バックグラウンド WebView、対話型認証に対応</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>内蔵 HTTP MCP サーバー</h3>
      <p>ローカル <strong>HTTP MCP Server</strong> を有効にすることで、LAN 内のデスクトップ AI クライアントと実機エンジンを直接連携できます。</p>
      <ul>
        <li>MCP 対応 AI クライアントにブックソース管理・実機デバッグツールを公開</li>
        <li>Legado 公式ルール / JS / XPath / 正規表現リファレンスを内蔵検索</li>
        <li>完全ローカル通信のため、ソースや認証情報が外部クラウドへ送信されることはありません</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>没入感のあるマルチフォーマット読書</h3>
      <p>小説・コミック・ローカル文書まで快適な操作感を追求したネイティブ描画エンジン。</p>
      <ul>
        <li><strong>ローカル書籍</strong>：TXT / EPUB / PDF（安全なサンドボックスコピー経由でインポート）</li>
        <li><strong>ページめくり</strong>：ページカール、スライド、縦スクロール、音量ボタン操作に対応</li>
        <li><strong>高度な拡張</strong>：SVG 段落コメント吹き出し、正規表現置換ルール、カスタムハイライト、しおり、読書統計</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>テーマ＆タイポグラフィ工房</h3>
      <p>本棚カードから章見出し・アイコンまで細部までカスタマイズし、設定を丸ごと共有可能。</p>
      <ul>
        <li>ビジュアル <strong>章タイトルデザイナー</strong> および <strong>9-Slice 背景エディタ</strong> を内蔵</li>
        <li>カスタムフォント、カード/カラーミックス背景、デフォルト表紙、スプラッシュ・タブ・ツールバーアイコン変更</li>
        <li>テーマパック（<code>.qitheme</code>）と読書プリセット（<code>.qipreset</code>）のワンタップ入出力</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>オーディオブック＆カスタム TTS</h3>
      <p>バックグラウンド再生と柔軟な音声合成で、移動中や目を休めたいときの読書をサポート。</p>
      <ul>
        <li>システム音声読み上げ、カスタム <strong>HTTP TTS エンジン</strong>、オーディオブックソースに対応</li>
        <li>HTTP TTS エディタ・ライブテスター・作成ガイドを内蔵</li>
        <li>音声プリキャッシュと再生位置のシームレスな同期</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>ローカルファースト＆同期バックアップ</h3>
      <p>蔵書データはローカル SQLite に保存され、独自アカウントへのロックインはありません。</p>
      <ul>
        <li><strong>iCloud Drive</strong> 自動同期および <strong>WebDAV</strong> バックアップ・復元に対応</li>
        <li>カテゴリ別の細かな同期選択と自動バックアップ設定</li>
        <li>機種変更も簡単なフルバックアップ（<code>.qibackup</code>）のエクスポート・復元</li>
      </ul>
    </td>
  </tr>
</table>

---

## アーキテクチャ

**Swift 6** がネイティブ UI・ページネーション・ジェスチャ・音声・ローカルストレージを担い、**ObjC++ JNI** を介して内蔵の `LegadoCoreEngine.xcframework`（**OpenJDK Mobile** + **LegadoJvmEngine**）へ直接ブリッジします。

<div align="center">
  <img src="assets/architecture.svg" width="100%" alt="Leaflow システムアーキテクチャ" />
</div>

---

## 対応フォーマットと URL スキーム

| カテゴリ | 対応項目 | 備考 |
| :--- | :--- | :--- |
| **ローカル書籍** | `.txt` `.epub` `.pdf` | ファイルアプリ・共有シートから安全にコピーしてインポート |
| **テーマ・ルール** | `.json` `.qitheme` `.qipreset` `.qihighlight` `.styles` | ブックソース、置換ルール、テーマ、プリセット、ハイライト、章タイトルスタイル |
| **バックアップ** | `.qibackup` | ポータブルなフルアーカイブ（WebDAV / iCloud 互換） |
| **URL スキーム** | `leaflow://` `qireader://` `yuedu://` | `import?src=<encoded_url>` によるワンタップインポート対応 |

---

## クイックスタート

### 動作要件

- **macOS** + **Xcode 26.5+**
- **対象 OS**：iOS / iPadOS 26.0+（Mac Catalyst 対応）
- **JDK 21**（`LegadoJvmEngine` のビルドに必要）

### 1. `LegadoCoreEngine.xcframework` のビルド

`Leaflow.xcodeproj` は `LegadoJvmEngine/dist/LegadoCoreEngine.xcframework`（約 127 MB・Git 除外）に依存します。[docs/legado-core-engine-build.md](docs/legado-core-engine-build.md) に従い JDK 21 を準備してビルドしてください：

```bash
bash OpenJdkMobile/scripts/setup_toolchain.sh
bash OpenJdkMobile/scripts/build_openjdk_ios.sh all
bash LegadoJvmEngine/scripts/build_xcframework.sh
```

### 2. Xcode でビルド＆実行

1. `Leaflow.xcodeproj` を開き、Swift Package Manager による `ZIPFoundation` の解決を待ちます。
2. 実機ビルド時は **Signing & Capabilities** で自身の Apple Development Team を選択し、必要に応じて Bundle ID（デフォルト `com.leaflow.app`）および [Leaflow/Leaflow.entitlements](Leaflow/Leaflow.entitlements) / [Info.plist](Info.plist) の iCloud コンテナ ID（デフォルト `iCloud.com.leaflow.app`）を変更します。
3. `Leaflow` スキームでビルドします。未署名 IPA を作成する場合は `bash Tools/build-ipa.sh` を実行してください。

---

## 謝辞・ライセンス

[gedoor/legado](https://github.com/gedoor/legado)、[openjdk/mobile](https://github.com/openjdk/mobile)、[weichsel/ZIPFoundation](https://github.com/weichsel/ZIPFoundation)、[daybrush/moveable](https://github.com/daybrush/moveable) に深く感謝します。

本プロジェクトは **[GNU General Public License v3.0](LICENSE)** のもとで公開されています。

<br />

<div align="center">
  <sub>Crafted with Swift 6 &amp; OpenJDK Mobile &nbsp;·&nbsp; <a href="https://t.me/+PeskoXCZDwg2ODNh">Telegram コミュニティに参加</a></sub>
</div>
