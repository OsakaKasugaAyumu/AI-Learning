"""Recalculate selected positions and both kinds of denominator from public data."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath
import re

from check_expand import runs
from dual import books, census, data, gaps, levels, percent


def check_dual(volume, caps, eng, require):
    require(set(books) == set(census) == {"03", "34"}, "pair")
    all_groups = {}
    combined = Counter()
    totals = {
        "03": (14, 37, 421, 427, 7433, 36905, 8261, 120870, 1115, 477, 0),
        "34": (18, 8, 607, 632, 14492, 143631, 15304, 509801, 330, 411, 6),
    }
    require(books["03"]["cut"] == {} and books["34"]["cut"] == {"34f0662": "14161-14187"},
            "partial function boundary")
    for i, b in books.items():
        src = volume.chapters[i]
        require(src["sha"] == b["hash"] == census[i]["sha"], (i, "commit"))
        repo_files = census[i]["files"]
        counts = Counter()
        denominators = {}
        for name, kind, full, own, test, scope, digest in repo_files:
            p = PurePosixPath(name)
            require(p.as_posix() == name and not p.is_absolute() and ".." not in p.parts, name)
            require(name not in denominators and re.fullmatch("[0-9a-f]{64}", digest), name)
            require(0 <= scope <= own <= full and 0 <= test <= full - own, name)
            require((not test or kind == "测试比照") and (not own or kind == "自有产品"), name)
            counts.update(dict(own=own, tests=test, scope=scope, physical=full))
            if p.suffix in (".c", ".h"):
                counts["headers"] += full
            else:
                require(not (test or own), name)
            denominators[name] = (full, own, scope)
        require(counts["scope"] == b["scope"] and counts["own"] == b["own"], i)
        keys, seen, positions, physical, old = set(), set(), set(), set(), set()
        files, roles, by_stage = Counter(), defaultdict(set), Counter()
        segments = branch = 0
        for group in b["groups"]:
            g = group["id"]
            require(g not in all_groups and group["stage"] in levels and group["rank"] in (4, 5), g)
            require(set(group["prev"]) <= seen, (g, "forward prerequisite"))
            require(all(levels.index(all_groups[r]["stage"]) <= levels.index(group["stage"])
                        for r in group["prev"]), (g, "reading tier"))
            require(group["caps"] and set(group["caps"] + group["extra"]) <= caps.keys(), g)
            require(set(group["anchors"]) <= set(group["keys"]), (g, "entry point"))
            require(all(group[v] for v in ("ask", "flow", "risk", "owner", "omit", "test")), g)
            expected_cases = {x for k in group["caps"] for x in gaps[k]["tests"]}
            require(set(group["cases"]) == expected_cases, (g, "case links"))
            block = 0
            last = ("", 0)
            for k in group["keys"]:
                require(k not in keys, (g, k, "repeated function"))
                keys.add(k)
                t = src["fn"][k]
                f = t["f"]
                name = src["files"][f]["p"]
                require((f, t["order"]) > last, (k, "dependency order"))
                last = f, t["order"]
                require(t["b"] <= denominators[name][0], k)
                mask = runs(b["cut"][k], require) if k in b["cut"] else None
                span = set(range(t["a"], t["b"] + 1))
                if mask:
                    require(mask <= span and len(mask) == 27 and t["n"] == "run_agent", k)
                    span = mask
                physical.update((f, ln) for ln in span)
                for part in t["parts"]:
                    address = runs(part["s"], require) & span
                    if not address:
                        continue
                    addition = {(f, n) for n in address}
                    require(not (addition & positions), (k, "line duplication"))
                    positions |= addition
                    branch += len(runs(part["v"], require) & address)
                    block += len(address)
                    segments += 1
                files[f] += 1
                roles[f].add(g)
            require(block == group["net"] and block > 0, (g, "block sum"))
            by_stage[group["stage"]] += block
            all_groups[g] = group
            seen.add(g)
        # Check old main + bridging addresses against the new, unique positions.
        for f, ref in src["files"].items():
            for r in ref.get("ranges", []):
                if r[3] in ("主读", "接线"):
                    old.update((f, n) for n in runs(r[8], require))
        require(old <= positions and len(old) == b["old"], (i, "old main selection", len(old)))
        require(positions <= physical and set(by_stage) == set(levels), i)
        require((len(seen), len(files), len(keys), segments, len(positions), counts["own"],
                 len(physical), counts["physical"], len(old), len(repo_files), branch) == totals[i], i)
        require((len(positions), len(files), len(keys), segments, branch) ==
                (b["net"], b["files"], b["defs"], b["segments"], b["branches"]), i)
        net_files = Counter(f for f, n in positions)
        expected = [[f, src["files"][f]["p"], net_files[f], files[f], " ".join(sorted(roles[f]))]
                    for f in sorted(files)]
        require(b["byFile"] == expected, (i, "file ledger"))
        for f, name, n, *_ in expected:
            require(n <= denominators[name][2], name)
        counts["selected"] = len(positions)
        counts["span"] = len(physical)
        combined.update(counts)
        check_ratios(counts, b["slug"], require)
        if i == "03":
            require({s["key"] for s in volume.start} <= keys, "hax first five")
        else:
            first = set()
            for item in data["excerpts"]:
                k = item["id"]
                t = src["fn"][k]
                require(k in keys and t["n"] == item["name"] and
                        src["files"][t["f"]]["p"] == "ds4_agent.c", item)
                excerpt = {(t["f"], n) for n in range(item["lo"], item["hi"] + 1)}
                require(not first & excerpt and len(excerpt & positions) == item["net"], item)
                first |= excerpt
            require(len(first & positions) == 113 and len(data["excerpts"]) == 4, "ds4 first four")
    check_ratios(combined, "合并", require)
    require(len(data["shares"]) == 15, "ratio table")
    require(set(caps) == set(gaps), "individual ability reviews")
    require(Counter(t["status"] for t in gaps.values()) ==
            {"有直接机制": 30, "可借鉴": 21, "需独立补足": 58, "证据不足 U": 2, "企业另证": 1}, "finding categories")
    for key, x in gaps.items():
        refs = {g for g, t in all_groups.items() if key in t["caps"] + t["extra"]}
        require(set(x["features"]) == refs and key == x["id"], (key, "reverse mapping"))
        require(set(x["tests"]) == {s["id"] for s in eng["joint"] if key in s["p5"] + s["keys"]}, key)
        require(x["reason"] and (refs or x["status"] not in ("有直接机制", "可借鉴")), key)
    require(all(gaps[k]["status"] == "需独立补足" for k in ("G-02","S-03","S-04","R-08")), "four gaps")
    require(sum(len(s["history"]) for s in gaps.values()) == 29, "historical observations")
    print("8.3C OK. 32 groups, 45 files, 1,028 functions, 21,925 effective / 23,565 physical lines. "
          "Five ratios for each scope and 112 findings checked.")


def check_ratios(c, project, require):
    items = [v for v in data["shares"] if v["项目"] == project]
    numerators = [c["selected"]] * 3 + [c["span"]] * 2
    denominators = [c["own"], c["own"] + c["tests"], c["scope"], c["headers"], c["physical"]]
    require(len(items) == 5 and len({r["口径"] for r in items}) == 5, project)
    for row, n, d in zip(items, numerators, denominators):
        require((row["选中"], row["总行"], row["占比"]) == (n, d, percent(n, d)), (project, row))
