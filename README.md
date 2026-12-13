<div align="center">

<br />

<img src="assets/app-icon.png" width="128" height="128" alt="Leaflow App Icon" />

<h1>Leaflow</h1>

<p><strong>A Native Liquid Glass Reader for iOS &amp; iPadOS 26</strong></p>

<p>Embedded OpenJDK Mobile Legado Engine &nbsp;·&nbsp; Built-in LAN MCP Server for AI Rule Authoring &nbsp;·&nbsp; Visual Theme &amp; Typography Studio</p>

<p align="center"><img src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-26%2B-0F766E?style=flat-square&logo=apple&logoColor=white" alt="iOS / iPadOS 26+" />&nbsp;<img src="https://img.shields.io/badge/Swift-6.0-F05138?style=flat-square&logo=swift&logoColor=white" alt="Swift 6.0" />&nbsp;<img src="https://img.shields.io/badge/Engine-OpenJDK%20Mobile-0284C7?style=flat-square&logo=openjdk&logoColor=white" alt="OpenJDK Mobile" />&nbsp;<img src="https://img.shields.io/badge/MCP-Built--in%20Server-6D28D9?style=flat-square" alt="MCP Server" />&nbsp;<a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-D97706?style=flat-square" alt="GPL-3.0" /></a>&nbsp;<a href="https://t.me/+PeskoXCZDwg2ODNh"><img src="https://img.shields.io/badge/Telegram-Community-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram" /></a></p>

<p><b>English</b> &nbsp;|&nbsp; <a href="README.zh-CN.md">简体中文</a> &nbsp;|&nbsp; <a href="README.zh-TW.md">繁體中文</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a></p>

<p>
  <a href="#highlights">Highlights</a> &nbsp;·&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
  <a href="#formats--url-schemes">Formats</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a> &nbsp;·&nbsp;
  <a href="docs/legado-core-engine-build.md">Engine Build Guide</a> &nbsp;·&nbsp;
  <a href="#license">License</a>
</p>

</div>

---

> [!IMPORTANT]
> **Disclaimer**: This repository contains **zero built-in book sources, scraped content, or copyrighted books**. Leaflow is an open-source local reader and general-purpose rule engine with no ads, no paywalls, and no third-party telemetry SDKs. Please respect local laws and support legitimate content.

---

## Highlights

<table>
  <tr>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>In-Process OpenJDK Mobile</strong>
      <br /><br />
      Runs verbatim upstream Legado Kotlin/Java core, Rhino 1.8, OkHttp 5, Jsoup, XPath, and BouncyCastle natively inside iOS.
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>LAN MCP Server for AI</strong>
      <br /><br />
      Connect Claude, Cursor, or Codex directly to your iPhone/iPad over local Wi-Fi to author, debug, and verify book sources live.
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>Visual Theme Studio</strong>
      <br /><br />
      Craft chapter title layouts, 9-slice backgrounds, custom fonts, toolbar icons, and shareable <code>.qitheme</code> presets effortlessly.
      <br /><br />
    </td>
  </tr>
