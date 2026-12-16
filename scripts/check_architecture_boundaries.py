#!/usr/bin/env python3
"""
Permanent Clean Architecture v3 (Route B2 + Route 1) architectural boundary gate for QiReader (Leaflow).

Enforces strict 4-source-set JVM separation:
  - LegadoJvmEngine (Diskless Stateless Book-Source Engine, ZERO Canvas/Bitmap drawing):
      1. src/aosp-vendored   : Verbatim Google AOSP android-14.0.0_r67 (Apache 2.0) + official IANA/Android MIME tables (ZERO native methods, ZERO io.legado.* imports)
      2. src/android-runtime : Minimal iOS platform adapters & thin stubs (<= 900 LOC, ZERO io.legado.* imports)
      3. src/legado-core     : Pure Legado book-source engine (locked // LEAFLOW-SEAM whitelist, ZERO RSS/LocalBook/Glide/Room)
      4. src/engine          : Thin engine services, EngineStore, and 13-action LegadoEngine facade (<= 330 LOC)
  - Official Maven artifacts replace hand-written androidx annotations, LruCache, SparseArray & Set-Cookie parsing:
      - androidx.annotation:annotation-jvm
      - androidx.collection:collection-jvm (LruCache & SparseArrayCompat)
      - okhttp3.Cookie.parse inside android.webkit.CookieManager
  - Swift (Single Owner of Storage, UI, 5 Native Platform Primitives, Local Books, WebDAV):
      - LegadoStateStore.swift owns all persistent cookies & KV cache in SQLite WAL
      - BackupService.swift exports/imports KV snapshots via LegadoStateStore (never raw LegadoJvmState/kv_cache.json)
      - CookiePersistenceService.swift loads bundled official Mozilla public_suffix_list.dat (ZERO hardcoded suffix table)
      - LegadoImgTagParser.swift derives interactive bubbles at render time from verbatim chapter content
      - Local books & App WebDAV protocol remain 100% native Swift with ZERO JVM coupling

Exit code 0 on pass, 1 on any boundary violation.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []


def check_absent(rel_path: str, patterns: list[tuple[str, str]]) -> None:
    full = os.path.join(ROOT, rel_path)
    if not os.path.exists(full):
        errors.append(f"[MISSING FILE] {rel_path} (check_absent target missing)")
        return
    with open(full, "r", encoding="utf-8") as f:
        text = f.read()
    for regex, reason in patterns:
        if re.search(regex, text, re.MULTILINE):
            errors.append(f"[FORBIDDEN] {rel_path}: {reason} (matched /{regex}/)")


def check_present(rel_path: str, patterns: list[tuple[str, str]]) -> None:
    full = os.path.join(ROOT, rel_path)
    if not os.path.exists(full):
        errors.append(f"[MISSING FILE] {rel_path}")
        return
    with open(full, "r", encoding="utf-8") as f:
        text = f.read()
    for regex, reason in patterns:
        if not re.search(regex, text, re.MULTILINE):
            errors.append(f"[MISSING INVARIANT] {rel_path}: {reason} (expected /{regex}/)")


# 1. OpenJDK Mobile JNI boundary (5 stateless primitives, ZERO graphicsCodec / flushState / httpRequest) & build hardening
check_present("LegadoJvmEngine/objc/LegadoEngine.h", [
    (r"@protocol LegadoPlatformHost", "ObjC header must define 5-primitive LegadoPlatformHost"),
    (r"@interface LegadoEngine", "ObjC header must expose LegadoEngine"),
    (r"cookieHeader", "LegadoPlatformResponse must carry explicit cookieHeader (zero X-Legado-WebView-Cookies header tunneling)"),
])
check_absent("LegadoJvmEngine/objc/LegadoEngine.h", [
    (r"transformText", "Dead no-op transformText primitive must stay deleted"),
    (r"httpRequest", "Platform httpRequest fallback is permanently forbidden (100% OkHttp)"),
    (r"graphicsCodec", "Route B2: graphicsCodec JNI primitive is permanently deleted"),
    (r"flushState", "Diskless JVM: dead no-op flushState is permanently deleted"),
    (r"\bpslPath\b", "Dead pslPath initialize parameter must stay deleted"),
])
check_present("LegadoJvmEngine/objc/LegadoEngine.mm", [
    (r"JNI_CreateJavaVM", "JNI runtime must boot embedded OpenJDK Mobile Zero VM"),
    (r"RegisterNatives", "JNI runtime must bind native platform primitives via RegisterNatives"),
    (r"-Xint", "iOS OpenJDK Mobile Zero VM must run in interpreter mode (-Xint)"),
    (r"-Xrs", "Embedded JVM must disable signal chaining (-Xrs)"),
    (r"std::atomic<JavaVM \*>", "gJvm must be stored atomically"),
    (r"updateRuntimeConfig", "JNI runtime must expose push-based updateRuntimeConfig"),
])
check_absent("LegadoJvmEngine/objc/LegadoEngine.mm", [
    (r"LegadoLastSwiftErrorKey", "Cross-thread threadDictionary Swift error stash is forbidden"),
    (r"NativeGraphicsCodec|nativeGraphicsCodec", "Route B2: graphicsCodec JNI binding must stay deleted"),
    (r"gFlushStateMid|\+ \(void\)flushState", "Diskless JVM: dead flushState JNI binding must stay deleted"),
    (r"\bpslPath\b", "Dead pslPath initialize parameter must stay deleted"),
])
check_present("LegadoJvmEngine/scripts/build_xcframework.sh", [
    (r"-fobjc-arc-exceptions", "LegadoEngine.mm must be compiled with -fobjc-arc-exceptions"),
    (r"jdk\.charsets", "OpenJDK jimage must include jdk.charsets for GBK/GB18030/Big5"),
    (r"jdk\.localedata", "OpenJDK jimage must include jdk.localedata for Chinese/international locales"),
    (r"jimage-cache-arm64", "Build script must generate separate arm64 jimage for ios-device"),
    (r"cacerts", "Build script must verify and fingerprint cacerts"),
])
check_absent("LegadoJvmEngine/scripts/build_xcframework.sh", [
    (r"-lsqlite3|LegadoSqliteJni\.mm", "JVM SQLite C-JNI stack is permanently removed"),
    (r"cp .*2>/dev/null \|\| true", "Critical JDK asset copies must fail loudly instead of silently ignoring errors"),
])
check_present("LegadoJvmEngine/build.gradle.kts", [
    (r"androidx\.annotation:annotation-jvm", "Must use official Google Maven androidx.annotation:annotation-jvm"),
    (r"androidx\.collection:collection-jvm", "Must use official Google Maven androidx.collection:collection-jvm"),
])
check_absent("LegadoJvmEngine/build.gradle.kts", [
    (r"sqlite-jdbc", "JVM sqlite-jdbc dependency is permanently removed"),
    (r"kxml2", "Unused kxml2 dependency must stay removed"),
    (r"src/upstream|src/android-shim|src/platform-spi|src/engine-api", "Legacy 4-layer source roots must not be referenced"),
])
check_present("LegadoJvmEngine/src/main/resources/META-INF/services/kotlinx.coroutines.internal.MainDispatcherFactory", [
    (r"com\.leaflow\.legado\.jvm\.LegadoMainDispatcherFactory", "Coroutines MainDispatcherFactory SPI must be registered"),
])
check_present("Leaflow.xcodeproj/project.pbxproj", [
    (r"LegadoJvmEngine/dist/LegadoCoreEngine\.xcframework", "Xcode project must link OpenJDK Mobile LegadoJvmEngine XCFramework"),
])

# 2. Strict JVM source-set invariants (src/aosp-vendored, src/android-runtime, src/legado-core, src/engine)
aosp_dir = os.path.join(ROOT, "LegadoJvmEngine", "src", "aosp-vendored")
if not os.path.isdir(aosp_dir):
    errors.append("[MISSING DIR] LegadoJvmEngine/src/aosp-vendored")
else:
    for req_rel in (
        "LegadoJvmEngine/src/aosp-vendored/AOSP_MANIFEST.md",
        "LegadoJvmEngine/src/aosp-vendored/resources/res/debian.mime.types",
        "LegadoJvmEngine/src/aosp-vendored/resources/res/android.mime.types",
    ):
        if not os.path.isfile(os.path.join(ROOT, req_rel)):
            errors.append(f"[MISSING AOSP ASSET] {req_rel}")
    for dirpath, _, filenames in os.walk(os.path.join(aosp_dir, "java")):
        for fn in filenames:
            if fn.endswith(".java"):
                rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
                check_present(rel, [
                    (r"^// AOSP-VENDORED: android-14\.0\.0_r67 ", "aosp-vendored Java file must carry AOSP provenance banner"),
                ])
                check_absent(rel, [
                    (r"^\s*import\s+io\.legado\.", "aosp-vendored must NEVER import io.legado.*"),
                    (r"^\s*(?:public|private|protected)?\s*(?:static\s+)?native\s+", "aosp-vendored must contain ZERO native methods"),
                ])

runtime_dir = os.path.join(ROOT, "LegadoJvmEngine", "src", "android-runtime")
if not os.path.isdir(runtime_dir):
    errors.append("[MISSING DIR] LegadoJvmEngine/src/android-runtime")
else:
    runtime_loc = 0
    for dirpath, _, filenames in os.walk(runtime_dir):
        for fn in filenames:
            if fn.endswith((".java", ".kt")):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                with open(full, "r", encoding="utf-8") as f:
                    runtime_loc += sum(1 for _ in f)
                check_absent(rel, [
                    (r"^\s*import\s+io\.legado\.", "android-runtime must NEVER import io.legado.* (layer inversion)"),
                    (r"^\s*import\s+com\.leaflow\.", "android-runtime must NEVER import com.leaflow.* (layer inversion)"),
                ])
    if runtime_loc > 900:
        errors.append(f"[RUNTIME BLOAT] LegadoJvmEngine/src/android-runtime has {runtime_loc} LOC (max allowed: 900)")

check_absent("LegadoJvmEngine/src/android-runtime/java/android/text/Html.java", [
    (r"\\uE000LEGADO_", "Html.fromHtml must use Jsoup NodeTraversor instead of private-use sentinel hacks"),
])
check_present("LegadoJvmEngine/src/android-runtime/java/android/text/Html.java", [
    (r"NodeTraversor\.traverse", "Html.fromHtml must delegate DOM traversal to Jsoup NodeTraversor"),
])

# Enforce exact // LEAFLOW-SEAM whitelist in src/legado-core
ALLOWED_LEAFLOW_SEAMS = {
    "LegadoJvmEngine/src/legado-core/java/io/legado/app/lib/icu4j/CharsetDetector.java",
    "LegadoJvmEngine/src/legado-core/kotlin/com/script/rhino/RhinoClassShutter.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/com/script/rhino/RhinoScriptEngine.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/BaseSource.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/Book.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/rule/FlexChildStyle.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/CacheManager.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/ConcurrentRateLimiter.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/JsExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/RuleBigDataHelp.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/book/BookExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/book/BookHelp.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/book/ContentProcessor.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/config/SourceConfig.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/CookieManager.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/CookieStore.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/HttpHelper.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/OkHttpUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/source/BaseSourceExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/source/BookSourceExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/source/SourceVerificationHelp.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/webView/WebJsExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/SharedJsScope.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/SourceCallBack.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/analyzeRule/AnalyzeRule.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/webBook/SearchModel.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/analyzeRule/AnalyzeUrl.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/ui/login/SourceLoginJsExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/ArchiveUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/ChineseUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/ConvertExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/FileExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/FileUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/FlowExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/HtmlFormatter.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/ImageUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/InfoMap.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/NetworkUtils.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/RegexExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/utils/StringExtensions.kt",
}
core_dir = os.path.join(ROOT, "LegadoJvmEngine", "src", "legado-core")
if os.path.isdir(core_dir):
    for dirpath, _, filenames in os.walk(core_dir):
        for fn in filenames:
            if fn.endswith((".java", ".kt")):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                with open(full, "r", encoding="utf-8") as f:
                    if "LEAFLOW-SEAM" in f.read() and rel not in ALLOWED_LEAFLOW_SEAMS:
                        errors.append(f"[UNAPPROVED SEAM] {rel} is not in ALLOWED_LEAFLOW_SEAMS whitelist")

# Across ALL non-test JVM sources: ZERO getDeclaredField (except Rhino's own VMBridgeReflect),
# ZERO cookies.json/kv_cache.json file literals, ZERO fake TTS wrappers, ZERO graphicsCodec
for layer in ("aosp-vendored", "android-runtime", "legado-core", "engine"):
    layer_dir = os.path.join(ROOT, "LegadoJvmEngine", "src", layer)
    if not os.path.isdir(layer_dir):
        errors.append(f"[MISSING DIR] LegadoJvmEngine/src/{layer}")
        continue
    for dirpath, _, filenames in os.walk(layer_dir):
        for fn in filenames:
            if fn.endswith((".java", ".kt")):
                rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
                patterns = [
                    (r'"cookies\.json"|"kv_cache\.json"', "JVM diskless engine must NEVER read or write cookies.json or kv_cache.json"),
                    (r"\bTtsCheckResponse\b|\bTtsCheckJsExtensions\b", "Hand-written fake TTS wrapper is forbidden"),
                    (r"applyReplacePreservingZwsp", "Duplicate ZWSP replace-rule engine is permanently deleted"),
                    (r"\bgraphicsCodec\b|\bnativeGraphicsCodec\b", "Route B2: graphicsCodec JNI primitive is permanently deleted"),
                    (r"X-Legado-WebView-Cookies", "Fake X-Legado-WebView-Cookies header tunneling is permanently forbidden; use RawPlatformResponse.cookieHeader"),
                ]
                if not rel.endswith("com/script/rhino/VMBridgeReflect.kt"):
                    patterns.append((r"getDeclaredField\(", "Private-field reflection (getDeclaredField) is permanently forbidden"))
                check_absent(rel, patterns)

check_present("LegadoJvmEngine/src/android-runtime/java/android/webkit/CookieManager.java", [
    (r"Cookie\.parse\(", "android.webkit.CookieManager must delegate RFC 6265 Set-Cookie parsing to okhttp3.Cookie.parse"),
])
check_absent("LegadoJvmEngine/src/android-runtime/java/android/webkit/CookieManager.java", [
    (r"evictSuffix\(\"_session_cookie\"\)", "WebView CookieManager.removeSessionCookies must never wipe OkHttp session cookies"),
    (r"persistentWebCookies|sessionWebCookies", "android-runtime CookieManager must delegate storage to bridge"),
    (r"SimpleDateFormat|parseHttpDateMillis", "Hand-written HTTP date parser is forbidden; delegate to okhttp3.Cookie.parse"),
])
check_present("LegadoJvmEngine/src/android-runtime/java/android/util/LruCache.java", [
    (r"extends androidx\.collection\.LruCache", "android.util.LruCache must subclass official androidx.collection.LruCache"),
])
check_present("LegadoJvmEngine/src/android-runtime/java/android/util/SparseArray.java", [
    (r"extends SparseArrayCompat|extends androidx\.collection\.SparseArrayCompat", "android.util.SparseArray must subclass official androidx.collection.SparseArrayCompat"),
])

# 3. Thin LegadoEngine facade (<= 330 LOC, exact 13 actions, full Rhino blocklist, single-entrypoint host binding)
legado_engine_rel = "LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/LegadoEngine.kt"
legado_engine_path = os.path.join(ROOT, legado_engine_rel)
if not os.path.exists(legado_engine_path):
    errors.append(f"[MISSING FILE] {legado_engine_rel}")
else:
    with open(legado_engine_path, "r", encoding="utf-8") as f:
        engine_text = f.read()
    line_count = engine_text.count("\n") + (0 if engine_text.endswith("\n") else 1)
    if line_count > 330:
        errors.append(f"[FACADE BLOAT] {legado_engine_rel} has {line_count} lines (max allowed: 330)")
    actions = sorted(set(re.findall(r'^\s*"([a-zA-Z0-9_.]+)"\s*->', engine_text, re.MULTILINE)))
    if len(actions) > 13:
        errors.append(f"[ACTION BLOAT] {legado_engine_rel} dispatches {len(actions)} unique actions (max allowed: 13): {actions}")

check_present(legado_engine_rel, [
    (r"return LegadoPlatformRegistry\.withHost\(host", "LegadoEngine.invoke/invokeBinary must bind active host at the single top-level entrypoint"),
    (r"IosSystemProxySelector\.installOnce\(\)", "JVM initialize must install IosSystemProxySelector"),
    (r"LegadoCookieManagerBridge\.install\(\)", "JVM initialize must wire LegadoCookieManagerBridge into android-runtime"),
])
check_present("LegadoJvmEngine/src/legado-core/kotlin/com/script/rhino/RhinoClassShutter.kt", [
    (r'"com\.leaflow"', "Rhino sandbox must block entire com.leaflow package prefix"),
])
check_absent(legado_engine_rel, [
    (r"\"localBook\.", "JVM LegadoEngine must NOT contain any localBook.* RPCs"),
    (r"\"db\.syncSnapshot\"", "JVM LegadoEngine must NOT contain db.syncSnapshot mirror sync"),
    (r"LegadoLocalBookFacade", "LegadoLocalBookFacade must stay deleted from JVM"),
    (r"\.getOrElse\s*\{\s*BookSource\(\)\s*\}", "BookSource deserialization must never silently swallow errors into empty BookSource()"),
    (r"TtsWebSocketJsExtensions|handleTtsWsMessage", "Custom non-upstream WebSocket TTS must stay deleted"),
    (r"\bfun flushState\b", "Diskless JVM must not expose dead no-op flushState"),
    (r"\bpslPath\b", "Dead pslPath initialize parameter must stay deleted"),
])

check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/LegadoPlatformPort.kt", [
    (r"fun resolveSafeSandboxFile\(", "JVM file access must enforce sandbox containment via resolveSafeSandboxFile"),
    (r"RequestContext", "LegadoPlatformRegistry must use explicit coroutine RequestContext"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/LegadoPlatformPort.kt", [
    (r"\bfun httpRequest\b", "LegadoPlatformPort must not define httpRequest fallback"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/EngineCodec.kt", [
    (r"bookSourceDao\.insert", "parseBookSource must be pure in-memory with zero DB writes"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/LoginService.kt", [
    (r"put\(\"java\",\s*(?:ctx\.)?loginJava\)", "LoginService must bind SourceLoginJsExtensions as java"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/LoginService.kt", [
    (r"toastCapturingHost|formatLoginHeaderDisplay|无登录头信息|upLoginData\(|reLoginView\(|buttonActionLong", "LoginService must stay zero-glue without toastCapturingHost, dual notification callbacks, dead legacy modes, or JVM UI text formatting"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/LegadoPlatformPort.kt", [
    (r"\bfun upLoginData\b|\bfun reLoginView\b", "Dead dual-channel upLoginData/reLoginView callbacks must stay deleted"),
])
check_absent("Leaflow/ReadMain/Views/Source/SourceLoginView.swift", [
    (r"LoginUIBridgeNotification|Task\.detached", "SourceLoginView must not use dual-channel login notifications or bypass LegadoIO via Task.detached"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/JSRuntime/LegadoCoreEngineHost.swift", [
    (r"LegadoLoginUIBridgeHelper", "Dead LegadoLoginUIBridgeHelper dual-channel glue must stay deleted"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/ContentProcessService.kt", [
    (r'"matchRegex"', "Dead matchRegex sub-op must stay deleted"),
    (r"AppConfig\.chineseConverterType\s*=|AppConfig\.adaptSpecialStyle\s*=", "ContentProcessService must pass overrides via RequestContext instead of mutating global AppConfig"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/MediaTtsService.kt", [
    (r"readBoundedBytes\(", "MediaTtsService must bound binary response reads to protect the 256MB JVM heap"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/WebJsSessionManager.kt", [
    (r"extractReqIdFromResultScript|contains\(\", true\)\"\)", "WebJsSessionManager must use typed asyncResultHook instead of scraping JS callback strings"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/io/legado/app/utils/ImageAndEventCompat.kt", [
    (r"Parser\.xmlParser\(\)", "SvgUtils must parse SVG attributes with Jsoup XML parser instead of hand-written regexes"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/io/legado/app/utils/ImageAndEventCompat.kt", [
    (r"SVG_TAG_RE|VIEWBOX_RE", "Hand-written SVG regex parser must stay deleted"),
    (r"UP_DOWNLOAD|SAVE_CONTENT", "Unobserved ghost reader EventBus emissions must stay deleted"),
])
check_present("LegadoJvmEngine/src/engine/java/io/legado/app/utils/compress/LibArchiveUtils.java", [
    (r"TarArchiveInputStream\.matches", "LibArchiveUtils must delegate TAR detection to commons-compress TarArchiveInputStream.matches"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/io/legado/app/help/http/CronetCompat.kt", [
    (r"AutoClosingInflaterInputStream", "CronetCompat must close native Inflater deterministically"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/io/legado/app/help/http/CronetCompat.kt", [
    (r"noRedirectClient|executeCookieJarRedirects", "Hand-written redirect hijacker is forbidden; use native OkHttp"),
])
check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/PlatformURLStreamHandlerFactory.kt", [
    (r"sun\.net\.www\.protocol", "Must use ObsoleteUrlFactory instead of sun.net.www.protocol reflection"),
])
check_present("LegadoJvmEngine/src/engine/java/com/leaflow/legado/bridge/ResponseCharsetDecoder.java", [
    (r"EncodingDetect\.INSTANCE\.getHtmlEncode", "ResponseCharsetDecoder must delegate to EncodingDetect/ICU4J"),
])
check_absent("LegadoJvmEngine/src/engine/java/com/leaflow/legado/bridge/ResponseCharsetDecoder.java", [
    (r"pickBestStrictCharset|windows-1252", "Hand-written charset scoring/windows-1252 fallback is forbidden"),
])

# 4. Swift Single-Owner Storage, Official PSL, Pure Local Books, and Clean UI Invariants
check_present("Leaflow/ReadMain/Core/Storage/SQLiteDatabase.swift", [
    (r"PRAGMA journal_mode = WAL", "SQLiteDatabase must enable SQLite WAL mode"),
    (r"PRAGMA foreign_keys = ON", "SQLiteDatabase must enable foreign keys"),
    (r"PRAGMA quick_check\(1\)", "SQLiteDatabase must run integrity quick_check with corruption quarantine"),
    (r"ROLLBACK;", "SQLiteDatabase transactions must rollback on error"),
    (r"sqlite3_column_bytes", "SQLiteDatabase must read exact UTF-8 byte lengths to avoid NUL truncation"),
])
check_present("Leaflow/ReadMain/Core/Storage/AppDatabase.swift", [
    (r"LeaflowApp\.sqlite", "AppDatabase must persist business data in LeaflowApp.sqlite"),
    (r"CREATE TABLE IF NOT EXISTS book_sources", "AppDatabase must own book_sources table"),
    (r"CREATE TABLE IF NOT EXISTS books", "AppDatabase must own books table"),
    (r"CREATE TABLE IF NOT EXISTS bookmarks", "AppDatabase must own bookmarks table"),
    (r"CREATE TABLE IF NOT EXISTS reading_records", "AppDatabase must own reading_records table"),
    (r"CREATE TABLE IF NOT EXISTS replace_rules", "AppDatabase must own replace_rules table"),
    (r"CREATE TABLE IF NOT EXISTS http_tts", "AppDatabase must own http_tts table"),
    (r"CREATE TABLE IF NOT EXISTS local_books", "AppDatabase must own local_books table"),
    (r"CREATE TABLE IF NOT EXISTS app_blobs", "AppDatabase must own app_blobs table"),
])
check_present("Leaflow/ReadMain/Core/Storage/ChapterCacheDatabase.swift", [
    (r"ChapterCache\.sqlite", "ChapterCacheDatabase must persist chapter caches in ChapterCache.sqlite"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/LegadoStateStore.swift", [
    (r"LegadoStateStore\.sqlite", "LegadoStateStore must persist in LegadoStateStore.sqlite"),
    (r"func exportKvSnapshotData\(", "LegadoStateStore must expose JSON snapshot export for BackupService"),
    (r"func importKvSnapshotData\(", "LegadoStateStore must expose JSON snapshot import for BackupService"),
    (r"getCookie\(domain: domain, includeSession: false\)", "store.op cookie.get must isolate persistent cookies from session cookies"),
    (r"prefixUpperBound\(", "LegadoStateStore must use B-tree range prefix deletes instead of substr() full scans"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/LegadoStateStore.swift", [
    (r"substr\(k,", "substr(k, ...) bypasses B-tree primary key index; use k >= ? AND k < ? range delete"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/LegadoPlatformIOHost.swift", [
    (r"chaptersByBookUrl = LRUCache<String, \[Chapter\]>", "LegadoHostEntityStore must bound cached chapters with LRUCache"),
])
check_absent("Leaflow/ReadMain/Models/BookSource.swift", [
    (r"\bvar stateKey\b", "Legacy '0_' BookSource.stateKey prefix must stay deleted"),
])
check_absent("Leaflow/ReadMain/Models/Book.swift", [
    (r"\bvar sourceStateKey\b|\bvar legacyId\b", "Legacy Book.sourceStateKey and Book.legacyId must stay deleted"),
])
for rel in (
    "Leaflow/ReadMain/Services/SourceService.swift",
    "Leaflow/ReadMain/Services/BookService.swift",
    "Leaflow/ReadMain/Services/BookmarkService.swift",
    "Leaflow/ReadMain/Services/ReadingStatisticsService.swift",
    "Leaflow/ReadMain/Services/ReplaceRuleService.swift",
):
    check_absent(rel, [
        (r"BackgroundWork\.fireAndForget", f"{rel} must persist via AppDatabase SQLite transactions instead of unordered fireAndForget JSON overwrites"),
    ])
check_absent("Leaflow/ReadMain/Services/ReadAloud/HttpTtsSourceRepository.swift", [
    (r'"HttpTtsSources"', "HttpTtsSourceRepository must persist in AppDatabase.http_tts instead of UserDefaults"),
])
check_absent("Leaflow/ReadMain/Services/CustomFontService.swift", [
    (r'"importedCustomFonts"', "CustomFontService must persist in AppDatabase.app_blobs instead of UserDefaults"),
])
check_absent("Leaflow/ReadMain/Services/BackupDestination.swift", [
    (r'"BackupWebDAVConfigs"', "BackupDestinationStore must persist WebDAV configs in AppDatabase.app_blobs instead of UserDefaults"),
])
check_present("Leaflow/ReadMain/Services/BackupService.swift", [
    (r"LegadoStateStore\.shared\.exportKvSnapshotData", "BackupService must export KV snapshot from LegadoStateStore"),
    (r"LegadoStateStore\.shared\.importKvSnapshotData", "BackupService must import KV snapshot into LegadoStateStore"),
])
check_absent("Leaflow/ReadMain/Services/BackupService.swift", [
    (r"import LegadoCoreEngine", "BackupService must not import LegadoCoreEngine directly"),
    (r'"kv_cache\.json"', "BackupService must never read/write deprecated LegadoJvmState/kv_cache.json directly"),
])
check_present("Leaflow/ReadMain/Core/LegadoImgTagParser.swift", [
    (r"extractRenderComments", "LegadoImgTagParser must derive interactive bubbles at render time"),
    (r"rehydrateLegacyCachedContent", "LegadoImgTagParser must support lossless legacy ZWSP cache rehydration"),
])
check_present("Leaflow/ReadMain/Services/CookiePersistenceService.swift", [
    (r"public_suffix_list", "CookiePersistenceService must load bundled official Mozilla public_suffix_list.dat"),
])
check_absent("Leaflow/ReadMain/Services/CookiePersistenceService.swift", [
    (r"normalized\.hasSuffix\(\"\\.\" \+ d\)", "Naive cookie domain suffix matching is forbidden"),
    (r"func kvLoadAllJson\b", "Duplicate Swift Cookies.json KV mirror must stay deleted"),
    (r"\bmultiLabelPublicSuffixes\b", "Hardcoded partial suffix table is forbidden; use bundled public_suffix_list.dat"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/LegadoWebBookClient.swift", [
    (r"func encodeBookJSON\b|func decodeBook\b", "Manual [String: Any] Book dictionary translation is forbidden; use typed Codable LegadoBookWire"),
    (r"func matchJavaRegex\b|func decodeHtmlEntities\b|func formatBookField\b", "Dead/misplaced utility wrappers must not bloat LegadoWebBookClient"),
    (r"func invokeWebJsBridgeRaw\b", "Dead invokeWebJsBridgeRaw wrapper must stay deleted"),
])

legacy_swift_patterns = [
    (r"\bLegadoCoreBridge\b", "Legacy J2ObjC LegadoCoreBridge is forbidden"),
    (r"\bLegadoWebBookBridge\b", "Legacy J2ObjC LegadoWebBookBridge is forbidden"),
    (r"\bLegadoBookVariableCache\b", "Legacy Swift LegadoBookVariableCache is forbidden"),
    (r"\bLegadoSwiftHostDelegate\b", "Legacy 27-method LegadoSwiftHostDelegate is forbidden"),
    (r"\bExploreInfoMapStore\b", "Parallel Swift ExploreInfoMapStore is forbidden"),
    (r"\bJvmBookDTO\b", "Lossy JvmBookDTO is forbidden"),
    (r"\bsyncDbSnapshot\b", "Full-library db.syncSnapshot mirror is forbidden"),
    (r"PlatformHTTP\.transport|\bprotocol HttpTransport\b", "Dead PlatformHTTP.transport shim is permanently deleted"),
    (r"\bLegadoCoreGraphicsCodec\b|\bgraphicsCodec\b", "Route B2: graphicsCodec Swift bridge is permanently deleted"),
    (r"\bflushStateIfBooted\b", "Diskless JVM: dead flushStateIfBooted is permanently deleted"),
    (r"X-Legado-WebView-Cookies", "Fake X-Legado-WebView-Cookies header tunneling is permanently forbidden; use LegadoPlatformResponse.cookieHeader"),
    (r"\bLegadoDomainEventBus\b", "Unused 0-subscriber LegadoDomainEventBus must stay deleted"),
]
for dirpath, _, filenames in os.walk(os.path.join(ROOT, "Leaflow")):
    for fn in filenames:
        if fn.endswith(".swift"):
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
            check_absent(rel, legacy_swift_patterns)

# Local Books & App WebDAV belong 100% to native Swift — ZERO JVM coupling
pure_swift_non_jvm_files = [
    "Leaflow/ReadMain/Services/LocalBookService.swift",
    "Leaflow/ReadMain/Services/LocalBookCoverCache.swift",
    "Leaflow/ReadMain/Services/SimpleEpubParser.swift",
    "Leaflow/ReadMain/Services/PDFPageImageSource.swift",
    "Leaflow/ReadMain/Views/Reader/ChapterRuleView.swift",
    "Leaflow/ReadMain/Views/Reader/LocalReaderViewModel.swift",
    "Leaflow/ReadMain/Views/Bookshelf/LocalBookImportView.swift",
    "Leaflow/ReadMain/Services/WebDAVClient.swift",
    "Leaflow/ReadMain/Services/CloudSyncController.swift",
    "Leaflow/ReadMain/Services/AutoBackupCoordinator.swift",
    "Leaflow/ReadMain/Services/BackupService.swift",
    "Leaflow/ReadMain/Services/ZipUtility.swift",
]
for rel in pure_swift_non_jvm_files:
    check_absent(rel, [
        (r"LegadoWebBookClient|LegadoEngine|LegadoIO|LegadoCoreEngine|LegadoPlatform", f"{rel} belongs to pure native Swift (Local Books / WebDAV) and must have ZERO JVM coupling"),
    ])
check_absent("Leaflow/ReadMain/Services/SimpleEpubParser.swift", [
    (r"import Kanna", "SimpleEpubParser must be pure native Swift (ZIPFoundation + XMLParser)"),
])

# No synchronous MainActor JNI calls in hot reader/replace-rule/verification paths
check_absent("Leaflow/ReadMain/Core/SourceParser/SourceVerificationCoordinator.swift", [
    (r"LegadoWebBookClient\.executeUrl\(", "Captcha refresh must use zero-Base64 binary fetchResourceBinary instead of executeUrl"),
    (r"func resolveVerificationUrl\b", "Dead resolveVerificationUrl helper must stay deleted"),
])
check_absent("Leaflow/ReadMain/Views/Reader/ReaderViewModel+Pagination.swift", [
    (r"replaceService\.applyRules\(", "Pagination must resolve display titles asynchronously off MainThread"),
])
check_absent("Leaflow/ReadMain/Views/Reader/WebViewVerticalScroll/ReaderViewModel+WebViewVerticalScroll.swift", [
    (r"replaceService\.applyRules\(", "Vertical scroll must never synchronously invoke JVM applyRules on MainActor"),
])
check_absent("Leaflow/ReadMain/Views/Settings/ReplaceRuleEditView.swift", [
    (r"LegadoWebBookClient\.validateJavaRegex\(|replaceService\.testRule\(", "ReplaceRuleEditView must run JVM regex validation & testing asynchronously off MainThread"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/LegadoPlatformIOHost.swift", [
    (r"SourceBrowserRequestResolver\.resolve\(", "presentUiPrompt(browser) must use JVM pre-resolved request and never re-enter JVM resolveUrl"),
])

check_absent("Leaflow/ReadMain/Services/AudioCacheService.swift", [
    (r"LegadoWebBookClient\.executeUrl\(", "AudioCacheService must use binary fetchResourceBinary instead of JSON executeUrl"),
])
check_absent("Leaflow/ReadMain/Services/ReadAloud/HttpTtsSynthesizer.swift", [
    (r"URLSessionHttpTtsTransport", "Dead URLSessionHttpTtsTransport must stay deleted"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/BackstageWebView.swift", [
    (r"LegadoIO\.runReentrant", "BackstageWebView window.prompt must use LegadoIO.runReentrant"),
    (r"WeakScriptMessageHandler", "BackstageWebView must break WKUserContentController retain cycle"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/BackstageWebView.swift", [
    (r"makeWebJsExtensionsBridgeScript", "Must inject WebJsExtensions.JS_INJECTION instead of hand-written Swift proxy"),
])
check_absent("Leaflow/ReadMain/Views/Shared/BrowserPageView.swift", [
    (r"BrowserPageLoginHeaderStore", "Parallel UserDefaults cookie store bypass is forbidden"),
    (r"websiteDataStore\s*=\s*\.nonPersistent\(\)", "BrowserPageView must use per-source WebViewDataStoreRegistry"),
    (r"websiteDataStore\s*=\s*\.default\(\)", "BrowserPageView must use per-source WebViewDataStoreRegistry"),
    (r"DispatchGroup\(\)", "BrowserPageView must use async WKHTTPCookieStore instead of manual DispatchGroup"),
])
check_absent("Leaflow/ReadMain/Views/Shared/PlatformWebView.swift", [
    (r"websiteDataStore\s*=\s*\.nonPersistent\(\)", "PlatformWebView must use per-source WebViewDataStoreRegistry"),
    (r"websiteDataStore\s*=\s*\.default\(\)", "PlatformWebView must use per-source WebViewDataStoreRegistry"),
])
check_absent("Leaflow/ReadMain/Views/Shared/InteractiveBrowserWebView.swift", [
    (r"websiteDataStore\s*=\s*\.nonPersistent\(\)", "InteractiveBrowserWebView must use per-source WebViewDataStoreRegistry"),
    (r"websiteDataStore\s*=\s*\.default\(\)", "InteractiveBrowserWebView must use per-source WebViewDataStoreRegistry"),
    (r"await\s+LegadoIO\.run\s*\{", "InteractiveBrowserWebView prompt bridge must use LegadoIO.runReentrant"),
])
check_absent("Leaflow/ReadMain/Views/Shared/SourceVerificationPresenter.swift", [
    (r"await\s+LegadoIO\.run\s*[\(\{]", "SourceVerificationPresenter re-entrant fetches must use LegadoIO.runReentrant"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/LegadoPlatformIOHost.swift", [
    (r"UITraitCollection\.current", "Must not read UIKit UITraitCollection.current from background JVM IO threads"),
    (r"decompressBytesAction", "Broken Swift COMPRESSION_LZMA fake bridge must stay deleted"),
    (r"JSBridge_searchBook|JSBridge_addBook", "Unobserved ghost JSBridge notifications must not be emitted"),
    (r"func transformText\(", "Dead no-op transformText must stay deleted"),
    (r"func httpRequest\(", "Platform httpRequest fallback must stay deleted"),
])
check_absent("Leaflow/ReadMain/Views/Source/SourceLoginView.swift", [
    (r"private func resolveLoginUrl\(", "SourceLoginView must not synchronously invoke resolveUrl inside SwiftUI body"),
    (r"private func buildHeaderMap\(", "SourceLoginView must not synchronously invoke resolveUrl inside SwiftUI body"),
    (r"resolveServerHosts|parseLoginHeaderMap|formValuesAfterButtonActionSuccess", "Login business logic must live in JVM source.login"),
])
check_absent("Leaflow/ReadMain/Views/Settings/TtsSourceManageView.swift", [
    (r"struct TtsSourceConfigSheet", "Duplicate TTS login UI is forbidden; reuse unified SourceLoginView(httpTts:)"),
])

# 5. Forbidden files & directories (permanently deleted glue, Graphics drawing stack, old 4-layer roots, RSS/LocalBook/Glide/Room stubs)
forbidden_paths = [
    # Old 4-layer roots & deleted compat/facade directories
    "LegadoJvmEngine/src/upstream",
    "LegadoJvmEngine/src/android-shim",
    "LegadoJvmEngine/src/platform-spi",
    "LegadoJvmEngine/src/engine-api",
    "LegadoJvmEngine/src/compat",
    "LegadoJvmEngine/src/facade",
    # Route B2 permanently deleted android.graphics drawing stack & hand-written androidx shims
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Bitmap.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/BitmapFactory.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/BitmapRegionDecoder.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Canvas.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Matrix.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Paint.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Path.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/PorterDuff.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/PorterDuffXfermode.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Rect.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/RectF.java",
    "LegadoJvmEngine/src/android-runtime/java/android/graphics/Xfermode.java",
    "LegadoJvmEngine/src/android-runtime/java/android/os/SystemClock.java",
    "LegadoJvmEngine/src/android-runtime/java/android/util/Patterns.java",
    "LegadoJvmEngine/src/android-runtime/java/androidx/annotation/Keep.java",
    "LegadoJvmEngine/src/android-runtime/java/androidx/annotation/NonNull.java",
    "LegadoJvmEngine/src/android-runtime/java/androidx/annotation/Nullable.java",
    "LegadoJvmEngine/src/android-runtime/kotlin/androidx/annotation/AndroidxAnnotations.kt",
    "LegadoJvmEngine/src/android-runtime/kotlin/androidx/collection/LruCache.kt",
    "LegadoJvmEngine/src/android-runtime/java/android/net/Uri.java",
    "LegadoJvmEngine/src/android-runtime/java/android/util/Base64.java",
    "LegadoJvmEngine/src/android-runtime/java/android/util/Pair.java",
    "LegadoJvmEngine/src/android-runtime/java/android/webkit/URLUtil.java",
    "LegadoJvmEngine/src/android-runtime/kotlin/android/webkit/MimeTypeMapCompat.kt",
    "Leaflow/ReadMain/Core/SourceParser/LegadoCoreGraphicsCodec.swift",
    # Deleted JVM glue & stubs
    "LegadoJvmEngine/objc/LegadoSqliteJni.mm",
    "LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/LegadoMediaAndRuleUtils.kt",
    "LegadoJvmEngine/src/engine/kotlin/io/legado/app/data/AppDatabaseCompat.kt",
    "LegadoJvmEngine/src/engine/kotlin/io/legado/app/model/localBook/LocalBookCompat.kt",
    "LegadoJvmEngine/src/android-runtime/java/android/os/ParcelFileDescriptor.java",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/ui/rss",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/glide",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/source/RssSourceExtensions.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/RssSource.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/RssArticle.kt",
    "LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/data/entities/RssStar.kt",
    "LegadoJvmEngine/src/test/kotlin/com/leaflow/legado/jvm/RealBookSourceAuditTest.kt",
    "LegadoJvmEngine/src/main/resources/dtd",
    "LegadoJvmEngine/src/main/resources/assets/epub",
    # Deleted Swift glue & duplicate files
    "Leaflow/ReadMain/Core/BackgroundWork.swift",
    "Leaflow/ReadMain/Core/SourceParser/DnsOverrideProxy.swift",
    "Leaflow/ReadMain/Core/SourceParser/JsCacheManager.swift",
    "Leaflow/ReadMain/Services/ReadAloud/HttpTtsWebSocket.swift",
    "Leaflow/ReadMain/Services/ReadAloud/HttpTtsLoginConfigurationEvaluator.swift",
    "Leaflow/ReadMain/Services/ServiceProtocols.swift",
    "Leaflow/ReadMain/Core/SourceParser/PlatformWebViewBridge.swift",
    "Leaflow/ReadMain/Services/LoginService.swift",
    "Leaflow/ReadMain/Core/SourceParser/LocalSourceParser.swift",
    "Leaflow/ReadMain/Views/Shared/LoginWebView.swift",
    "Leaflow/ReadMain/Views/Reader/PayActionWebView.swift",
    "Leaflow/ReadMain/Core/SourceParser/HttpTransport.swift",
    "Leaflow/ReadMain/Core/StringCoding.swift",
    "Leaflow/ReadMain/Models/VariableStorable.swift",
    "Leaflow/ReadMain/Core/SourceParser/SourceParserMemoryDebug.swift",
    "Leaflow/ReadMain/Core/SourceParser/ChapterContentProcessor.swift",
    "Leaflow/ReadMain/Core/MangaImageParser.swift",
    "Leaflow/ReadMain/Core/SourceParser/LegadoDomainEventBus.swift",
    "Leaflow/ReadMain/Views/Source/SourceFullTestView.swift",
    "Leaflow/ReadMain/Views/Source/BatchTestView.swift",
    "Leaflow/ReadMain/Views/Search/SearchEngine.swift",
    "Leaflow/ReadMain/Views/Search/SourceSpeedTracker.swift",
    "LeaflowTests/Mocks/MockHttpTransport.swift",
    "LegadoCoreEngine",
]
for rel in forbidden_paths:
    if os.path.exists(os.path.join(ROOT, rel)):
        errors.append(f"[FORBIDDEN PATH] {rel} must stay deleted")

# 6. Zero-glue Source Debug / CheckSource & P0 Concurrency / Hot-Reload Invariants
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/SourceDebugService.kt", [
    (r"source\.removeInvalidGroups\(\)", "SourceDebugService must reuse upstream BookSource.removeInvalidGroups()"),
    (r"source\.addErrorComment\(", "SourceDebugService must reuse upstream BookSource.addErrorComment()"),
    (r"source\.getInvalidGroupNames\(\)", "SourceDebugService must reuse upstream BookSource.getInvalidGroupNames()"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/io/legado/app/model/ModelCompat.kt", [
    (r"RequestContext\.current\(\)\?\.debugSink", "Debug.log must route directly to per-request RequestContext.debugSink"),
])
for rel in (
    "Leaflow/ReadMain/Views/Source/SourceDebugViewModel.swift",
    "Leaflow/ReadMain/Views/Source/SourceDebugView.swift",
    "Leaflow/ReadMain/Views/Source/SourceCheckViewModel.swift",
    "Leaflow/ReadMain/Views/Source/SourceCheckView.swift",
):
    check_absent(rel, [
        (r"\bDebugCapture\b", "Source debug/check UI must stream via per-call onEvent closure without global DebugCapture"),
        (r"\bNotificationCenter\b", "Source debug/check UI must not use string NotificationCenter glue"),
        (r"batch_test_session\.json", "Legacy batch_test_session.json persistence is permanently deleted"),
        (r"LegadoWebBookClient\.(?:searchBook|getBookInfo|getChapterList|getChapterContent)\(", "Source debug/check must delegate 100% to source.debug instead of chaining WebBook calls in Swift"),
    ])

check_present("Leaflow/ReadMain/Core/SourceParser/JSRuntime/LegadoCoreEngineHost.swift", [
    (r"controlQueue\.async", "Runtime config & control updates must be dispatched asynchronously off MainThread"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/LegadoStateStore.swift", [
    (r'"evictCacheKeys"', "clearSourceState must batch exact-key cache evictions into a single control JNI call"),
])
check_present("Leaflow/ReadMain/Services/ReplaceRuleService.swift", [
    (r"LegadoIO\.run", "ReplaceRuleService async JVM execution must run on LegadoIO instead of Swift cooperative pool"),
    (r"func reloadFromDisk\(", "ReplaceRuleService must support backup restore hot-reload"),
])
check_absent("Leaflow/ReadMain/Services/ReplaceRuleService.swift", [
    (r"func applyRules\(", "Synchronous MainActor ReplaceRuleService.applyRules must stay deleted"),
    (r"func testRule\(", "Synchronous MainActor ReplaceRuleService.testRule must stay deleted"),
    (r"BackgroundWork\.run", "ReplaceRuleService must not invoke JVM via BackgroundWork.run"),
])
check_present("Leaflow/ReadMain/Services/BackupService.swift", [
    (r'"legado_cookies\.json"', "BackupService must export and restore cookies under .config/legado_cookies.json"),
    (r"reloadFromDiskAfterRestore", "BackupService must hot-reload SourceService & BookService after restore"),
])
for rel in (
    "Leaflow/ReadMain/Views/Settings/BackupView.swift",
    "Leaflow/ReadMain/Services/CloudSyncController.swift",
):
    check_absent(rel, [
        (r"\bexit\s*\(\s*0\s*\)", "Backup restore hot-reloads all services and must never call exit(0)"),
        (r"\bshowRestartAlert\b", "Restart alert must stay deleted after hot-reload implementation"),
    ])

check_absent("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/WebBookService.kt", [
    (r"mergeInfoMapNonDestructively|evalKindScript|spyHost", "WebBookService Explore bridge must stay zero-glue (JVM owns InfoMap directly without Swift infoMapJson merging or spyHost)"),
])
check_absent("Leaflow/ReadMain/Views/Explore/ExploreView.swift", [
    (r"normalizedLegadoTemplateDelimiters|normalizedURLRule", "Explore URL delimiter normalization belongs in JVM WebBookService, not Swift"),
    (r'exploreUrl\.contains\("::"\)', "Explore source eligibility must match upstream Legado without Swift exploreUrl syntax heuristics"),
])
check_absent("Leaflow/ReadMain/Views/Explore/ExploreFilterEngine.swift", [
    (r"LegadoStateStore|storeCurrentExploreInfo|loadPersistedSelectionsIfNeeded", "JVM InfoMap is the single persisted writer; Swift ExploreFilterEngine must never read/write LegadoStateStore directly"),
    (r"evalExploreScript|pendingFilterRefresh", "Explore actions must use zero-glue LegadoWebBookClient.runExploreAction without mutable pendingFilterRefresh flag"),
])
check_absent("Leaflow/ReadMain/Views/Explore/ExploreSourceDetailView.swift", [
    (r"BackgroundWork\.fireAndForgetAsync|_runAtomicExploreRhinoScript|normalizedURLRule|infoValues|ExploreInfoMapSnapshot|skipReloadIfSame", "ExploreSourceDetailView must use cancellable LegadoIO.run and never round-trip infoMap/URL normalization or dead snapshot wrappers"),
])
check_absent("Leaflow/ReadMain/Views/Explore/ExploreSourceFeedView.swift", [
    (r"normalizedURLRule|loadPersistedSelectionsIfNeeded|infoValues", "ExploreSourceFeedView must stay pure UI without Swift URL normalization or infoMap round-tripping"),
])

check_absent("Leaflow/ReadMain/Services/ReadAloud/HttpTtsRuntimeStore.swift", [
    (r"UserDefaults|syncToJvmIfIsolated", "HttpTtsRuntimeStore must be backed exclusively by LegadoStateStore without UserDefaults dual branching"),
])
check_absent("Leaflow/ReadMain/Models/BookSource.swift", [
    (r"\bfun readState\(|\bfun writeState\(", "BookSource must use typed sourceVariable helpers instead of string-prefix state dispatch"),
])

# 10. Permanent Threading & Concurrency Architecture Gates (5-Domain Zero-Glue Architecture)
for dirpath, _, filenames in os.walk(os.path.join(ROOT, "Leaflow", "ReadMain")):
    for fn in filenames:
        if not fn.endswith(".swift"):
            continue
        rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
        patterns = [
            (r"DispatchQueue\.main\.sync\b", "DispatchQueue.main.sync is permanently forbidden across Leaflow (AB-BA deadlock hazard)"),
        ]
        if not rel.startswith("Leaflow/ReadMain/Services/MCP/"):
            patterns.extend([
                (r"\bBackgroundWork\.", "BackgroundWork glue layer is permanently deleted; use native @concurrent or BlockingIOExecutor.run"),
                (r"DispatchQueue\.global\(", "Unbounded DispatchQueue.global is forbidden; use native @concurrent, BlockingIOExecutor, or SQLiteDatabase.enqueueWrite"),
            ])
        check_absent(rel, patterns)

check_absent("Leaflow/LeaflowApp.swift", [
    (r"\bBackgroundWork\.", "BackgroundWork glue layer is permanently deleted"),
    (r"DispatchQueue\.global\(", "Unbounded DispatchQueue.global is forbidden in LeaflowApp"),
    (r"DispatchQueue\.main\.sync\b", "DispatchQueue.main.sync is permanently forbidden"),
])

check_present("Leaflow/ReadMain/Core/Concurrency/BlockingIOExecutor.swift", [
    (r":\s*TaskExecutor\b", "BlockingIOExecutor must conform to Swift SE-0417 TaskExecutor"),
    (r"withTaskExecutorPreference", "BlockingIOExecutor must bind task execution via withTaskExecutorPreference"),
    (r"@concurrent", "BlockingIOExecutor must use Swift 6.3 @concurrent single-hop scheduling"),
])
check_present("Leaflow/ReadMain/Core/Concurrency/AsyncSerialQueue.swift", [
    (r"final class AsyncSerialQueue", "AsyncSerialQueue must exist for ordered FIFO async execution"),
    (r"withTaskCancellationHandler", "AsyncSerialQueue.drain must support caller task cancellation"),
])
check_present("Leaflow/ReadMain/Core/Concurrency/BackgroundTaskLease.swift", [
    (r"final class BackgroundTaskLease", "BackgroundTaskLease must exist to guard background SQLite checkpoints and backups"),
    (r"UIApplication\.shared\.endBackgroundTask", "BackgroundTaskLease must synchronously end UIBackgroundTaskIdentifier on expiration"),
])
check_present("Leaflow/ReadMain/Core/Concurrency/AppLifecycleCoordinator.swift", [
    (r"func runBeforeBackgroundHooks\(", "AppLifecycleCoordinator must run pre-background hooks deterministically before SQLite flush"),
])
check_present("Leaflow/ReadMain/Core/LRUCache.swift", [
    (r"weak var prev:", "LRUCache.Node.prev must be weak to prevent doubly-linked retain cycles on clear()"),
])
check_present("Leaflow/ReadMain/Core/Storage/SQLiteDatabase.swift", [
    (r"SQLITE_OPEN_READONLY", "SQLiteDatabase must maintain a dedicated read-only WAL connection for lock-free concurrent reads"),
    (r"writeTransactionOwner", "SQLiteDatabase must route read-your-own-writes strictly by active transaction owner thread"),
    (r"func performWriteSync<", "SQLiteDatabase must route all write operations through single-lane FIFO writeQueue"),
    (r"inUseReadSQL", "SQLiteDatabase must guard statement cache against recursive reentrancy"),
])
check_present("Leaflow/ReadMain/Core/ChapterTitleHTMLRenderer.swift", [
    (r"webViewWebContentProcessDidTerminate", "ChapterTitleHTMLRenderer must recover from WKWebView WebContent process termination"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/JSRuntime/LegadoCoreEngineHost.swift", [
    (r"static func ensureBooted\(\) async", "JVM bootstrap must expose non-blocking async ensureBooted()"),
    (r"interactiveOperationQueue", "LegadoIO must bound interactive JVM worker threads via fixed-budget interactiveOperationQueue"),
    (r"batchOperationQueue", "LegadoIO must isolate batch JVM worker threads via fixed-budget batchOperationQueue"),
    (r"mediaOperationQueue", "LegadoIO must isolate media JVM worker threads via fixed-budget mediaOperationQueue"),
    (r"static func runBatch<", "LegadoIO must expose runBatch with per-lane single-flight isolation"),
    (r"static func runMedia<", "LegadoIO must expose runMedia throttled during active batch workloads"),
    (r"controlQueue\.async", "JVM cancelTask/trimMemory/config updates must dispatch on controlQueue"),
    (r"activeTaskRefCounts", "LegadoIOCancellation must ref-count inherited rootTaskId across reentrant calls"),
])
check_absent("Leaflow/ReadMain/Core/SourceParser/JSRuntime/LegadoCoreEngineHost.swift", [
    (r"\bcancelledThreads\b", "Thread-level cancelledThreads set is forbidden (use taskId-scoped cancellation to avoid GCD worker poisoning)"),
    (r"sema\.wait\(\)", "Blocking main-thread semaphore wait during JVM bootstrap is permanently forbidden"),
])
check_absent("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/source/SourceVerificationHelp.kt", [
    (r"@Synchronized\s*\n\s*fun getVerificationResult", "Uninterruptible @Synchronized on getVerificationResult is forbidden (use cancellable ReentrantLock)"),
])
check_present("Leaflow/ReadMain/Views/Reader/ChapterStateStore.swift", [
    (r"isolated deinit", "ChapterStateStore must use isolated deinit instead of nonisolated MainActor.assumeIsolated"),
])
check_present("Leaflow/ReadMain/Views/Reader/LocalReaderViewModel.swift", [
    (r"isolated deinit", "LocalReaderViewModel must use isolated deinit instead of nonisolated MainActor.assumeIsolated"),
])
check_present("Leaflow/LeaflowApp.swift", [
    (r"BackgroundTaskLease\.begin", "LeaflowApp background SQLite maintenance must be guarded by BackgroundTaskLease"),
    (r"AppLifecycleCoordinator\.shared\.runBeforeBackgroundHooks\(\)", "LeaflowApp must flush reader hooks before SQLite checkpoint"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/BackstageWebView.swift", [
    (r"interactiveGate", "WebViewGate must isolate interactive WebViews via interactiveGate"),
    (r"batchGate", "WebViewGate must serialize batch WebViews via batchGate"),
    (r"reentrantGate", "WebViewGate must isolate reentrant <webjs> webViewAwait calls from outer gates"),
    (r"createEphemeralBatchWebView", "Batch BackstageWebView must use ephemeral nonPersistent WKWebView instances"),
    (r"parentTaskId:", "BackstageWebView must propagate caller rootTaskId into LegadoIO.runReentrant"),
    (r"keyById\.removeValue", "WebViewPool.drain must only evict idle WebViews from keyById"),
])

# 11. Upstream 1:1 Multi-Source Concurrency Reuse & Bounded Concurrency Architecture
check_present("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/webBook/SearchModel.kt", [
    (r"class SearchModel\b", "Upstream SearchModel.kt must live in legado-core"),
    (r"limitedParallelism\(", "SearchModel.kt must reuse bounded Dispatchers.IO.limitedParallelism instead of per-search Executors"),
])
check_absent("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/model/webBook/SearchModel.kt", [
    (r"Executors\.newFixedThreadPool\(", "Per-search unbounded Executors.newFixedThreadPool is forbidden in SearchModel.kt"),
])
check_present("LegadoJvmEngine/objc/LegadoEngine.mm", [
    (r"-Dkotlinx\.coroutines\.io\.parallelism=", "Embedded JVM must bound kotlinx.coroutines.io.parallelism via JVM flag"),
])
check_present("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/HttpHelper.kt", [
    (r"val okHttpClientBatch\b", "HttpHelper must provide a physically isolated okHttpClientBatch with its own Dispatcher"),
    (r"createBoundedOkHttpDispatcher", "HttpHelper must bound OkHttp Dispatcher executors instead of unbounded SynchronousQueue"),
])
check_present("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/http/OkHttpUtils.kt", [
    (r"MAX_TEXT_RESPONSE_BYTES", "OkHttpUtils ResponseBody.text() must enforce a hard byte ceiling to prevent Zero VM OOM"),
])
check_present("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/CacheManager.kt", [
    (r"1024 \* 1024 \* 12", "CacheManager memoryLruCache must be capped at 12 MB for 256 MB Zero VM heap"),
])
check_absent("LegadoJvmEngine/src/legado-core/kotlin/io/legado/app/help/CacheManager.kt", [
    (r"1024 \* 1024 \* 50", "CacheManager memoryLruCache must not retain Android 50 MB default"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/io/legado/app/help/http/BackstageWebView.kt", [
    (r"batchWebViewSemaphore", "BackstageWebView must throttle batch WebView JNI calls with suspending Semaphore(1) on JVM side"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/BatchFrameEmitter.kt", [
    (r"class BatchFrameEmitter\b", "BatchFrameEmitter must coalesce high-frequency batch JVM->Swift frames"),
])
check_present("Leaflow/ReadMain/Core/SourceParser/WebViewDataStoreRegistry.swift", [
    (r"maxCachedStores", "WebViewDataStoreRegistry must bound in-memory storeCache via LRU"),
    (r"static func trimMemoryCache\(\)", "WebViewDataStoreRegistry must expose trimMemoryCache() for memory warnings"),
])
check_present("Leaflow/ReadMain/Services/SourceService.swift", [
    (r"func persistCheckResultsQuietly\(", "SourceService must provide quiet SQLite checkpointing during active batch source checks"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/BatchSearchService.kt", [
    (r"SearchModel\(", "BatchSearchService must instantiate upstream SearchModel"),
    (r"\.mapParallel\(", "BatchSearchService changeSource must reuse upstream Flow.mapParallel"),
    (r"\.mapParallelSafe\(", "BatchSearchService changeCover must reuse upstream Flow.mapParallelSafe"),
])
check_present("LegadoJvmEngine/src/engine/kotlin/com/leaflow/legado/jvm/bridge/SourceDebugService.kt", [
    (r"\.onEachParallel\(", "SourceDebugService checkBatch must reuse upstream Flow.onEachParallel"),
])
for rel in (
    "Leaflow/ReadMain/Views/Search/SearchViewModel.swift",
    "Leaflow/ReadMain/Views/Reader/ChangeSourceView.swift",
    "Leaflow/ReadMain/Views/Bookshelf/ChangeCoverView.swift",
    "Leaflow/ReadMain/Views/Source/SourceCheckViewModel.swift",
):
    check_present(rel, [
        (r"MainActorCoalescer", f"{rel} must coalesce batch UI frames via MainActorCoalescer"),
        (r"LegadoIO\.runBatch\(", f"{rel} must execute batch work on LegadoIO.runBatch"),
    ])
    check_absent(rel, [
        (r"withTaskGroup\(", f"{rel} must stay a pure UI shell; multi-source concurrency belongs in JVM upstream SearchModel/FlowExtensions"),
        (r"func supportsPagination\(", f"{rel} must not duplicate upstream SearchModel pagination detection in Swift"),
        (r"\bSearchEngine\b|\bSourceSpeedTracker\b", f"{rel} must not reference deleted Swift SearchEngine or SourceSpeedTracker"),
    ])

if errors:
    print(f"ARCHITECTURE BOUNDARY CHECK FAILED ({len(errors)} violation(s)):")
    for err in errors:
        print("  -", err)
    sys.exit(1)

print("OK: All Clean Architecture v3 (Route B2) architectural boundary gates passed.")
