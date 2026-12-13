<div align="center">

<br />

<img src="assets/app-icon.png" width="128" height="128" alt="Leaflow App Icon" />

<h1>Leaflow</h1>

<p><strong>为 iOS &amp; iPadOS 26 打造的原生液态玻璃全能阅读器</strong></p>

<p>内嵌 OpenJDK Mobile 原生 Legado 引擎 &nbsp;·&nbsp; 局域网 MCP AI 辅助写源 &nbsp;·&nbsp; 可视化主题与排版工坊</p>

<p align="center"><img src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-26%2B-0F766E?style=flat-square&logo=apple&logoColor=white" alt="iOS / iPadOS 26+" />&nbsp;<img src="https://img.shields.io/badge/Swift-6.0-F05138?style=flat-square&logo=swift&logoColor=white" alt="Swift 6.0" />&nbsp;<img src="https://img.shields.io/badge/Engine-OpenJDK%20Mobile-0284C7?style=flat-square&logo=openjdk&logoColor=white" alt="OpenJDK Mobile" />&nbsp;<img src="https://img.shields.io/badge/MCP-Built--in%20Server-6D28D9?style=flat-square" alt="MCP Server" />&nbsp;<a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-D97706?style=flat-square" alt="GPL-3.0" /></a>&nbsp;<a href="https://t.me/+PeskoXCZDwg2ODNh"><img src="https://img.shields.io/badge/Telegram-%E4%BA%A4%E6%B5%81%E7%BE%A4%E7%BB%84-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram" /></a></p>

<p><a href="README.md">English</a> &nbsp;|&nbsp; <b>简体中文</b> &nbsp;|&nbsp; <a href="README.zh-TW.md">繁體中文</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a></p>

<p>
  <a href="#核心特性">核心特性</a> &nbsp;·&nbsp;
  <a href="#架构一览">架构一览</a> &nbsp;·&nbsp;
  <a href="#支持格式与链接协议">支持格式</a> &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp;
  <a href="docs/legado-core-engine-build.md">引擎构建手册</a> &nbsp;·&nbsp;
  <a href="#开源协议">开源协议</a>
</p>

</div>

---

> [!IMPORTANT]
> **免责声明**：本仓库**不包含任何内置书源、爬取内容或版权书籍**。Leaflow 仅作为开源本地阅读与通用规则解析工具发布，零广告、零内购、零第三方统计 SDK。请遵守所在地区法律法规并支持正版内容。

---

## 核心特性

<table>
  <tr>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>进程内嵌 OpenJDK Mobile</strong>
      <br /><br />
      直接在 iOS 进程内运行原版 Legado Kotlin/Java 核心、Rhino 1.8、OkHttp 5、Jsoup、XPath 与 BouncyCastle。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>局域网 MCP AI 写源</strong>
      <br /><br />
      通过局域网将 Claude、Cursor、Codex 直连你的 iPhone/iPad，实现 AI 辅助编写、真机调试与验证书源。
      <br /><br />
    </td>
    <td width="33.3%" align="center" valign="top">
      <br />
      <strong>可视化主题工坊</strong>
      <br /><br />
      自由定制章节标题样式、九宫格背景图、字体与工具栏图标，并一键打包分享 <code>.qitheme</code> 主题包。
      <br /><br />
    </td>
  </tr>