</table>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Native Legado JVM Engine</h3>
      <p>Instead of fragile regex or partial JavaScript approximations, Leaflow embeds <strong>OpenJDK Mobile (Zero VM)</strong> and the upstream <strong>Legado Kotlin/Java core</strong> directly inside the app process.</p>
      <ul>
        <li>Full rule parity across complex JavaScript extensions, XPath, CSS selectors, JsonPath, and SM2/SM3/SM4/AES/RSA crypto</li>
        <li>Cross-source search, discovery feeds, source switching, batch validation, and an interactive source debugger</li>
        <li>Persistent cookies, login sessions, background WebView execution, and interactive human verification</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Built-in BookSource MCP Server</h3>
      <p>Toggle on the local <strong>HTTP MCP Server</strong> so desktop AI coding assistants on your LAN can collaborate directly with the real engine running on device.</p>
      <ul>
        <li>Expose book-source CRUD and live on-device debug execution to MCP-compatible AI clients</li>
        <li>Built-in lookup of official Legado Rule, JS, XPath, and Regex reference documentation</li>
        <li>Strictly local network — your sources, cookies, and login state never leave your LAN</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Immersive Multi-Format Reader</h3>
      <p>Engineered for tactile, distraction-free reading across novels, comics, and local documents.</p>
      <ul>
        <li><strong>Local Formats</strong>: TXT, EPUB, and PDF with safe sandbox-copy file import</li>
        <li><strong>Page Turns</strong>: Realistic Page Curl, Slide, Vertical Scroll, and hardware volume-key navigation</li>
        <li><strong>Deep Enhancements</strong>: Inline SVG paragraph comment bubbles, regex replacement rules, custom syntax highlights, bookmarks, and reading stats</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Theme &amp; Typography Workshop</h3>
      <p>Tailor every visual surface from bookshelf cards to chapter headings, then package and share your setup.</p>
      <ul>
        <li>Interactive <strong>Chapter Title Designer</strong> and <strong>9-Slice Background Image Editor</strong></li>
        <li>Custom font management, card/color-mixed backgrounds, default covers, splash screen, tab bar, and reader toolbar icon customization</li>
        <li>One-tap export and import of theme bundles (<code>.qitheme</code>) and reader presets (<code>.qipreset</code>)</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Audiobooks &amp; Custom TTS</h3>
      <p>Background audio playback and flexible speech synthesis built for commuting and eyes-free reading.</p>
      <ul>
        <li>Supports native system voices, custom <strong>HTTP TTS engines</strong>, and audiobook sources</li>
        <li>Built-in HTTP TTS editor, live tester, and authoring guide</li>
        <li>Proactive audio pre-caching with seamless playback progress synchronization</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Local-First Storage &amp; Sync</h3>
      <p>Your library lives in local SQLite storage with zero account lock-in — sync or back up on your own terms.</p>
      <ul>
        <li>Automatic <strong>iCloud Drive</strong> sync and <strong>WebDAV</strong> backup/restore</li>
        <li>Granular per-category sync controls and scheduled auto-backup policies</li>
        <li>Portable full backups (<code>.qibackup</code>) for effortless device migration</li>
      </ul>
    </td>
  </tr>
</table>

---

## Architecture

Leaflow separates native Apple platform craftsmanship from upstream rule execution: **Swift 6** powers the UI, pagination, gestures, audio, and local storage, while **ObjC++ JNI** bridges directly into the embedded `LegadoCoreEngine.xcframework` running **OpenJDK Mobile** and **LegadoJvmEngine**.

<div align="center">
  <img src="assets/architecture.svg" width="100%" alt="Leaflow System Architecture" />
</div>

---

## Formats & URL Schemes

| Category | Supported Identifiers | Notes |
| :--- | :--- | :--- |
| **Local Books** | `.txt` `.epub` `.pdf` | Safe copy-on-import via Files picker or iOS Share Sheet |
| **Themes & Rules** | `.json` `.qitheme` `.qipreset` `.qihighlight` `.styles` | Book sources, replace rules, theme packs, presets, highlights, chapter title styles |
| **Backups** | `.qibackup` | Full portable local archive, compatible with WebDAV and iCloud |
| **URL Schemes** | `leaflow://` `qireader://` `yuedu://` | Supports `import?src=<encoded_url>` one-tap import |

---

## Project Layout

```text
leaflow/
├── Leaflow/                    # Swift 6 iOS / iPadOS client app & resources
│   ├── AppIcon.icon/           # iOS 26 Liquid Glass layered Icon Composer document
│   └── ReadMain/
│       ├── Core/               # Pagination, concurrency, theming, SQLite, JNI host bridge
│       ├── Models/             # Book, Chapter, BookSource, Manga, HTTP TTS, Stats models
│       ├── Services/           # Audio/TTS, WebDAV/iCloud backup, MCP HTTP server, caches
│       ├── Views/              # Bookshelf, Reader, Explore/Search, Source tools, Settings
│       └── Resources/          # Chapter Title Designer assets & Legado reference docs
├── LegadoJvmEngine/            # Kotlin/Java Legado core, Gradle build & XCFramework packager
├── OpenJdkMobile/              # OpenJDK Mobile iOS toolchain & cross-compilation scripts
├── Tools/                      # Unsigned IPA packager (build-ipa.sh) & icon preview renderer
├── docs/                       # Reproducible LegadoCoreEngine.xcframework build manual
└── scripts/                    # Architecture boundary & performance analysis scripts
```

