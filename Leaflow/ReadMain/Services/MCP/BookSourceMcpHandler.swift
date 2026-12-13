import Foundation

/// Serializes `DebugCapture.shared` toggling across concurrent MCP test tool calls
/// so each call receives its own `java.log` and `lastRawResponse` cleanly.
private actor McpDebugCaptureGate {
    static let shared = McpDebugCaptureGate()

    func run<T: Sendable>(
        timeout: TimeInterval,
        _ work: @escaping @Sendable () throws -> T
    ) async -> (result: Result<T, Error>, rawResponse: String?, jsLogs: [String]) {
        let wasEnabled = DebugCapture.shared.isEnabled
        if !wasEnabled {
            DebugCapture.shared.setEnabled(true)
        }
        _ = DebugCapture.shared.consumeLastRawResponse()
        _ = DebugCapture.shared.consumeJsConsoleLogs()
        defer {
            if !wasEnabled {
                DebugCapture.shared.setEnabled(false)
            }
        }
        do {
            let value = try await LegadoIO.run(timeout: timeout, work)
            let raw = DebugCapture.shared.consumeLastRawResponse()
            let logs = DebugCapture.shared.consumeJsConsoleLogs()
            return (.success(value), raw, logs)
        } catch {
            let raw = DebugCapture.shared.consumeLastRawResponse()
            let logs = DebugCapture.shared.consumeJsConsoleLogs()
            return (.failure(error), raw, logs)
        }
    }
}

