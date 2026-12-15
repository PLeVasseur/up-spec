#!/usr/bin/env python3
# ********************************************************************************
#  Copyright (c) 2026 Contributors to the Eclipse Foundation
#
#  See the NOTICE file(s) distributed with this work for additional
#  information regarding copyright ownership.
#
#  This program and the accompanying materials are made available under
#  the terms of the Apache License Version 2.0 which is available at
#  https://www.apache.org/licenses/LICENSE-2.0
#
#  SPDX-License-Identifier: Apache-2.0
# *******************************************************************************/
"""Check visible rule IDs and the two untagged safety signposts using only stdlib."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.dont_write_bytecode = True

SID = re.compile(r"(?:req|dsn|def|aou)~[a-z0-9_-]+~[1-9][0-9]*")
ATTR = re.compile(r',\s*([\w-]+)\s*=\s*"((?:[^"\\]|\\.)*)"\s*')
ANCHOR = re.compile(r"\[\[([\w:.-]+)(?:,[^\]]*)?\]\]|\[#([\w:-]+)(?:[., ][^\]]*)?\]")
FENCE = re.compile(r"(-{4,}|\.{4,}|/{4,}|\+{4,}|`{3,})")
GUARD = re.compile(r"(ifdef|ifndef|ifeval|endif)::([^\[]*)\[(.*)\]")
STAMP = re.compile(
    r"\(\s*(?:informative(?:\s+(?:index|lookup|visual\s+view|field\s+summary|summary))?"
    r"|part\s+of\s+this\s+rule|shared\s+definition|non-normative)\s*\)", re.I
)
GUIDE = re.compile(r"Reading guide\s*\(\s*informative\s*\)\s*:", re.I)
POINTERS = {"README.adoc": "safety-boundary-pointer",
            "safety/profiles/README.adoc": "safety-profiles-up-rust-index"}
DESTINATION = "safety/README.adoc"
ROOT_LINK = re.compile(r"(?<![\\\w])xref:safety/README\.adoc#safety-boundary\[[^\]\s][^\]]*\]")


def _parse_attr_list(line):
    """Consume the entire header. Commas inside a quoted value are data."""
    prefix = "[.specitem"
    if not line.startswith(prefix + ",") or not line.endswith("]"):
        return None
    attrs = {}
    pos = len(prefix)
    while pos < len(line) - 1:
        match = ATTR.match(line, pos)
        if not match or match[1] in attrs:
            return None
        attrs[match[1]] = match[2]
        pos = match.end()
    return attrs if "oft-sid" in attrs else None


def _collect_adoc_files(root):
    paths = []
    for directory, subdirs, names in os.walk(root):
        rel = os.path.relpath(directory, root)
        subdirs[:] = [d for d in subdirs if d != ".git" and (rel != "." or d != "conformance")]
        for name in names:
            path = os.path.join(directory, name)
            if name.lower().endswith(".adoc") and not os.path.islink(path):
                paths.append(os.path.relpath(path, root).replace(os.sep, "/"))
    return sorted(paths)


def _scan_file(rel, text):
    lines = text.splitlines()
    problems, sids, guards = [], [], []
    anchors, candidates, claimed = {}, set(), set()
    fence = block = None
    start = 0
    pointer_count = destination_count = 0
    content = []

    def error(index, rule, message):
        problems.append(dict(file=rel, line=index + 1, rule=rule, message=message))

    def prior_stack(index, sid):
        top = index
        target = None
        while top:
            prev = lines[top - 1]
            anchor = ANCHOR.fullmatch(prev)
            if anchor:
                target = target or anchor[1] or anchor[2]
            elif (not re.fullmatch(r"\[[^\[\]]+\]", prev)
                  or prev.startswith(("[.rule-id", "[.specitem", "[.boundary-pointer"))):
                break
            top -= 1
        if not target:
            error(index, "MISSING_ATTACHED_ANCHOR", sid)
            return
        role = top - 3
        expected = f"~<<{target},[{sid.replace('~', '&#126;')}]>>~"
        if role < 0 or lines[role:top] != ["[.rule-id]", expected, ""]:
            error(index, "RULE_ID_PARITY", f"Expected an unindented role, {expected} and an empty line")
            return
        # The start of a conditional may intervene after the preceding blank.
        j = role - 1
        while j >= 0 and GUARD.fullmatch(lines[j]):
            j -= 1
        if j >= 0 and lines[j] != "":
            error(role, "ATTACHED_RULE_ID", "Separate the ID from prose, captions or other attributes")
        pair = {role, role + 1}
        if not pair <= candidates or pair & claimed:
            error(role, "INVALID_PAIR", "Both ID lines must be visible and used exactly once")
        claimed.update(pair)

    for i, raw in enumerate(lines):
        s = raw.strip()
        if fence:
            if raw.rstrip() == fence:
                fence = None
            continue
        if FENCE.fullmatch(raw.rstrip()):
            fence = raw.rstrip()
            fence_start = i
            continue
        if s.startswith("//"):
            continue
        guard = GUARD.fullmatch(raw)
        if guard:
            op, name, payload = guard.groups()
            if op == "endif":
                if not guards or payload or (name and guards[-1][0] != name):
                    error(i, "BAD_ENDIF", "Unmatched conditional")
                else:
                    guards.pop()
            elif op == "ifeval" or not payload:
                guards.append((name, i))
            elif re.search(r"specitem|rule-id|boundary-pointer|~<<|oft-sid|^--$", payload):
                error(i, "INLINE_GUARD", "Put the complete item inside a block conditional")
            continue

        if raw == "--":
            if block in ("item", "pointer") and i == start + 1:
                continue
            if block is None:
                block, start, context = "open", i, tuple(guards)
            else:
                if tuple(guards) != context:
                    error(i, "GUARD_MISMATCH", "Close the block under its opening guard")
                if block == "pointer":
                    if not any(content):
                        error(start, "EMPTY_POINTER", "Signpost needs visible content")
                    if rel == "README.adoc" and sum(len(ROOT_LINK.findall(l)) for l in content) != 1:
                        error(start, "WRONG_POINTER_TARGET", "Expected one link to the safety boundary")
                block = None
            continue

        match = ANCHOR.fullmatch(raw)
        if match:
            key = match[1] or match[2]
            if key in anchors:
                error(i, "DUPLICATE_ANCHOR", f"{key} was already used on line {anchors[key] + 1}")
            anchors[key] = i
            if (rel == DESTINATION and key == "safety-boundary" and not guards and not block
                    and i + 1 < len(lines) and re.match(r"^={2,}\s+\S", lines[i + 1])):
                destination_count += 1

        is_attr = s.startswith("[") and not s.startswith("[[")
        if is_attr and ("specitem" in s.split(",", 1)[0] or "oft-sid" in s):
            if block:
                error(i, "NESTED_ITEM", "Item declaration inside an open block")
            attrs = _parse_attr_list(raw)
            if not attrs:
                error(i, "MALFORMED_SPECITEM_HEADER", "Use .specitem and unique quoted attributes")
                continue
            sid = attrs["oft-sid"]
            if not SID.fullmatch(sid) or "__" in sid:
                error(i, "INVALID_SID", sid)
            if "BoundaryPointer" in attrs.get("oft-tags", "") or sid.startswith("info~"):
                error(i, "RETIRED_POINTER", "Use a plain boundary signpost")
            sids.append(sid)
            prior_stack(i, sid)
            kind = "item"
        elif is_attr and "boundary-pointer" in s:
            pointer_count += 1
            if (block or guards or raw != "[.boundary-pointer]" or rel not in POINTERS
                    or not i or lines[i - 1] != f"[[{POINTERS[rel]}]]"
                    or (i > 1 and lines[i - 2] != "")):
                error(i, "MISPLACED_POINTER", "Unexpected signpost, role or anchor")
            kind = "pointer"
        else:
            # Ignore literal source examples such as the +...+ snippets in the guides.
            has_macro = "~<<" in s and "~<<" in re.sub(r"\+~<<[^>]*>>~\+", "", s)
            if (is_attr and "rule-id" in s) or has_macro:
                candidates.add(i)
                if block:
                    error(i, "ID_IN_BLOCK", "ID inside open block")
            if block != "item" and ((s.startswith(".") and STAMP.search(s)) or GUIDE.match(s)):
                error(i, "STALE_STAMP", s[:120])
            if block == "pointer" and s and not guards and not is_attr and not match:
                if not raw[0].isspace() and not s.startswith((":", ".", "|===")):
                    content.append(re.sub(r"`[^`]*`|\+[^+]*\+", "", raw).strip())
            continue

        if i + 1 == len(lines) or lines[i + 1] != "--":
            error(i, "MISSING_OPEN", "Expected -- immediately after attributes")
        else:
            block, start, context, content = kind, i, tuple(guards), []

    if block:
        error(start, "MISSING_CLOSE", "Unterminated open block")
    if guards:
        error(guards[-1][1], "OPEN_GUARD", "Unterminated conditional")
    if fence:
        error(fence_start, "OPEN_FENCE", "Unterminated literal, listing, comment or passthrough")
    for i in sorted(candidates - claimed):
        error(i, "ORPHAN_ID", "Unclaimed role or permalink")
    if pointer_count != int(rel in POINTERS):
        error(0, "POINTER_COUNT", f"Unexpected signpost count {pointer_count}")
    if rel == DESTINATION and destination_count != 1:
        error(0, "MISSING_DESTINATION", "Expected the safety-boundary section")
    return problems, sids, len(sids)


def check(pages):
    problems, seen, files = [], {}, set()
    total = 0
    for rel, text in pages:
        files.add(rel)
        errors, sids, count = _scan_file(rel, text)
        problems.extend(errors)
        total += count
        for sid in sids:
            if sid in seen:
                problems.append(dict(file=rel, line=text[:text.index(sid)].count("\n") + 1,
                                     rule="DUPLICATE_SID", message=f"{sid} also in {seen[sid]}"))
            seen[sid] = rel
    for path in sorted((set(POINTERS) | {DESTINATION}) - files):
        problems.append(dict(file=path, line=1, rule="MISSING_PAGE", message="Missing boundary page"))
    if not total:
        problems.append(dict(file=".", line=1, rule="NO_ITEMS", message="No specitems found"))
    return dict(ok=not problems, files_scanned=len(files), specitems_total=total,
                violations_count=len(problems), violations=problems[:100])


def self_test():
    """Exercise the same scanner and cross-page checks as the CLI, without disk writes."""
    macro = "~<<req-sample,[req&#126;sample&#126;1]>>~"
    prefix = "[.rule-id]\n" + macro + "\n\n"
    header = '[.specitem,oft-sid="req~sample~1",oft-title="Quoted, comma",oft-tags="Test"]'
    item = prefix + "[[req-sample]]\n" + header + "\n--\nStatement.\n--\n"
    root, profile = POINTERS
    page = "sample.adoc"
    link = "xref:safety/README.adoc#safety-boundary[Safety]"
    def pointer(path, body):
        return f"[[{POINTERS[path]}]]\n[.boundary-pointer]\n--\n{body}\n--\n"
    good = {root: pointer(root, link), profile: pointer(profile, "Profile index."),
            DESTINATION: "[[safety-boundary]]\n== Safety boundary\n", page: item}
    controls = {
        "quoted comma": item,
        "short anchor": item.replace("[[req-sample]]", "[#req-sample]"),
        "conditional": "ifdef::env-github[]\n" + item + "endif::[]\n",
        "comment": "// [.rule-id]\n\n" + item,
        "substantive qualifier": item + "\n.Timing (illustrative)\n====\nExample\n====\n",
    }
    controls["guide snippet"] = item + "\nExample +" + macro + "+ in prose.\n"
    for fence in ("----", "....", "////", "++++"):
        controls[fence] = fence + "\n[.rule-id]\n[.specitem]\n[.boundary-pointer]\n" + fence + "\n\n" + item
    for name, text in controls.items():
        result = check({**good, page: text}.items())
        if not result["ok"] or result["specitems_total"] != 1:
            raise ValueError(f"Valid control failed: {name}, {result}")
    invalid = {}
    def reject(name, text, path=page):
        if name in invalid or text == good.get(path):
            raise ValueError(f"Invalid test definition: {name}")
        invalid[name] = {**good, path: text}
    reject("missing ID", item[len(prefix):])
    reject("duplicate ID", prefix + item)
    reject("ID inside body", item.replace("Statement.", prefix))
    reject("wrong target", item.replace("<<req-sample", "<<req-other"))
    reject("wrong revision", item.replace("126;1", "126;2"))
    reject("unescaped tilde", item.replace("&#126;", "~"))
    reject("missing anchor", item.replace("[[req-sample]]\n", ""))
    reject("stale caption", item + "\n.Table (informative)\n")
    reject("stale guide", "Reading guide (informative): text\n\n" + item)
    for token in ("informative summary", "informative index", "informative lookup",
                  "informative visual view", "informative field summary", "part of this rule",
                  "shared definition", "non-normative"):
        reject(token, item + f"\n.Table ({token})\n")
    reject("indented role", " " + item)
    reject("indented macro", item.replace(macro, " " + macro))
    reject("missing separator", item.replace("\n\n", "\n"))
    reject("extra separator", item.replace("\n\n", "\n\n\n"))
    reject("caption on ID", ".Caption\n" + item)
    reject("attached prose", "Prose\n" + item)
    reject("no delimiters", item.replace("--\n", ""))
    reject("missing opener", item.replace("--\n", "", 1))
    reject("missing closer", item[:-3])
    reject("extra closer", item + "--\n")
    reject("nested header", item.replace("Statement.", header))
    reject("hidden next item", item[:-3] + item[len(prefix):].replace("sample", "other"))
    reject("unterminated fence", item + "----\n" + item[len(prefix):])
    reject("orphan macro", item + "\n" + macro)
    reject("inline orphan macro", item + "\nDuplicate " + macro)
    reject("extra role", item + "\n[.rule-id.extra]\n" + macro)
    reject("role alias", item.replace(".rule-id", 'role="rule-id"'))
    reject("bad item role", item.replace(".specitem", ".specitemOops"))
    reject("duplicate SID attribute", item.replace('oft-sid=', 'oft-sid="req~other~1",oft-sid='))
    reject("duplicate attribute", item.replace('oft-tags=', 'oft-tags="Other",oft-tags='))
    reject("unclosed quote", item.replace('comma"', "comma"))
    for bad in ("A.b", "a__b", "A", "a.b"):
        reject("invalid name " + bad, item.replace("sample", bad))
    reject("duplicate anchor", item + "\n" + item.replace("sample", "other").replace("req-other", "req-sample"))
    reject("duplicate SID", item + "\n" + item.replace("req-sample", "req-other"))
    reject("split guard", "ifdef::env-github[]\n" + prefix + "endif::[]\n" + item[len(prefix):])
    reject("guard in body", item.replace("Statement.", "ifdef::env-github[]\nStatement.") + "endif::[]")
    reject("bad revision", item.replace("sample~1", "sample~0").replace("126;1", "126;0"))
    reject("orphan role", item + "\n[.rule-id]\n")
    reject("missing SID", item.replace("oft-sid", "other"))
    reject("indented header", item.replace(header, " " + header))
    reject("indented anchor", item.replace("[[req-sample]]", " [[req-sample]]"))
    reject("retired item", item.replace("req~", "info~").replace("req&#", "info&#"))
    reject("retired tag", item.replace('"Test"', '"Test,BoundaryPointer"'))
    for path in POINTERS:
        reject("absent " + path, "", path)
        reject("duplicate " + path, good[path] + "\n" + good[path], path)
        reject("empty " + path, pointer(path, ""), path)
        reject("comment only " + path, pointer(path, "// " + link), path)
        reject("commented out " + path, "////\n" + good[path] + "////\n", path)
        reject("unterminated " + path, good[path][:-3], path)
        reject("wrong anchor " + path, good[path].replace(POINTERS[path], "other"), path)
    reject("relocated signpost", good[profile], root)
    reject("third signpost", item + "\n" + good[root])
    reject("conditional pointer", "ifdef::env-github[]\n" + good[root] + "endif::[]", root)
    reject("literal root link", pointer(root, "----\n" + link + "\n----"), root)
    reject("missing pointer opener", good[root].replace("--\n", "", 1), root)
    reject("extra pointer role", good[profile].replace(".boundary-pointer", ".boundary-pointer.extra"), profile)
    reject("wrong root link", good[root].replace("#safety-boundary", "#other"), root)
    reject("missing target", "== Missing\n", DESTINATION)
    reject("inactive target", "----\n" + good[DESTINATION] + "----\n", DESTINATION)
    for name, pages in invalid.items():
        result = check(pages.items())
        if result["ok"] or not any(v["file"] and v["line"] > 0 for v in result["violations"]):
            raise ValueError(f"Missed malformed input: {name}")
    return dict(ok=True, controls=list(controls), rejected=list(invalid))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", default=".")
    parser.add_argument("--require-zero", action="store_true", help="Fail on any violation (default)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true", help="Run in-memory regression tests only")
    args = parser.parse_args()
    if args.self_test:
        result = self_test()
        print(json.dumps(result) if args.json else
              f"Passed {len(result['controls'])} controls, rejected {len(result['rejected'])} mutations")
        return 0

    def pages():
        for rel in _collect_adoc_files(args.tree):
            with open(os.path.join(args.tree, rel), encoding="utf-8") as stream:
                yield rel, stream.read()
    result = check(pages())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("A3d parity: files={files_scanned}, specitems={specitems_total}, "
              "violations={violations_count}".format(**result))
        for v in result["violations"]:
            print("  ERROR [{rule}] {file}:{line}: {message}".format(**v))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
