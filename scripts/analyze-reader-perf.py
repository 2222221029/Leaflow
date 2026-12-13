#!/usr/bin/env python3
"""Summarize ReaderPerf intervals without copying unrelated logs or headers."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import statistics


EVENTS = {
    "curl.front", "curl.back", "curl.datasource.before", "curl.datasource.after",
    "curl.prewarm.front", "curl.prewarm.back", "page.build", "page.load",
    "page.layout", "svg.disk", "svg.raster.end", "turn.begin", "turn.end", "turn.frame", "curl.state.log",
    "curl.prewarm.plan", "curl.prewarm.stop", "curl.cache.evict",
    "inline.image.parse", "inline.image.replace", "body.attr",
}
NUMBERS = {
    "t", "from", "to", "totalMs", "gapMs", "firstCallbackMs", "maxCallbackGapMs",
    "runLoopActiveMs", "runLoopWaitMs", "callbackLagMs", "targetLeadMs",
    "displayGapMs", "intervalMinMs", "intervalMaxMs", "callbacks", "lateCallbacks",
    "id", "main", "bodyMs", "textInstallMs", "resolveMs", "acceptTargetMs", "extraMs", "captureMs",
    "generation", "pending", "carried", "elapsedMs", "lookupMs", "renderMs", "otherMs", "tags", "cached",
    "images", "replaceImageTags", "commentAttachments", "dialogueHighlight", "paragraphIndentLayout", "tailWork",
}
ENUMS = {
    "cache": {"hit", "miss"}, "role": {"front", "back"},
    "kind": {"first", "maxGap"},
    "result": {"hit", "miss", "committed", "cancelled", "replaced", "unchanged", "unresolved"},
    "stateEvent": {"pageCurl.driver.didFinish.commit", "pageCurl.driver.didFinish.carry",
                   "pageCurl.driver.didFinish.unchanged", "pageCurl.driver.didFinish.cancelled"},
    "reason": {"transition", "busy", "ineligible", "reset", "capacity", "recycle", "clear"},
    "runLoop": {"default", "tracking", "other"},
    "imageType": {"svg", "raster", "none"},
}
PAGE = re.compile(r"ch-?\d+p\d+:comments\d+\Z")


def read_events(text):
    events = []
    for line_number, line in enumerate(text.splitlines(), 1):
        if "[ReaderPerf]" in line:
            fields = dict(re.findall(r"(\w+)=(\S+)", line.split("[ReaderPerf]", 1)[1]))
        elif "[ReaderBodyAttrPerf]" in line:
            fields = dict(re.findall(r"(\w+)=(\S+)", line.split("[ReaderBodyAttrPerf]", 1)[1]))
            fields["event"] = "body.attr"
        else:
            continue
        if fields.get("event") not in EVENTS:
            continue
        event = {"line": line_number, "event": fields["event"]}
        for key in NUMBERS:
            try:
                value = float(fields[key])
                if math.isfinite(value):
                    event[key] = value
            except (KeyError, ValueError):
                pass
        for key, allowed in ENUMS.items():
            if fields.get(key) in allowed:
                event[key] = fields[key]
        if PAGE.fullmatch(fields.get("page", "")):
            event["page"] = fields["page"]
        events.append(event)
    return events


def contains(outer, inner):
    return all("from" in e and "to" in e for e in (outer, inner)) and (
        outer["from"] - 0.03 <= inner["from"] <= inner["to"] <= outer["to"] + 0.03
    )


def overlaps(outer, inner):
    return all("from" in e and "to" in e for e in (outer, inner)) and (
        outer["from"] < inner["to"] and outer["to"] > inner["from"]
    )


def metrics(values):
    values = sorted(values)
    if not values:
        return {"count": 0}
    return {
        "count": len(values), "medianMs": round(statistics.median(values), 3),
        "p95Ms": round(values[math.ceil(len(values) * 0.95) - 1], 3),
        "maxMs": round(values[-1], 3),
    }


def union_ms(intervals):
    end = -math.inf
    duration = 0
    for start, stop in sorted(intervals):
        duration += max(0, stop - max(start, end))
        end = max(end, stop)
    return round(duration, 3)


def face_readiness(events, callbacks, warm):
    # Cache identity excludes comment counts. A front's preparation does not
    # establish that the independent back container is ready.
    def page_key(event):
        return event.get("page", "").split(":", 1)[0]

    evictions = [e for e in events if e["event"] == "curl.cache.evict"]
    misses = []
    for request in events:
        if request["event"] not in ("curl.front", "curl.back") or request.get("cache") != "miss":
            continue
        callback = next((c for c in callbacks if contains(c, request)), None)
        if callback is None:
            continue
        role = request["event"].rsplit(".", 1)[1]
        prior = [w for w in warm if page_key(w) == page_key(request) and w["to"] <= request["from"]]
        same = max((w for w in prior if w["event"].endswith("." + role)), key=lambda w: w["to"], default=None)
        opposite = max((w for w in prior if not w["event"].endswith("." + role)), key=lambda w: w["to"], default=None)
        eviction = max((e for e in evictions if page_key(e) == page_key(request)
                        and e.get("role") == role and e["t"] <= request["from"]
                        and (same is None or e["t"] >= same["to"])), key=lambda e: e["t"], default=None)
        evidence = "noSameRolePrewarmInCapture" if same is None else (
            "missAfterObservedEviction" if eviction is not None else "missAfterPrewarmWithoutEvictionEvidence")
        record = {"requestLine": request["line"], "callbackLine": callback["line"],
                  "page": request.get("page"), "role": role, "from": request["from"],
                  "evidence": evidence, "sameRolePrewarmLine": same["line"] if same else None,
                  "oppositeRolePrewarmLine": opposite["line"] if opposite else None,
                  "sameRolePrewarmRunLoop": same.get("runLoop") if same else None,
                  "evictionLine": eviction["line"] if eviction else None}
        if same:
            record["sinceSameRolePrewarmMs"] = round(request["from"] - same["to"], 3)
        misses.append(record)

    gaps = []
    begins = [e for e in events if e["event"] == "turn.begin"]
    for end in (e for e in events if e["event"] == "turn.end" and e.get("result") == "committed"):
        next_turn = min((b for b in begins if b["t"] > end["t"]), key=lambda b: b["t"], default=None)
        if next_turn is None:
            continue
        in_gap = [w for w in warm if end["t"] <= w["from"] and w["to"] <= next_turn["t"]]
        next_callback = min((c for c in callbacks if end["t"] <= c["from"] < next_turn["t"]),
                            key=lambda c: c["from"], default=None)
        # State-capture timestamps share the monotonic clock with turn.end;
        # asynchronous ReaderBlankTrace output/wall-clock order is not used.
        carried = any(e.get("stateEvent") == "pageCurl.driver.didFinish.carry"
                      and end["t"] - 1 <= e["t"] <= end["t"] for e in events)
        gaps.append({"endLine": end["line"], "turnId": end.get("id"), "nextTurnId": next_turn.get("id"),
                     "nextBeginLine": next_turn["line"], "carried": carried,
                     "gapToNextBeginMs": round(next_turn["t"] - end["t"], 3),
                     "gapToNextDatasourceMs": round(next_callback["from"] - end["t"], 3) if next_callback else None,
                     "completedPrewarm": [{"line": w["line"], "page": w.get("page"),
                                            "role": w["event"].rsplit(".", 1)[1],
                                            "runLoop": w.get("runLoop"),
                                            "startAfterEndMs": round(w["from"] - end["t"], 3),
                                            "endAfterEndMs": round(w["to"] - end["t"], 3)} for w in in_gap]})
    return {"misses": sorted(misses, key=lambda e: e["from"]),
            "missEvidenceCounts": dict(Counter(e["evidence"] for e in misses)),
            "cacheEvictionEvents": len(evictions), "completionGaps": gaps,
            "prewarmObservedInTracking": sum(w.get("runLoop") == "tracking" for w in warm),
            "schedulerEvents": [e for e in events if e["event"] in ("curl.prewarm.plan", "curl.prewarm.stop")]}


def summarize(events):
    callbacks = [e for e in events if e["event"].startswith("curl.datasource.")]
    warm = [e for e in events if e["event"] in ("curl.prewarm.front", "curl.prewarm.back")]

    def origin(event):
        if any(contains(parent, event) for parent in callbacks):
            return "datasource"
        if any(contains(parent, event) for parent in warm):
            return "prewarm"
        return "outside"

    grouped = {}
    for name in ("curl.front", "curl.back", "page.build", "page.load"):
        grouped[name] = {}
        for group in ("datasource", "prewarm", "outside"):
            selected = [e for e in events if e["event"] == name and origin(e) == group]
            grouped[name][group] = {
                **metrics([e["totalMs"] for e in selected if "totalMs" in e]),
                "hits": sum(e.get("cache") == "hit" for e in selected),
                "misses": sum(e.get("cache") == "miss" for e in selected),
            }

    # Front construction is lazy: include loads following a miss returned by data source.
    deferred_fronts = []
    front_misses = [e for e in events if e["event"] == "curl.front"
                    and e.get("cache") == "miss" and origin(e) == "datasource"]
    for build in events:
        if build["event"] != "page.build" or build.get("role") != "front" or origin(build) != "outside":
            continue
        requests = [e for e in front_misses if e.get("page") == build.get("page")
                    and 0 <= build["from"] - e["to"] <= 100]
        if requests:
            request = max(requests, key=lambda e: e["to"])
            deferred_fronts.append({"buildLine": build["line"], "requestLine": request["line"],
                                    "page": build["page"], "totalMs": build["totalMs"]})

    turns = [e for e in events if e["event"] == "turn.end"]
    begin_events = {e["id"]: e for e in events if e["event"] == "turn.begin" and "id" in e}
    begins = {key: e["t"] for key, e in begin_events.items()}
    ends = {e["id"]: e["t"] for e in turns}
    all_frames = [e for e in events if e["event"] == "turn.frame" and "gapMs" in e]
    frames = [e for e in all_frames if e.get("kind") == "maxGap"]
    builds = [e for e in events if e["event"] == "page.build"]
    loads = [e for e in events if e["event"] == "page.load"]
    inline_images = [e for e in events if e["event"] in ("inline.image.parse", "inline.image.replace")]

    def explain_frame(frame):
        if frame is None:
            return None
        result = dict(frame)
        for label, selected in (("callback", callbacks), ("pageBuild", builds),
                                ("pageLoad", loads), ("prewarm", warm), ("inlineImage", inline_images)):
            work = [e for e in selected if overlaps(frame, e)]
            result[label + "WorkMs"] = union_ms([
                (max(e["from"], frame["from"]), min(e["to"], frame["to"])) for e in work
            ])
            result[label + "Lines"] = [e["line"] for e in work]
        return result

    # Initial lazy loads affect the first frame even when later max-gap windows
    # have no builds. Keep these two populations separate.
    frame_windows = {}
    for kind in ("first", "maxGap"):
        selected = [e for e in all_frames if e.get("kind") == kind]
        frame_windows[kind] = {
            "count": len(selected),
            **{key: metrics([e[key] for e in selected if key in e]) for key in (
                "gapMs", "runLoopActiveMs", "runLoopWaitMs", "callbackLagMs",
                "targetLeadMs", "displayGapMs")},
            "windowsWithBuild": sum(any(overlaps(f, e) for e in builds) for f in selected),
            "windowsWithPrewarm": sum(any(overlaps(f, e) for e in warm) for f in selected),
            "windowsWithExpiredTarget": sum(f.get("targetLeadMs", 0) < 0 for f in selected),
            "worstFrame": explain_frame(max(selected, key=lambda e: e["gapMs"], default=None)),
            "buildFrames": [explain_frame(f) for f in selected if any(overlaps(f, e) for e in builds)],
        }
    worst = explain_frame(max(frames, key=lambda e: e["gapMs"], default=None))

    # A turn with no display-link callback has no turn.frame row at all. Measure
    # its full interval so a long synchronous first-page load cannot disappear
    # from the frame-only summary.
    zero_callback_turns = []
    for end in turns:
        if end.get("callbacks") != 0:
            continue
        begin = begin_events.get(end.get("id"))
        if begin is None:
            continue
        window = {"from": begin["t"], "to": end["t"]}
        record = {
            "id": end["id"], "beginLine": begin["line"], "endLine": end["line"],
            "result": end.get("result"),
            "elapsedMs": end.get("elapsedMs", round(end["t"] - begin["t"], 3)),
        }
        for label, selected in (("pageBuild", builds), ("pageLoad", loads),
                                ("datasource", callbacks), ("prewarm", warm), ("inlineImage", inline_images)):
            work = [e for e in selected if overlaps(window, e)]
            record[label + "WorkMs"] = union_ms([
                (max(e["from"], window["from"]), min(e["to"], window["to"])) for e in work
            ])
            record[label + "Lines"] = [e["line"] for e in work]
        zero_callback_turns.append(record)

    return {
        "operations": {name: metrics([e["totalMs"] for e in events
                                      if e["event"] == name and "totalMs" in e])
                       for name in sorted(EVENTS) if any(e["event"] == name and "totalMs" in e for e in events)},
        "origins": grouped,
        "frontBuildsAfterDatasourceMiss": deferred_fronts,
        "turns": {
            "count": len(turns), "results": dict(Counter(e.get("result") for e in turns)),
            "firstCallbackDelay": metrics([e["firstCallbackMs"] for e in turns if "firstCallbackMs" in e]),
            "maximumCallbackGap": metrics([e["maxCallbackGapMs"] for e in turns]),
            "worstFrame": worst,
            "zeroCallbackTurns": zero_callback_turns,
            "maxGapWindowsWithBuild": frame_windows["maxGap"]["windowsWithBuild"],
            "maxGapWindowsWithExpiredTarget": sum(f.get("targetLeadMs", 0) < 0 for f in frames),
        },
        "frameWindows": frame_windows,
        "faceReadiness": face_readiness(events, callbacks, warm),
        "prewarmWithinSampledTurn": sum(any(start < e["to"] and e["from"] < ends.get(key, start)
            for key, start in begins.items()) for e in warm),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, help="Save the sanitized JSON summary")
    args = parser.parse_args()
    result = [summarize(read_events(path.read_text(encoding="utf-8"))) for path in args.logs]
    output = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