/// Book-source MCP protocol router & tool executor.
/// Zero rule re-implementation: delegates 100% of parsing/JS/HTTP directly to `LegadoWebBookClient`,
/// `SourceService.shared`, and `LegadoStateStore.shared`.
nonisolated final class BookSourceMcpHandler: Sendable {
    private final class BundleToken {}

    struct HelpDocInfo: Sendable {
        let id: String
        let title: String
        let description: String
        var uri: String { "legado://help/\(id)" }
    }

    static let helpDocs: [HelpDocInfo] = [
        HelpDocInfo(id: "ruleHelp", title: "Legado 书源规则完整教程", description: "书源各字段说明、CSS/Jsoup/JsonPath/Regex 规则语法、URL 模板与参数选项"),
        HelpDocInfo(id: "jsHelp", title: "Legado JS 扩展文档", description: "java.* / source.* / cookie.* / cache.* / book.* 等全部 JS 运行时 API"),
        HelpDocInfo(id: "xpathHelp", title: "Legado XPath 语法说明", description: "JsoupXpath 选择器与函数参考"),
        HelpDocInfo(id: "regexHelp", title: "Legado 正则规则说明", description: "正则匹配、替换净化与捕获组语法"),
        HelpDocInfo(id: "debugHelp", title: "Legado 书源调试说明", description: "搜索、发现、详情、目录、正文各阶段调试符号说明"),
        HelpDocInfo(id: "ExtensionContentType", title: "扩展内容类型说明", description: "音频、漫画、文件等扩展书源类型说明")
    ]

    static let toolDescriptors: [McpToolDescriptor] = [
        McpToolDescriptor(
            name: "list_sources",
            description: "列出手机书源库中的书源摘要（名称、URL、分组、类型、启用状态），支持按关键词/分组/启用状态筛选。",
            inputSchema: McpSchema.object(properties: [
                "keyword": McpSchema.string("按书源名称、URL 或分组模糊搜索（可选）"),
                "group": McpSchema.string("按分组名筛选（可选）"),
                "enabled": McpSchema.boolean("按启用状态筛选（可选）"),
                "limit": McpSchema.integer("返回最大条数，默认 100")
            ])
        ),
        McpToolDescriptor(
            name: "get_source",
            description: "读取手机书源库中指定书源的完整 Legado JSON。",
            inputSchema: McpSchema.object(
                properties: ["bookSourceUrl": McpSchema.string("书源唯一 URL（bookSourceUrl）")],
                required: ["bookSourceUrl"]
            )
        ),
        McpToolDescriptor(
            name: "save_source",
            description: "新建或更新保存一个 Legado 书源到手机书源库（自动校验 JSON，保存后 App 内立即生效）。",
            inputSchema: McpSchema.object(
                properties: [
                    "sourceJson": McpSchema.string("完整的 Legado 书源 JSON 字符串（也可直接传 JSON 对象）")
                ],
                required: ["sourceJson"]
            )
        ),
        McpToolDescriptor(
            name: "manage_source",
            description: "对手机书源库中的书源执行删除、启用、禁用或修改分组。",
            inputSchema: McpSchema.object(
                properties: [
                    "bookSourceUrl": McpSchema.string("目标书源 URL"),
                    "action": McpSchema.string("操作类型", enumValues: ["delete", "enable", "disable", "set_group"]),
                    "group": McpSchema.string("新分组名（action 为 set_group 时使用，留空表示清除分组）")
                ],
                required: ["bookSourceUrl", "action"]
            )
        ),
        McpToolDescriptor(
            name: "fetch_page",
            description: "使用真机书源引擎的 AnalyzeUrl 抓取目标网页或 API 源码（支持书源 header、Cookie、编码、POST 及 webView: true）。",
            inputSchema: McpSchema.object(
                properties: [
                    "url": McpSchema.string("要抓取的 URL 或带 Legado 选项的 URL 规则"),
                    "sourceJson": McpSchema.string("可选草稿书源 JSON（用于继承 header/jsLib/Cookie）"),
                    "bookSourceUrl": McpSchema.string("可选手机已有书源 URL（与 sourceJson 二选一）"),
                    "maxLength": McpSchema.integer("返回正文最大字符数，默认 50000，传 0 表示不截断")
                ],
                required: ["url"]
            )
        ),
        McpToolDescriptor(
            name: "eval_js",
            description: "在手机真机 Rhino 沙箱中执行书源 JS（带 java/source/cookie/cache/book/chapter 上下文），返回输出与 java.log。",
            inputSchema: McpSchema.object(
                properties: [
                    "script": McpSchema.string("要执行的 JS 代码（可带或不带 @js:）"),
                    "sourceJson": McpSchema.string("可选草稿书源 JSON"),
                    "bookSourceUrl": McpSchema.string("可选手机已有书源 URL"),
                    "bookJson": McpSchema.string("可选测试书籍 JSON"),
                    "chapterJson": McpSchema.string("可选测试章节 JSON")
                ],
                required: ["script"]
            )
        ),
        McpToolDescriptor(
            name: "get_help_doc",
            description: "读取参考项目 Legado 官方书源规则/JS/XPath/正则帮助文档原文。",
            inputSchema: McpSchema.object(
                properties: [
                    "doc": McpSchema.string("文档名称", enumValues: helpDocs.map(\.id))
                ],
                required: ["doc"]
            )
        ),
        McpToolDescriptor(
            name: "test_search",
            description: "使用真机引擎测试书源搜索（book.search），返回搜索到的书籍列表、原始响应与 java.log。",
            inputSchema: McpSchema.object(
                properties: [
                    "sourceJson": McpSchema.string("草稿书源 JSON（与 bookSourceUrl 二选一）"),
                    "bookSourceUrl": McpSchema.string("手机已有书源 URL（与 sourceJson 二选一）"),
                    "keyword": McpSchema.string("搜索关键词"),
                    "page": McpSchema.integer("页码，默认 1"),
                    "maxResults": McpSchema.integer("最大返回条数，默认 10")
                ],
                required: ["keyword"]
            )
        ),
        McpToolDescriptor(
            name: "test_explore",
            description: "测试书源发现页：不传 exploreUrl 时解析发现分类列表；传入分类 URL 时抓取该分类书籍列表。",
            inputSchema: McpSchema.object(
                properties: [
                    "sourceJson": McpSchema.string("草稿书源 JSON（与 bookSourceUrl 二选一）"),
                    "bookSourceUrl": McpSchema.string("手机已有书源 URL（与 sourceJson 二选一）"),
                    "exploreUrl": McpSchema.string("可选具体发现分类 URL；留空则测试发现分类解析"),
                    "page": McpSchema.integer("页码，默认 1"),
                    "forceRefresh": McpSchema.boolean("解析分类时是否强制忽略缓存，默认 true")
                ]
            )
        ),
        McpToolDescriptor(
            name: "test_book",
            description: "测试单本书籍的详情（info）、目录（toc）、正文（content）或一键全链路（all）。",
            inputSchema: McpSchema.object(
                properties: [
                    "sourceJson": McpSchema.string("草稿书源 JSON（与 bookSourceUrl 二选一）"),
                    "bookSourceUrl": McpSchema.string("手机已有书源 URL（与 sourceJson 二选一）"),
                    "bookUrl": McpSchema.string("书籍详情页 URL"),
                    "step": McpSchema.string("执行步骤，默认 all", enumValues: ["info", "toc", "content", "all"]),
                    "chapterIndex": McpSchema.integer("测试正文时的章节序号（0-based），默认 0")
                ],
                required: ["bookUrl"]
            )
        ),
        McpToolDescriptor(
            name: "source_state",
            description: "查看或修改书源在手机上的运行态（sourceVariable、Cookie、登录头概览、清理发现缓存）。",
            inputSchema: McpSchema.object(
                properties: [
                    "bookSourceUrl": McpSchema.string("书源 URL"),
                    "op": McpSchema.string("状态操作", enumValues: ["get", "set_variable", "set_cookie", "clear_explore_cache"]),
                    "value": McpSchema.string("写入的值（set_variable / set_cookie 时使用，留空表示清除）")
                ],
                required: ["bookSourceUrl", "op"]
            )
        )
    ]

    static var resourceDescriptors: [McpResourceDescriptor] {
        helpDocs.map { doc in
            McpResourceDescriptor(
                uri: doc.uri,
                name: doc.title,
                description: doc.description,
                mimeType: "text/markdown"
            )
        }
    }

    private let onRequestLogged: (@Sendable (_ method: String, _ detail: String, _ ok: Bool, _ durationMs: Int) -> Void)?

    init(onRequestLogged: (@Sendable (_ method: String, _ detail: String, _ ok: Bool, _ durationMs: Int) -> Void)? = nil) {
        self.onRequestLogged = onRequestLogged
    }

    // MARK: - HTTP Dispatch

    func handleHttpRequest(_ request: McpHttpRequest) async -> McpHttpResponse {
        if request.method == "GET" && (request.path == "/health" || request.path == "/") {
            let count = await MainActor.run { SourceService.shared.bookSources.count }
            let payload: McpJsonValue = .object([
                "ok": .bool(true),
                "server": .string("leaflow-booksource-mcp"),
                "version": .string((Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String) ?? "1.0"),
                "sourceCount": .int(Int64(count)),
                "endpoint": .string("/mcp")
            ])
            return .jsonString(payload.prettyJSONString())
        }

        if request.method == "GET" && request.path == "/mcp" {
            return .empty(statusCode: 405, statusText: "Method Not Allowed")
        }

        if request.method == "DELETE" && request.path == "/mcp" {
            return .empty(statusCode: 204, statusText: "No Content")
        }

        guard request.method == "POST" && (request.path == "/mcp" || request.path == "/") else {
            return .jsonString(#"{"error":"Not Found. Use POST /mcp or GET /health"}"#, statusCode: 404, statusText: "Not Found")
        }

        let decoder = JSONDecoder()
        if let batch = try? decoder.decode([McpRpcRequest].self, from: request.body) {
            var responses: [McpRpcResponse] = []
            for req in batch {
                if let resp = await handleRpcRequest(req) {
                    responses.append(resp)
                }
            }
            if responses.isEmpty {
                return .empty(statusCode: 202, statusText: "Accepted")
            }
            let data = (try? JSONEncoder().encode(responses)) ?? Data("[]".utf8)
            return .json(data)
        }

        guard let rpcReq = try? decoder.decode(McpRpcRequest.self, from: request.body) else {
            let err = McpRpcResponse.failure(id: .null, code: -32700, message: "Parse error: invalid JSON-RPC 2.0 payload")
            let data = (try? JSONEncoder().encode(err)) ?? Data()
            return .json(data, statusCode: 400, statusText: "Bad Request")
        }

        guard let resp = await handleRpcRequest(rpcReq) else {
            return .empty(statusCode: 202, statusText: "Accepted")
        }
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.withoutEscapingSlashes]
        let data = (try? encoder.encode(resp)) ?? Data()
        return .json(data)
    }

    // MARK: - JSON-RPC 2.0 Dispatch

    func handleRpcRequest(_ req: McpRpcRequest) async -> McpRpcResponse? {
        let start = Date()
        // JSON-RPC notifications have no id and expect HTTP 202 with empty body
        guard let id = req.id else {
            onRequestLogged?(req.method, "notification", true, 0)
            return nil
        }

        let response: McpRpcResponse
        var logDetail = ""

        switch req.method {
        case "initialize":
            let requestedVersion = req.params?["protocolVersion"]?.stringValue ?? "2025-03-26"
            let result: McpJsonValue = .object([
                "protocolVersion": .string(requestedVersion),
                "capabilities": .object([
                    "tools": .object(["listChanged": .bool(false)]),
                    "resources": .object(["subscribe": .bool(false), "listChanged": .bool(false)])
                ]),
                "serverInfo": .object([
                    "name": .string("leaflow-booksource-mcp"),
                    "version": .string((Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String) ?? "1.0")
                ])
            ])
            response = .success(id: id, result: result)

        case "ping":
            response = .success(id: id, result: .object([:]))

        case "tools/list":
            response = .success(id: id, result: .object([
                "tools": .array(Self.toolDescriptors.map { $0.toJsonValue() })
            ]))

        case "resources/list":
            response = .success(id: id, result: .object([
                "resources": .array(Self.resourceDescriptors.map { $0.toJsonValue() })
            ]))

        case "resources/read":
            let uri = req.params?["uri"]?.stringValue ?? ""
            logDetail = uri
            let docId = uri.replacingOccurrences(of: "legado://help/", with: "")
            if let text = Self.loadHelpDoc(id: docId) {
                response = .success(id: id, result: .object([
                    "contents": .array([
                        .object([
                            "uri": .string(uri),
                            "mimeType": .string("text/markdown"),
                            "text": .string(text)
                        ])
                    ])
                ]))
            } else {
                response = .failure(id: id, code: -32602, message: "Resource not found: \(uri)")
            }

        case "tools/call":
            let toolName = req.params?["name"]?.stringValue ?? ""
            let args = req.params?["arguments"]?.objectValue ?? [:]
            logDetail = toolName
            let output = await executeTool(name: toolName, args: args)
            response = .success(id: id, result: output)

        default:
            response = .failure(id: id, code: -32601, message: "Method not found: \(req.method)")
        }

        let elapsedMs = Int(Date().timeIntervalSince(start) * 1000)
        let isError = response.error != nil || (response.result?["isError"]?.boolValue == true)
        onRequestLogged?(req.method, logDetail, !isError, elapsedMs)
        return response
    }

    // MARK: - Tool Implementations

    private func executeTool(name: String, args: [String: McpJsonValue]) async -> McpJsonValue {
        switch name {
        case "list_sources": return await toolListSources(args)
        case "get_source": return await toolGetSource(args)
        case "save_source": return await toolSaveSource(args)
        case "manage_source": return await toolManageSource(args)
        case "fetch_page": return await toolFetchPage(args)
        case "eval_js": return await toolEvalJs(args)
        case "get_help_doc": return toolGetHelpDoc(args)
        case "test_search": return await toolTestSearch(args)
        case "test_explore": return await toolTestExplore(args)
        case "test_book": return await toolTestBook(args)
        case "source_state": return await toolSourceState(args)
        default: return McpToolOutput.error("未知工具: \(name)")
        }
    }

    // 1. list_sources
    private func toolListSources(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        let keyword = args["keyword"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() ?? ""
        let groupFilter = args["group"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        let enabledFilter = args["enabled"]?.boolValue
        let limit = max(1, min(args["limit"]?.intValue ?? 100, 1000))

        let sources = await MainActor.run { SourceService.shared.bookSources }
        var matched: [BookSource] = []
        for s in sources {
            if let enabledFilter, (s.enabled ?? true) != enabledFilter { continue }
            if !groupFilter.isEmpty {
                let groups = (s.bookSourceGroup ?? "").split(separator: ",").map { $0.trimmingCharacters(in: .whitespaces) }
                if !groups.contains(groupFilter) { continue }
            }
            if !keyword.isEmpty {
                let hit = s.bookSourceName.lowercased().contains(keyword)
                    || s.bookSourceUrl.lowercased().contains(keyword)
                    || (s.bookSourceGroup?.lowercased().contains(keyword) ?? false)
                if !hit { continue }
            }
            matched.append(s)
        }

        let items: [McpJsonValue] = matched.prefix(limit).map { s in
            .object([
                "bookSourceUrl": .string(s.bookSourceUrl),
                "bookSourceName": .string(s.bookSourceName),
                "bookSourceGroup": s.bookSourceGroup.map(McpJsonValue.string) ?? .null,
                "bookSourceType": .int(Int64(s.bookSourceType ?? 0)),
                "enabled": .bool(s.enabled ?? true),
                "enabledExplore": .bool(s.enabledExplore ?? true),
                "hasSearch": .bool(!(s.searchUrl ?? "").isEmpty),
                "hasExplore": .bool(!(s.exploreUrl ?? "").isEmpty),
                "hasLogin": .bool(!(s.loginUrl ?? "").isEmpty)
            ])
        }

        return McpToolOutput.json(.object([
            "total": .int(Int64(sources.count)),
            "matched": .int(Int64(matched.count)),
            "returned": .int(Int64(items.count)),
            "sources": .array(items)
        ]))
    }

    // 2. get_source
    private func toolGetSource(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let url = args["bookSourceUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !url.isEmpty else {
            return McpToolOutput.error("缺少参数: bookSourceUrl")
        }
        guard let source = await MainActor.run(body: { SourceService.shared.getSource(byUrl: url) }) else {
            return McpToolOutput.error("未找到书源: \(url)")
        }
        do {
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]
            let data = try encoder.encode(source)
            return McpToolOutput.text(String(decoding: data, as: UTF8.self))
        } catch {
            return McpToolOutput.error("书源编码失败: \(error.localizedDescription)")
        }
    }

    // 3. save_source
    private func toolSaveSource(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let sourceVal = args["sourceJson"] else {
            return McpToolOutput.error("缺少参数: sourceJson")
        }
        let source: BookSource
        do {
            source = try decodeBookSource(from: sourceVal)
        } catch {
            return McpToolOutput.error("书源 JSON 解析失败: \(error.localizedDescription)")
        }
        guard !source.bookSourceUrl.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            return McpToolOutput.error("bookSourceUrl 不能为空")
        }
        guard !source.bookSourceName.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            return McpToolOutput.error("bookSourceName 不能为空")
        }

        let (existed, ok) = await MainActor.run { () -> (Bool, Bool) in
            if SourceService.shared.getSource(byUrl: source.bookSourceUrl) != nil {
                return (true, SourceService.shared.updateSource(source))
            } else {
                return (false, SourceService.shared.addSource(source))
            }
        }
        guard ok else {
            return McpToolOutput.error("保存书源失败: \(source.bookSourceUrl)")
        }
        // Clear stale explore cache for updated source so App reflects edits immediately
        let srcUrl = source.bookSourceUrl
        let rawExplore = source.exploreUrl
        LegadoIO.dispatch { LegadoWebBookClient.clearExploreKindsCache(sourceUrl: srcUrl, exploreUrl: rawExplore) }

        return McpToolOutput.json(.object([
            "ok": .bool(true),
            "operation": .string(existed ? "updated" : "created"),
            "bookSourceUrl": .string(source.bookSourceUrl),
            "bookSourceName": .string(source.bookSourceName)
        ]))
    }

    // 4. manage_source
    private func toolManageSource(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let url = args["bookSourceUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !url.isEmpty,
              let action = args["action"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines) else {
            return McpToolOutput.error("缺少参数: bookSourceUrl 或 action")
        }
        let ok: Bool
        switch action {
        case "delete":
            ok = await SourceService.shared.deleteBookSource(url: url)
        case "enable":
            ok = await MainActor.run { SourceService.shared.toggleBookSource(url: url, enable: true) }
        case "disable":
            ok = await MainActor.run { SourceService.shared.toggleBookSource(url: url, enable: false) }
        case "set_group":
            let group = args["group"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines)
            ok = await MainActor.run { SourceService.shared.updateSourceGroup(url: url, group: group?.isEmpty == true ? nil : group) }
        default:
            return McpToolOutput.error("不支持的 action: \(action)")
        }
        guard ok else {
            return McpToolOutput.error("操作失败（可能未找到书源）: \(url)")
        }
        return McpToolOutput.json(.object([
            "ok": .bool(true),
            "action": .string(action),
            "bookSourceUrl": .string(url)
        ]))
    }

    // 5. fetch_page
    private func toolFetchPage(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let targetUrl = args["url"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !targetUrl.isEmpty else {
            return McpToolOutput.error("缺少参数: url")
        }
        let source: BookSource
        do {
            source = try await resolveOptionalSource(args) ?? BookSource(bookSourceUrl: targetUrl, bookSourceName: "MCPFetch")
        } catch {
            return McpToolOutput.error("书源解析失败: \(error.localizedDescription)")
        }
        let maxLength = args["maxLength"]?.intValue ?? 50_000
        let timeout = await MainActor.run { ReadingSettings.shared.parsingTimeout }

        let (result, _, jsLogs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
            try LegadoWebBookClient.executeUrl(
                source: source,
                ruleUrl: targetUrl,
                baseUrl: source.bookSourceUrl.isEmpty ? targetUrl : source.bookSourceUrl
            )
        }

        switch result {
        case .failure(let error):
            return McpToolOutput.json(.object([
                "ok": .bool(false),
                "error": .string(error.localizedDescription),
                "jsLogs": .array(jsLogs.map(McpJsonValue.string))
            ]), isError: true)

        case .success(let resp):
            let fullBody = resp.body ?? ""
            let truncated = (maxLength > 0 && fullBody.count > maxLength)
            let bodyOut = truncated ? String(fullBody.prefix(maxLength)) : fullBody
            let headersVal: McpJsonValue = .object((resp.headers ?? [:]).mapValues(McpJsonValue.string))
            return McpToolOutput.json(.object([
                "ok": .bool(true),
                "statusCode": .int(Int64(resp.statusCode ?? 0)),
                "finalUrl": .string(resp.url ?? targetUrl),
                "redirect": .bool(resp.redirect ?? false),
                "headers": headersVal,
                "bodyLength": .int(Int64(fullBody.count)),
                "truncated": .bool(truncated),
                "body": .string(bodyOut),
                "jsLogs": .array(jsLogs.map(McpJsonValue.string))
            ]))
        }
    }

    // 6. eval_js
    private func toolEvalJs(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let script = args["script"]?.stringValue, !script.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            return McpToolOutput.error("缺少参数: script")
        }
        let source: BookSource?
        do {
            source = try await resolveOptionalSource(args)
        } catch {
            return McpToolOutput.error("书源解析失败: \(error.localizedDescription)")
        }
        let book: Book? = decodeOptionalModel(Book.self, from: args["bookJson"])
        let chapter: Chapter? = decodeOptionalModel(Chapter.self, from: args["chapterJson"])
        let timeout = await MainActor.run { ReadingSettings.shared.parsingTimeout }

        let (result, rawResp, jsLogs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
            LegadoWebBookClient.evalJavaScriptOutcome(
                script,
                source: source,
                book: book,
                chapter: chapter,
                timeoutMs: Int64(timeout * 1000)
            )
        }

        switch result {
        case .failure(let error):
            return McpToolOutput.error("JS 执行失败: \(error.localizedDescription)")
        case .success(let outcome):
            var dict: [String: McpJsonValue] = [
                "ok": .bool(outcome.exceptionMessage == nil),
                "isNullOrUndefined": .bool(outcome.isNullOrUndefined),
                "stringValue": outcome.stringValue.map(McpJsonValue.string) ?? .null,
                "booleanValue": outcome.booleanValue.map(McpJsonValue.bool) ?? .null,
                "updatedVariableMap": .object(outcome.updatedVariableMap.mapValues(McpJsonValue.string)),
                "jsLogs": .array(jsLogs.map(McpJsonValue.string))
            ]
            if let err = outcome.exceptionMessage { dict["exception"] = .string(err) }
            if let rawResp { dict["lastRawResponsePreview"] = .string(String(rawResp.prefix(4000))) }
            return McpToolOutput.json(.object(dict), isError: outcome.exceptionMessage != nil)
        }
    }

    // 7. get_help_doc
    private func toolGetHelpDoc(_ args: [String: McpJsonValue]) -> McpJsonValue {
        guard let docId = args["doc"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !docId.isEmpty else {
            let available = Self.helpDocs.map { "\($0.id): \($0.title)" }.joined(separator: "\n")
            return McpToolOutput.error("缺少参数 doc。可用文档:\n\(available)")
        }
        guard let text = Self.loadHelpDoc(id: docId) else {
            return McpToolOutput.error("未找到帮助文档: \(docId)")
        }
        return McpToolOutput.text(text)
    }

    // 8. test_search
    private func toolTestSearch(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let keyword = args["keyword"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !keyword.isEmpty else {
            return McpToolOutput.error("缺少参数: keyword")
        }
        let source: BookSource
        do {
            source = try await resolveRequiredSource(args)
        } catch {
            return McpToolOutput.error(error.localizedDescription)
        }
        let page = max(1, args["page"]?.intValue ?? 1)
        let maxResults = max(1, min(args["maxResults"]?.intValue ?? 10, 50))
        let timeout = await MainActor.run { ReadingSettings.shared.parsingTimeout }

        let start = Date()
        let (result, rawResp, jsLogs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
            try LegadoWebBookClient.searchBook(source: source, keyword: keyword, page: page, maxResults: maxResults)
        }
        let elapsedMs = Int(Date().timeIntervalSince(start) * 1000)

        switch result {
        case .failure(let error):
            return McpToolOutput.json(.object([
                "ok": .bool(false),
                "durationMs": .int(Int64(elapsedMs)),
                "error": .string(error.localizedDescription),
                "rawResponsePreview": rawResp.map { .string(String($0.prefix(8000))) } ?? .null,
                "jsLogs": .array(jsLogs.map(McpJsonValue.string))
            ]), isError: true)

        case .success(let books):
            return McpToolOutput.json(.object([
                "ok": .bool(true),
                "durationMs": .int(Int64(elapsedMs)),
                "count": .int(Int64(books.count)),
                "books": .array(books.map(serializeBookSummary)),
                "rawResponsePreview": rawResp.map { .string(String($0.prefix(4000))) } ?? .null,
                "jsLogs": .array(jsLogs.map(McpJsonValue.string))
            ]))
        }
    }

    // 9. test_explore
    private func toolTestExplore(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        let source: BookSource
        do {
            source = try await resolveRequiredSource(args)
        } catch {
            return McpToolOutput.error(error.localizedDescription)
        }
        let timeout = await MainActor.run { ReadingSettings.shared.parsingTimeout }
        let exploreUrlArg = args["exploreUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""

        if exploreUrlArg.isEmpty {
            let rawExplore = source.exploreUrl ?? ""
            let forceRefresh = args["forceRefresh"]?.boolValue ?? true
            let (result, _, jsLogs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
                LegadoWebBookClient.evalExploreKindsOutcome(source: source, exploreUrl: rawExplore, forceRefresh: forceRefresh)
            }
            switch result {
            case .failure(let error):
                return McpToolOutput.error("发现分类解析失败: \(error.localizedDescription)")
            case .success(let outcome):
                let kinds: [McpJsonValue] = (outcome.kinds ?? []).map { k in
                    .object([
                        "title": .string(k.title ?? ""),
                        "url": .string(k.url ?? ""),
                        "type": k.type.map(McpJsonValue.string) ?? .null,
                        "isActionUrl": .bool(k.isActionUrl ?? false)
                    ])
                }
                return McpToolOutput.json(.object([
                    "ok": .bool((outcome.exception ?? "").isEmpty),
                    "mode": .string("kinds"),
                    "count": .int(Int64(kinds.count)),
                    "kinds": .array(kinds),
                    "exception": outcome.exception.map(McpJsonValue.string) ?? .null,
                    "jsLogs": .array(jsLogs.map(McpJsonValue.string))
                ]), isError: !(outcome.exception ?? "").isEmpty)
            }
        } else {
            let page = max(1, args["page"]?.intValue ?? 1)
            let (result, rawResp, jsLogs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
                try LegadoWebBookClient.exploreBook(source: source, exploreUrl: exploreUrlArg, page: page, maxResults: 20)
            }
            switch result {
            case .failure(let error):
                return McpToolOutput.json(.object([
                    "ok": .bool(false),
                    "mode": .string("books"),
                    "error": .string(error.localizedDescription),
                    "rawResponsePreview": rawResp.map { .string(String($0.prefix(8000))) } ?? .null,
                    "jsLogs": .array(jsLogs.map(McpJsonValue.string))
                ]), isError: true)
            case .success(let books):
                return McpToolOutput.json(.object([
                    "ok": .bool(true),
                    "mode": .string("books"),
                    "count": .int(Int64(books.count)),
                    "books": .array(books.map(serializeBookSummary)),
                    "rawResponsePreview": rawResp.map { .string(String($0.prefix(4000))) } ?? .null,
                    "jsLogs": .array(jsLogs.map(McpJsonValue.string))
                ]))
            }
        }
    }

    // 10. test_book
    private func toolTestBook(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let bookUrl = args["bookUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !bookUrl.isEmpty else {
            return McpToolOutput.error("缺少参数: bookUrl")
        }
        let source: BookSource
        do {
            source = try await resolveRequiredSource(args)
        } catch {
            return McpToolOutput.error(error.localizedDescription)
        }
        let step = args["step"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() ?? "all"
        let chapterIndex = max(0, args["chapterIndex"]?.intValue ?? 0)
        let timeout = await MainActor.run { ReadingSettings.shared.parsingTimeout }

        var book = Book(bookUrl: bookUrl, bookname: "", bookSourceUrl: source.bookSourceUrl)
        var report: [String: McpJsonValue] = ["step": .string(step)]
        var allLogs: [String] = []
        var anyError = false

        // Step A: book.info
        if step == "info" || step == "all" {
            let currentBook = book
            let (res, rawResp, logs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
                try LegadoWebBookClient.getBookInfo(source: source, book: currentBook)
            }
            allLogs.append(contentsOf: logs)
            switch res {
            case .success(let updated):
                book = updated
                report["info"] = .object([
                    "ok": .bool(true),
                    "book": serializeBookSummary(updated)
                ])
            case .failure(let error):
                anyError = true
                report["info"] = .object([
                    "ok": .bool(false),
                    "error": .string(error.localizedDescription),
                    "rawResponsePreview": rawResp.map { .string(String($0.prefix(6000))) } ?? .null
                ])
            }
        }

        // Step B: book.toc
        var chapters: [Chapter] = []
        if (step == "toc" || step == "content" || step == "all") && !anyError {
            let currentBook = book
            let fromInfo = (step == "all")
            let (res, rawResp, logs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
                try LegadoWebBookClient.getChapterListWithBook(
                    source: source,
                    book: currentBook,
                    needRefresh: true,
                    isFromBookInfo: fromInfo
                )
            }
            allLogs.append(contentsOf: logs)
            switch res {
            case .success(let tuple):
                chapters = tuple.chapters
                book = tuple.updatedBook
                let sample: [McpJsonValue] = (Array(chapters.prefix(5)) + (chapters.count > 5 ? Array(chapters.suffix(3)) : [])).map { ch in
                    .object([
                        "index": .int(Int64(ch.index)),
                        "name": .string(ch.name),
                        "url": .string(ch.url),
                        "isVip": .bool(ch.isVip),
                        "isVolume": .bool(ch.isVolume)
                    ])
                }
                report["toc"] = .object([
                    "ok": .bool(!chapters.isEmpty),
                    "totalChapters": .int(Int64(chapters.count)),
                    "sampleChapters": .array(sample)
                ])
                if chapters.isEmpty { anyError = true }
            case .failure(let error):
                anyError = true
                report["toc"] = .object([
                    "ok": .bool(false),
                    "error": .string(error.localizedDescription),
                    "rawResponsePreview": rawResp.map { .string(String($0.prefix(6000))) } ?? .null
                ])
            }
        }

        // Step C: book.content
        if (step == "content" || step == "all") && !anyError {
            let nonVolume = chapters.filter { !$0.isVolumeHeader }
            let targetChapter: Chapter? = (chapterIndex < chapters.count ? chapters[chapterIndex] : nil) ?? nonVolume.first
            if let chapter = targetChapter {
                let nextUrl = (chapter.index + 1 < chapters.count) ? chapters[chapter.index + 1].url : nil
                let currentBook = book
                let (res, rawResp, logs) = await McpDebugCaptureGate.shared.run(timeout: timeout) {
                    try LegadoWebBookClient.getChapterContent(
                        source: source,
                        book: currentBook,
                        chapter: chapter,
                        nextChapterUrl: nextUrl,
                        needRefresh: true
                    )
                }
                allLogs.append(contentsOf: logs)
                switch res {
                case .success(let content):
                    let text = content.content
                    report["content"] = .object([
                        "ok": .bool(!text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty),
                        "chapterIndex": .int(Int64(chapter.index)),
                        "chapterName": .string(chapter.name),
                        "chapterUrl": .string(chapter.url),
                        "charCount": .int(Int64(text.count)),
                        "contentPreview": .string(String(text.prefix(4000))),
                        "truncated": .bool(text.count > 4000)
                    ])
                case .failure(let error):
                    anyError = true
                    report["content"] = .object([
                        "ok": .bool(false),
                        "chapterName": .string(chapter.name),
                        "chapterUrl": .string(chapter.url),
                        "error": .string(error.localizedDescription),
                        "rawResponsePreview": rawResp.map { .string(String($0.prefix(6000))) } ?? .null
                    ])
                }
            } else {
                anyError = true
                report["content"] = .object(["ok": .bool(false), "error": .string("目录为空，无法测试正文")])
            }
        }

        report["ok"] = .bool(!anyError)
        report["jsLogs"] = .array(allLogs.map(McpJsonValue.string))
        return McpToolOutput.json(.object(report), isError: anyError)
    }

    // 11. source_state
    private func toolSourceState(_ args: [String: McpJsonValue]) async -> McpJsonValue {
        guard let url = args["bookSourceUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !url.isEmpty,
              let op = args["op"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines) else {
            return McpToolOutput.error("缺少参数: bookSourceUrl 或 op")
        }
        switch op {
        case "get":
            let variable = BookSource.sourceVariable(forUrl: url) ?? ""
            let cookie = CookiePersistenceService.shared.getCookies(for: url)
            let loginHeader = LegadoStateStore.shared.getLoginHeader(sourceKey: url) ?? ""
            let hasAuth = LegadoStateStore.shared.hasLoginAuth(sourceKey: url)
            return McpToolOutput.json(.object([
                "ok": .bool(true),
                "bookSourceUrl": .string(url),
                "sourceVariable": .string(variable),
                "cookie": .string(cookie),
                "loginHeader": .string(loginHeader),
                "hasLoginAuth": .bool(hasAuth)
            ]))

        case "set_variable":
            let value = args["value"]?.stringValue
            BookSource.setSourceVariable(value, forUrl: url)
            return McpToolOutput.json(.object(["ok": .bool(true), "op": .string(op), "bookSourceUrl": .string(url)]))

        case "set_cookie":
            let value = args["value"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            if value.isEmpty {
                CookiePersistenceService.shared.removeCookies(for: url)
            } else {
                CookiePersistenceService.shared.setCookies(for: url, cookies: value)
            }
            return McpToolOutput.json(.object(["ok": .bool(true), "op": .string(op), "bookSourceUrl": .string(url)]))

        case "clear_explore_cache":
            let source = await MainActor.run { SourceService.shared.getSource(byUrl: url) }
            let rawExplore = source?.exploreUrl
            _ = try? await LegadoIO.run {
                LegadoWebBookClient.clearExploreKindsCache(sourceUrl: url, exploreUrl: rawExplore)
            }
            if let source {
                ExploreFeedCacheStore.remove(for: source)
                ExploreListCacheStore.remove(for: source)
            }
            return McpToolOutput.json(.object(["ok": .bool(true), "op": .string(op), "bookSourceUrl": .string(url)]))

        default:
            return McpToolOutput.error("不支持的 op: \(op)")
        }
    }

    // MARK: - Helpers

    static func loadHelpDoc(id: String) -> String? {
        guard helpDocs.contains(where: { $0.id == id }) else { return nil }
        let bundles = [Bundle.main, Bundle(for: BundleToken.self)]
        for bundle in bundles {
            if let url = bundle.url(forResource: id, withExtension: "md", subdirectory: "LegadoHelp"),
               let text = try? String(contentsOf: url, encoding: .utf8) {
                return text
            }
            if let url = bundle.url(forResource: id, withExtension: "md"),
               let text = try? String(contentsOf: url, encoding: .utf8) {
                return text
            }
        }
        return nil
    }

    private func decodeBookSource(from val: McpJsonValue) throws -> BookSource {
        let data: Data
        switch val {
        case .string(let str):
            data = Data(str.utf8)
        case .object:
            data = try JSONEncoder().encode(val)
        default:
            throw NSError(domain: "BookSourceMcp", code: -1, userInfo: [NSLocalizedDescriptionKey: "sourceJson 必须为 JSON 字符串或 JSON 对象"])
        }
        return try JSONDecoder().decode(BookSource.self, from: data)
    }

    private func decodeOptionalModel<T: Decodable>(_ type: T.Type, from val: McpJsonValue?) -> T? {
        guard let val else { return nil }
        let data: Data?
        switch val {
        case .string(let s): data = s.data(using: .utf8)
        case .object: data = try? JSONEncoder().encode(val)
        default: data = nil
        }
        guard let data else { return nil }
        return try? JSONDecoder().decode(type, from: data)
    }

    private func resolveOptionalSource(_ args: [String: McpJsonValue]) async throws -> BookSource? {
        if let raw = args["sourceJson"] {
            return try decodeBookSource(from: raw)
        }
        if let url = args["bookSourceUrl"]?.stringValue?.trimmingCharacters(in: .whitespacesAndNewlines), !url.isEmpty {
            guard let found = await MainActor.run(body: { SourceService.shared.getSource(byUrl: url) }) else {
                throw NSError(domain: "BookSourceMcp", code: -2, userInfo: [NSLocalizedDescriptionKey: "未找到书源: \(url)"])
            }
            return found
        }
        return nil
    }

    private func resolveRequiredSource(_ args: [String: McpJsonValue]) async throws -> BookSource {
        if let source = try await resolveOptionalSource(args) {
            return source
        }
        throw NSError(domain: "BookSourceMcp", code: -3, userInfo: [NSLocalizedDescriptionKey: "必须提供 sourceJson 或 bookSourceUrl"])
    }

    private func serializeBookSummary(_ book: Book) -> McpJsonValue {
        .object([
            "bookname": .string(book.bookname),
            "author": book.author.map(McpJsonValue.string) ?? .null,
            "bookUrl": .string(book.bookUrl),
            "tocUrl": book.tocUrl.map(McpJsonValue.string) ?? .null,
            "coverUrl": book.coverUrl.map(McpJsonValue.string) ?? .null,
            "kind": book.kind.map(McpJsonValue.string) ?? .null,
            "wordCount": book.wordCount.map(McpJsonValue.string) ?? .null,
            "lastChapter": book.lastChapter.map(McpJsonValue.string) ?? .null,
            "intro": book.intro.map { .string(String($0.prefix(500))) } ?? .null
        ])
    }
}
