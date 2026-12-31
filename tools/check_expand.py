"""Recalculate the 8.3A public indexes and historical intersections, entirely offline."""
from collections import Counter
from pathlib import PurePosixPath
from first_read import fn_anchors
import re


def runs(address, require):
    result = set()
    if address:
        for token in address.split(","):
            require(re.fullmatch(r"\d+(?:-\d+)?", token), "non-numeric address")
            lo, *rest = map(int, token.split("-"))
            hi = rest[0] if rest else lo
            require(0 < lo <= hi < 10**7, "bad address")
            block = set(range(lo, hi + 1))
            require(not result.intersection(block), "address counted twice")
            result.update(block)
    return result


def check_first_read(vol, require):
    """Check editorial pointers against original ranges, without changing those ranges."""
    chapter = vol.chapters["03"]
    ordered = [s["key"] for s in vol.start]
    require(len(ordered) == len(set(ordered)) == 5, "first reading sequence")
    visited = set()
    total = Counter()
    addresses = set()
    for step in vol.start:
        k = step["key"]
        t = chapter["fn"][k]
        section, = [x for x in t["parts"] if (x["a"], x["b"]) == (step["a"], step["b"])]
        current = {(t["f"], p) for p in runs(section["s"], require)}
        require(current.isdisjoint(addresses) and len(current) == step["lines"], k)
        addresses.update(current)
        total.update(dict(complete=t["h"], picked=len(runs(section["e"], require)), wiring=section["w"]))
        for dep, line, *unused in t.get("call", []):
            if dep in ordered and (t["f"], line) in current:
                require(dep in visited, (k, dep, "local prerequisite"))
        visited.add(k)
    require(len(addresses) == 100 and len({f for f, _ in addresses}) == 3, "five reading slices")
    require(total == Counter(complete=215, picked=68, wiring=23), "first reading counts")
    require({x["key"][:2] for x in vol.alternatives} == set(vol.chapters), "project comparison")
    require(set(vol.observations) == {c["id"] for c in vol.cases}, "scope notes")
    mappings = Counter()
    for i, data in vol.chapters.items():
        anchors = set(fn_anchors(vol, i))
        require(anchors <= data["fn"].keys(), (i, "missing source anchor"))
        for k in anchors.intersection(vol.notes):
            f, note = data["fn"][k], vol.notes[k]
            require(f["n"] == note["name"] and f["a"] <= note["at"] <= f["b"], (k, "anchor"))
            require(set(f["related"]) <= anchors, (k, "related function"))
        records = {r[0]: r for f in data["files"].values() for r in f.get("ranges", []) if r[3] != "接线"}
        for cap, v in data["evidence"].items():
            mappings["topics"] += 1
            for j in (0, 1):
                matched = {key for key, r in records.items() if cap in r[6+j]}
                require(matched == set(v[j].split()), (i, cap, "target or comparison", j))
                mappings[j] += len(matched)
        for file in data["files"].values():
            for r in file.get("ranges", []):
                require(set(r[6]+r[7]) <= data["evidence"].keys(), (i, r[0]))
    require(mappings == Counter({"topics": 398, 0: 209, 1: 152}), "original topic links")
    require(["12f0143", 637, "数据契约"] in vol.chapters["12"]["fn"]["12f0150"]["call"], "index decode")
    print("First read OK. Five source slices, nine alternatives and 361 original topic links.")