---

## Quick Start

### Prerequisites

- **macOS** with **Xcode 26.5+**
- **Target OS**: iOS / iPadOS 26.0+ *(Mac Catalyst enabled)*
- **JDK 21** (required to compile `LegadoJvmEngine`)

### 1. Build `LegadoCoreEngine.xcframework`

`Leaflow.xcodeproj` links `LegadoJvmEngine/dist/LegadoCoreEngine.xcframework` (~127 MB, excluded from Git). Follow [docs/legado-core-engine-build.md](docs/legado-core-engine-build.md) to set up JDK 21 and build the framework from source:

```bash
# 1. Initialize isolated toolchain (Boot JDK 26, Gradle 8.13, libffi-ios, openjdk/mobile)
bash OpenJdkMobile/scripts/setup_toolchain.sh

# 2. Build Host JDK (see docs/legado-core-engine-build.md) and iOS static libraries
bash OpenJdkMobile/scripts/build_openjdk_ios.sh all

# 3. Package LegadoCoreEngine.xcframework into LegadoJvmEngine/dist/
bash LegadoJvmEngine/scripts/build_xcframework.sh
```

### 2. Open & Run in Xcode

1. Open `Leaflow.xcodeproj` and let Swift Package Manager resolve `ZIPFoundation`.
2. For physical device builds, select your Apple Development Team under **Signing & Capabilities** and adjust identifiers if needed:
   - **Bundle Identifier**: defaults to `com.leaflow.app`
   - **iCloud Container**: `iCloud.com.leaflow.app` in [Leaflow/Leaflow.entitlements](Leaflow/Leaflow.entitlements) and [Info.plist](Info.plist) *(local backup and WebDAV work without iCloud capabilities)*
3. Select the `Leaflow` scheme and build.

### 3. Build an Unsigned IPA *(Optional)*

```bash
bash Tools/build-ipa.sh
```

Outputs `dist/Leaflow-<version>(<build>)-unsigned.ipa` ready for custom re-signing.

<details>
<summary><strong>Developer Tips &amp; Troubleshooting</strong></summary>

- **Apple Silicon Simulators**: `build_xcframework.sh` packages `x86_64` for iOS Simulator and `arm64` for iOS Device by default. On Apple Silicon Macs, pick a **Rosetta Simulator** destination in Xcode or build for `iphoneos (arm64)`.
- **Run JVM Engine Tests**:
  ```bash
  JAVA_HOME="$HOME/.local/legado-toolchain/jdk21/Contents/Home" \
    "$HOME/.local/legado-toolchain/gradle/bin/gradle" -p LegadoJvmEngine --no-daemon test
  ```
- **Architecture Boundary Verification**:
  ```bash
  python3 scripts/check_architecture_boundaries.py
  ```

</details>

---

## Acknowledgements

Leaflow stands on the shoulders of outstanding open-source projects:

- [gedoor/legado](https://github.com/gedoor/legado) — Open-source Legado 3.0 core rule & parsing ecosystem
- [openjdk/mobile](https://github.com/openjdk/mobile) — OpenJDK Mobile runtime for mobile platforms
- [weichsel/ZIPFoundation](https://github.com/weichsel/ZIPFoundation) — Native Swift ZIP archive library
- [daybrush/moveable](https://github.com/daybrush/moveable) — Interactive layout engine for the Chapter Title Designer

---

## License

Leaflow is licensed under the **[GNU General Public License v3.0](LICENSE)**.

<br />

<div align="center">
  <sub>Crafted with Swift 6 &amp; OpenJDK Mobile &nbsp;·&nbsp; <a href="https://t.me/+PeskoXCZDwg2ODNh">Join Telegram Community</a></sub>
</div>