</table>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>原生 Legado JVM 解析引擎</h3>
      <p>不同于脆弱的正则或残缺 JS 模拟，Leaflow 在应用进程内直接嵌入 <strong>OpenJDK Mobile (Zero VM)</strong> 与上游原版 <strong>Legado Kotlin/Java 核心</strong>。</p>
      <ul>
        <li>高兼容运行复杂书源规则、JS 扩展、XPath / CSS / JsonPath 及 SM2/SM3/SM4/AES/RSA 加解密</li>
        <li>完整支持发现页、跨源搜索、换源、批量校验与交互式书源调试器</li>
        <li>支持 Cookie 与登录态持久化、后台 WebView 解析与人机验证交互</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>内置局域网书源 MCP 服务</h3>
      <p>在设置中开启本地 <strong>HTTP MCP Server</strong>，即可让局域网内的桌面 AI 助手直接对接真机解析引擎。</p>
      <ul>
        <li>向兼容 MCP 的 AI 客户端开放书源增删改查与真机调试能力</li>
        <li>内置完整 Legado 规则 / JS / XPath / 正则帮助文档查询</li>
        <li>纯局域网通信，书源与登录凭据绝不上传任何第三方云端</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>全场景沉浸式阅读</h3>
      <p>面向长篇阅读、漫画与本地文档深度打磨的原生排版与手势引擎。</p>
      <ul>
        <li><strong>本地书籍</strong>：支持 TXT、EPUB、PDF，从文件 App 安全复制导入</li>
        <li><strong>多种翻页</strong>：仿真翻页（Page Curl）、覆盖/平移、上下滚动与音量键翻页</li>
        <li><strong>阅读增强</strong>：段评 SVG 气泡解析、正文净化替换规则、自定义语法高亮、书签与阅读统计</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>主题与排版视觉工坊</h3>
      <p>从书架卡片到章节标题、从图标到配色，几乎所有视觉细节皆可自由编排。</p>
      <ul>
        <li>内置可视化 <strong>章节标题设计器</strong> 与 <strong>九宫格背景图编辑器</strong></li>
        <li>支持自定义字体导入、卡片/混色背景、默认封面、启动页、Tab 图标与阅读工具栏图标自定义</li>
        <li>一键导出和导入主题包（<code>.qitheme</code>）与阅读预设（<code>.qipreset</code>）</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>听书与自定义 TTS 朗读</h3>
      <p>完整支持后台音频播放与多引擎语音合成，适合通勤与护眼听书。</p>
      <ul>
        <li>同时支持系统语音朗读、自定义 <strong>HTTP TTS 引擎</strong> 与听书源</li>
        <li>内置 HTTP TTS 编辑调试器与完整编写指南</li>
        <li>音频预加载缓存与朗读进度无缝同步</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>本地优先与多端同步</h3>
      <p>数据默认存放于本地 SQLite 数据库，不绑定任何账号体系，备份方式完全由你掌控。</p>
      <ul>
        <li>支持 <strong>iCloud Drive</strong> 自动同步与 <strong>WebDAV</strong>（如坚果云等）备份恢复</li>
        <li>支持按数据分类精细勾选同步内容与自动备份策略</li>
        <li>导出完整便携备份包（<code>.qibackup</code>），换机迁移一步到位</li>
      </ul>
    </td>
  </tr>
</table>

---

## 架构一览

Leaflow 将原生苹果交互体验与上游规则引擎彻底解耦：**Swift 6** 负责界面、排版、手势、音频与本地存储，**ObjC++ JNI** 直接桥接至内嵌的 `LegadoCoreEngine.xcframework`（运行 **OpenJDK Mobile** 与 **LegadoJvmEngine**），确保复杂书源行为与上游保持高度一致。

<div align="center">
  <img src="assets/architecture.svg" width="100%" alt="Leaflow 系统架构图" />
</div>

---

## 支持格式与链接协议

| 类别 | 支持项 | 说明 |
| :--- | :--- | :--- |
| **本地书籍** | `.txt` `.epub` `.pdf` | 支持系统文件选择器与「分享到 Leaflow」安全复制导入 |
| **规则与配置** | `.json` `.qitheme` `.qipreset` `.qihighlight` `.styles` | 书源、替换规则、主题包、阅读预设、高亮规则、章节标题样式 |
| **数据备份** | `.qibackup` | 本地全量便携备份，兼容 WebDAV 与 iCloud 同步 |
| **URL Scheme** | `leaflow://` `qireader://` `yuedu://` | 支持 `import?src=<encoded_url>` 一键导入书源或配置 |

---

## 项目结构

```text
leaflow/
├── Leaflow/                    # Swift 6 iOS / iPadOS 客户端源码与资源
│   ├── AppIcon.icon/           # iOS 26 液态玻璃分层 Icon Composer 工程
│   └── ReadMain/
│       ├── Core/               # 排版分页、并发调度、主题引擎、SQLite 与 JNI 宿主桥接
│       ├── Models/             # 书籍、章节、书源、漫画、HTTP TTS 与统计模型
│       ├── Services/           # 听书/TTS、WebDAV/iCloud 备份、MCP HTTP 服务与缓存
│       ├── Views/              # 书架、阅读器、发现/搜索、书源工具与设置视图
│       └── Resources/          # 章节标题设计器前端资源与 Legado 参考文档
├── LegadoJvmEngine/            # Kotlin/Java Legado 核心引擎、Gradle 与 XCFramework 打包脚本
├── OpenJdkMobile/              # 面向 iOS 的 OpenJDK Mobile 工具链与跨平台编译脚本
├── Tools/                      # 无签名 IPA 打包脚本（build-ipa.sh）与图标预览脚本
├── docs/                       # LegadoCoreEngine.xcframework 本地复现构建指南
└── scripts/                    # 架构边界检查与性能分析脚本
```

