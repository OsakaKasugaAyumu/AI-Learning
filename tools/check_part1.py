"""Validate public reading data without fetching upstream projects or running examples."""

import re
from collections import Counter
from itertools import product
from pathlib import Path
from urllib.parse import urlsplit

from check_expand import check_expansion
from check_dual import check_dual
import original
from check_original import check_original
from part1 import (
    xread,
    at,
    caps,
    css,
    eng,
    guides,
    here,
    js,
    keys,
    locs,
    modules,
    route,
    sources,
)


def check_volume(require):
    check_expansion(xread, require)
    check_dual(xread, caps, eng, require)
    check_original(xread, require)
    require(
        {p.stem for p in here.glob("*.json")}
        == set(keys) | {"capabilities", "references", "engineering", "route"},
        "unexpected public data",
    )
    require(len(guides) == 9 and len(caps) == 112 and len(modules) == 18, "volume counts")
    seen = set()
    totals = Counter()
    for group in guides.values():
        name = group["name"]
        require(re.fullmatch("[0-9a-f]{40}", group["sha"]), name)
        rows = group["files"]
        require([r["id"] for r in rows] == [f"{j:03d}" for j in range(1, len(rows) + 1)], name)
        require(len(rows) == len({r["path"] for r in rows}), (name, "unique paths"))
        by_id = {r["id"]: r for r in rows}
        amount = group["amount"]
        require(amount["选定文件"] == sum(x["selected"] for x in rows), (name, "filter"))
        require(group["stat"][12] == sum(x["lines"][0] for x in rows), (name, "scope"))
        for r in rows:
            totals["files"] += 1
            totals["selected"] += r["selected"]
            totals["lines"] += r["lines"][0]
            require(
                r["path"].endswith((".h", ".c"))
                and ".." not in Path(r["path"]).parts
                and not r["path"].startswith("/"),
                r["path"],
            )
            for dep in r["deps"]:
                require(dep in by_id and dep != r["id"], (name, "dependency"))
                if dep > r["id"]:
                    require(r["group"] and by_id[dep]["group"] == r["group"], (name, dep))
            kinds = Counter()
            for x in r["loc"]:
                k, lo, hi, kind = x[:4]
                require(k not in seen and 1 <= lo <= hi and 0 <= x[6] <= hi - lo + 1, k)
                seen.add(k)
                kinds[kind] += x[6]
                if kind != "接线":
                    require(r["selected"], k)
                    totals["base"] += 1
            require(
                r["lines"][1:] == [kinds[s] for s in ("主读", "按需对照", "测试对照", "接线")],
                (name, r["path"], "subtotal"),
            )
    require(totals == {"files": 441, "selected": 63, "lines": 97413, "base": 105}, totals)
    require(seen == set(locs) == set(at) and len(seen) == 138, "intervals")
    order, taken = [], set()
    require(len(route) == len({v["id"] for v in route}) == 39, "route")
    for task in route:
        needed = set()
        for k in task["caps"]:
            require(k not in order and set(caps[k]["deps"]) <= set(order), k)
            require(caps[k]["step"] == task["id"], (k, "assigned task"))
            require(set(caps[k]["sources"]) <= set(sources), (k, "sources"))
            require(set(caps[k]["direct"] + caps[k]["indirect"]) <= seen, k)
            order.append(k)
            needed.update(caps[v]["step"] for v in caps[k]["deps"])
        require(needed - {task["id"]} == set(task["requires"]), task["id"])
        require(set(task["reuse"]) <= taken, (task["id"], "reuse"))
        cost = 0
        for current, later, target, text in task["brief"]:
            require(
                current in task["spans"]
                and at[later] == target
                and text
                and later not in taken
                and target != task["id"],
                (current, later, target),
            )
        for k in task["spans"]:
            require(k not in taken, k)
            taken.add(k)
            cost += locs[k][2][6]
        require(cost == sum(task["net"]), (task["id"], "reading"))
    require(taken == seen and set(order) == set(caps), "unassigned item")
    require(sum(len(c["deps"]) for c in caps.values()) == 251, "prerequisite count")
    require(sum(sum(t["net"]) for t in route) == 6906, "all reading")
    require(sum(sum(t["net"][:2]) for t in route if t["id"].isdigit()) == 5445, "primary reading")
    require(sum(sum(t["net"][:2]) for t in route) == 5543, "all primary reading")
    require(
        Counter(k for m in modules.values() for k in m["keys"]) == Counter(caps.keys()),
        "ability ownership",
    )
    for k, n in (
        ("goals", 5),
        ("joint", 18),
        ("parts", 16),
        ("versions", 12),
        ("subjects", 27),
        ("cross", 7),
        ("milestones", 39),
    ):
        require(len(eng[k]) == len({r["id"] for r in eng[k]}) == n, k)
    require(
        {v["id"] for v in eng["goals"]} == {k for k, c in caps.items() if c["depth"] == "P5"}, "goals"
    )
    require(
        {(r["id"], k) for r in eng["goals"] for k in r["cases"]}
        == {(k, r["id"]) for r in eng["joint"] for k in r["p5"]},
        "case references",
    )
    require(
        {(r["version"], r["pipe"], r["pair"]) for r in eng["versions"]}
        == set(
            product(
                ("2025-11-25", "2026-07-28"),
                ("stdio", "Streamable HTTP"),
                ("自研客户端接独立服务", "独立客户端接自研服务", "自研两端互连"),
            )
        ),
        "MCP profiles",
    )
    for label, url in sources.values():
        u = urlsplit(url)
        require(
            label and u.scheme == "https" and u.hostname and not u.username and not u.password,
            "reference",
        )
    require(
        not re.search(
            r"(?i)(?:\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|"
            r"\beval\s*\(|document\.cookie|localStorage|sessionStorage)",
            js,
        ),
        "remote code or storage in the offline guide",
    )
    print("Part 1 OK. 441 paths, 63 selected files, 138 sections, 112 abilities, 39 tasks.")


def verify_inline(name, html, require):
    page_js = js + ("\n"+original.js if name in original.outputs else "")
    page_css = css + ("\n"+original.css if name in original.outputs else "")
    require(
        html.count("<script") == 1
        and html.count("</script>") == 1
        and "<script>" + page_js + "</script>" in html,
        (name, "unexpected inline script"),
    )
    require(
        html.count("<style") == 1 and "<style>" + page_css + "</style>" in html,
        (name, "unexpected inline style"),
    )