def check_expansion(vol, require):
    check_first_read(vol, require)
    tot = Counter()
    opened = set()
    require(len(vol.cases) == 21 and len(vol.data["plan"]) == 85, "concordance")
    require(set(vol.skills) == set(vol.data["learn"]), "ability mismatch")
    require(len(vol.data["courses"]) == 204, "course index")
    for i, d in vol.chapters.items():
        m = vol.num[i]
        old = vol.books[i]
        require(d["sha"] == old["sha"] and d["repo"] == old["repo"] and i == d["key"], i)
        files, funcs = d["files"], d["fn"]
        require(sorted(files) == [f"{j:03d}" for j in range(1, len(files) + 1)], i)
        require(len({v["p"] for v in files.values()}) == len(files), i)
        require({v["p"] for v in files.values() if v.get("old")} == {r["path"] for r in old["files"]}, i)
        require(set(d["evidence"]) <= set(vol.skills), "unknown ability")
        require(set(vol.repos[i]["focus"]) <= funcs.keys(), "reading link")
        partial = Counter()
        refpairs = set()
        referenced = set()
        for no, f in files.items():
            path = PurePosixPath(f["p"])
            require(not path.is_absolute() and ".." not in path.parts and path.suffix in {".c", ".h"}, path)
            require(no == f["id"], path)
            deps = {x[0] for x in f.get("infile", [])}
            require(deps == set(f.get("prev", []) + f.get("back", [])), (path, "edges"))
            for prev in deps:
                require(no != prev and (prev < no or (f.get("grp") and f["grp"] == files[prev]["grp"])), path)
                require(no in files[prev]["used"], (path, prev))
            if f.get("old"):
                og = old["files"][int(f["old"]) - 1]
                require(og["path"] == f["p"] and og["selected"] == bool(f.get("orig")), path)
                require(og["lines"][0] == f["tot"][0] and sum(og["lines"][1:4]) == f["tot"][1], path)
                require([r[0] for r in og["loc"]] == [r[0] for r in f.get("ranges", [])], path)
            for key, pos, name in f.get("bindings", []):
                require(key in funcs and name == funcs[key]["n"] and pos > 0, (key, "table"))
                partial["回调表项"] += 1
            known = {r[0] for r in f.get("ranges", [])}
            previous, chosen, extension, main, tests = (set() for _ in range(5))
            for g in f.get("ranges", []):
                actual = runs(g[-1], require)
                if g[3] != "接线":
                    chosen.update(actual)
                if g[3] in ("接线", "主读"):
                    main.update(actual)
                if g[3] == "测试对照":
                    tests.update(actual)
            for j, key in enumerate(f.get("k", []), 1):
                t = funcs[key]
                require(key not in opened and t["id"] == key and t["order"] == j and t["f"] == no, key)
                require(t["g"] in d["groups"], "unknown subject")
                require(t["level"] == max(v["star"] for v in t["parts"]), key)
                require((t["level"] == 5) == bool(t.get("ask")), (key, "reading question"))
                partial["五星"] += t["level"] == 5
                opened.add(key)
                for x, line, *unused in t.get("call", []):
                    a = funcs[x]
                    if not t["a"] <= line <= t["b"]:
                        require(unused == ["注册对照"] and [x, line, a["n"]] in f["bindings"], (key, x, line))
                        require(any(site == no and origin == line and name == a["n"] and t["a"] <= pos <= t["b"]
                                    for site, origin, name, pos, *_ in f["reg"]), (key, "registration"))
                        partial["表外登记"] += 1
                    if a["f"] == no:
                        require(a["order"] < j or (a.get("ring") and a["ring"] == t["ring"]), (key, x))
                    refpairs.add((x, key))
                    partial["位置"] += 1
                fnlines = 0
                for p in t["parts"]:
                    e = runs(p["s"], require)
                    oldlines = runs(p["r"], require)
                    require(e and len(e) == p["h"] and e.isdisjoint(extension), (path, key))
                    require(t["a"] <= p["a"] <= min(e) <= max(e) <= p["b"] <= t["b"], key)
                    require(oldlines <= e and runs(p["e"], require) == chosen & e, key)
                    require(len(e & main) == p["w"] + p["m"], key)
                    require(set(p["c"]) <= set(vol.skills) and set(p["z"]) <= known, key)
                    require(p["star"] in range(1, 6) and runs(p["v"], require) <= e, key)
                    require(all(d["labels"][p[k]] for k in ["topic", "q", "why"]), "empty explanation")
                    partial[str(p["star"]) + "星"] += len(e)
                    partial["分支"] += len(runs(p["v"], require))
                    partial["片段"] += 1
                    previous.update(oldlines)
                    extension.update(e)
                    fnlines += len(e)
                require(fnlines == t["h"], key)
                referenced.add(key)
            prior = set()
            for v in f.get("extra", []):
                prior.update(runs(v[3], require))
            require(not prior.intersection(extension), path)
            previous.update(prior)
            require(tests == set().union(*(runs(v[3], require) for v in f.get("test", []))), path)
            require(main <= extension and chosen - tests <= extension and not tests & extension, path)
            require(f["tot"] == list(map(len, (previous, chosen, extension, main, tests, extension-previous, previous-extension))), path)
            partial.update(dict(目录=1, 原选定=int(bool(f.get("orig"))), 旧目录=int(bool(f.get("old"))),
                                新版=int(bool(f.get("use"))), 净行=len(extension), 旧业务=len(previous),
                                旧主读及衔接=len(main), 旧对照另列=len(tests), 原选段=len(chosen),
                                含函数=int(bool(extension)), 头实现=len(extension) if path.suffix == ".h" else 0,
                                新于旧业务=len(extension-previous), 旧业务未取=len(previous-extension), 前置关系=len(deps)))
        require(referenced == set(funcs), i)
        partial["函数"] = len(funcs)
        partial["函数关系"] = len(refpairs)
        require(partial["分支"] == m["跨分支补读"], i)
        for key in partial.keys() & m.keys():
            require(m[key] == partial[key], (i, key, m[key], partial[key]))
        tot += partial
    for x in vol.cases:
        require(set(x["keys"]) <= opened and set(x["caps"]) <= set(vol.skills), x["title"])
        require(len({k[:2] for k in x["keys"]}) > 1, x["title"])
    for key, expected in dict(目录=1131, 旧目录=441, 原选定=63, 新版=1127, 含函数=620, 净行=218085,
                              旧业务=97413, 旧主读及衔接=5543, 旧对照另列=248, 原选段=6327, 片段=9597,
                              函数=9507, 分支=5821, 五星=309, 前置关系=5254, 函数关系=21244, 位置=32938,
                              头实现=1025, 回调表项=176, 表外登记=2, 新于旧业务=122016, 旧业务未取=1344).items():
        require(tot[key] == expected, (key, expected, tot[key]))
    print("8.3A OK. 9,507 definitions, 9,597 segments, 218,085 unique lines and 21 comparisons.")