---

## 快速开始

### 环境要求

- **macOS** + **Xcode 26.5+**
- **目标系统**：iOS / iPadOS 26.0+（开启 Mac Catalyst 支持）
- **JDK 21**（用于编译 `LegadoJvmEngine`）

### 1. 构建 `LegadoCoreEngine.xcframework`

`Leaflow.xcodeproj` 依赖 `LegadoJvmEngine/dist/LegadoCoreEngine.xcframework`（约 127 MB，未纳入 Git 仓库）。请先参考 [docs/legado-core-engine-build.md](docs/legado-core-engine-build.md) 准备 JDK 21 并从源码复现构建：

```bash
# 1. 初始化隔离工具链（Boot JDK 26 / Gradle 8.13 / libffi-ios / openjdk-mobile）
bash OpenJdkMobile/scripts/setup_toolchain.sh

# 2. 编译 Host JDK（详见 docs/legado-core-engine-build.md）与 iOS 静态库
bash OpenJdkMobile/scripts/build_openjdk_ios.sh all

# 3. 打包 LegadoCoreEngine.xcframework -> LegadoJvmEngine/dist/
bash LegadoJvmEngine/scripts/build_xcframework.sh
```

### 2. 在 Xcode 中打开并运行

1. 打开 `Leaflow.xcodeproj`，等待 Swift Package Manager 解析 `ZIPFoundation`。
2. 如需真机运行，在 **Signing & Capabilities** 中选择你自己的 Apple Development Team，并按需修改标识：
   - **Bundle Identifier**：默认 `com.leaflow.app`
   - **iCloud 容器**：[Leaflow/Leaflow.entitlements](Leaflow/Leaflow.entitlements) 与 [Info.plist](Info.plist) 中的 `iCloud.com.leaflow.app`（本地备份与 WebDAV 不依赖 iCloud 权限）
3. 选择 `Leaflow` Scheme 编译运行。

### 3. 构建未签名 IPA（可选）

```bash
bash Tools/build-ipa.sh
```

产物将输出至 `dist/Leaflow-<版本号>(<Build>)-unsigned.ipa`，可供自签工具重签安装。

<details>
<summary><strong>开发与排错小贴士（点击展开）</strong></summary>

- **Apple Silicon 模拟器说明**：`build_xcframework.sh` 默认打包的模拟器切片为 `x86_64`（真机切片为 `arm64`）。在 Apple Silicon Mac 上运行 iOS 模拟器时，请在 Xcode 中选择 **Rosetta 模拟器**目标，或直接编译 `iphoneos (arm64)` 真机目标。
- **运行 JVM 引擎单元测试**：
  ```bash
  JAVA_HOME="$HOME/.local/legado-toolchain/jdk21/Contents/Home" \
    "$HOME/.local/legado-toolchain/gradle/bin/gradle" -p LegadoJvmEngine --no-daemon test
  ```
- **架构边界检查**：
  ```bash
  python3 scripts/check_architecture_boundaries.py
  ```

</details>

---

## 致谢

Leaflow 的实现离不开以下优秀开源项目：

- [gedoor/legado](https://github.com/gedoor/legado) — 开源阅读 3.0 核心规则与解析生态
- [openjdk/mobile](https://github.com/openjdk/mobile) — 面向移动平台的 OpenJDK 运行时项目
- [weichsel/ZIPFoundation](https://github.com/weichsel/ZIPFoundation) — Swift 原生 ZIP 压缩解压库
- [daybrush/moveable](https://github.com/daybrush/moveable) — 章节标题可视化设计器交互引擎

---

## 开源协议

本项目基于 **[GNU General Public License v3.0](LICENSE)** 开源。

<br />

<div align="center">
  <sub>Crafted with Swift 6 &amp; OpenJDK Mobile &nbsp;·&nbsp; <a href="https://t.me/+PeskoXCZDwg2ODNh">加入 Telegram 交流群组</a></sub>
</div>
