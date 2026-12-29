"""TasteCheck command line.

Exit codes follow a simple contract: 0 means clean or done, 2 means
findings were reported, 1 means a target could not be read. A clean scan
and an unreadable target never look the same.
"""

import argparse
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict

from .moves import MOVES, move_names, render_move
from .rules import RULES, grade, scan_text, score

SCANNABLE = (".html", ".htm", ".css", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte")
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "__pycache__", ".next"}


def collect_files(paths):
    files = []
    errors = []
    for path in paths:
        if os.path.isdir(path):
            for root, dirs, names in os.walk(path):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for name in sorted(names):
                    if name.endswith(SCANNABLE):
                        files.append(os.path.join(root, name))
        elif os.path.isfile(path):
            files.append(path)
        else:
            errors.append(path)
    return files, errors


def scan_paths(paths):
    files, errors = collect_files(paths)
    findings = []
    ignores = []
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError:
            errors.append(path)
            continue
        found, waivers = scan_text(text, path)
        findings.extend(found)
        for waiver in waivers:
            waiver = dict(waiver)
            waiver["path"] = path
            ignores.append(waiver)
    findings.sort(key=lambda item: (item.severity, item.path, item.line, item.rule))
    return files, findings, ignores, errors


def render_text(files, findings, ignores):
    lines = []
    points = score(findings)
    lines.append("TasteCheck score %d of 100: %s" % (points, grade(points)))
    lines.append("Scanned %d file(s), %d finding(s)." % (len(files), len(findings)))
    lines.append("")
    for item in findings:
        lines.append("%s %s %s:%d" % (item.severity, item.rule, item.path, item.line))
        lines.append("  %s" % item.evidence)
        lines.append("  Fix: %s" % item.fix)
    unused = [item for item in ignores if not item["used"]]
    if unused:
        lines.append("")
        lines.append("Unused waivers (they waive nothing and should be removed):")
        for item in unused:
            lines.append("  %s:%d %s: %s" % (item["path"], item["line"], item["rule"], item["reason"]))
    if not findings:
        lines.append("No findings. The checked files pass every rule.")
    return "\n".join(lines) + "\n"


def render_markdown(files, findings, ignores):
    points = score(findings)
    lines = ["# TasteCheck report", ""]
    lines.append("Score **%d of 100**: %s. Scanned %d file(s), %d finding(s)."
                 % (points, grade(points), len(files), len(findings)))
    lines.append("")
    if findings:
        lines.append("| Severity | Rule | Location | Fix |")
        lines.append("| --- | --- | --- | --- |")
        for item in findings:
            lines.append("| %s | %s | %s:%d | %s |"
                         % (item.severity, item.rule, item.path, item.line, item.fix))
    else:
        lines.append("No findings. The checked files pass every rule.")
    unused = [item for item in ignores if not item["used"]]
    if unused:
        lines.append("")
        lines.append("## Unused waivers")
        lines.append("")
        for item in unused:
            lines.append("* %s:%d %s: %s" % (item["path"], item["line"], item["rule"], item["reason"]))
    lines.append("")
    return "\n".join(lines)


def render_html(files, findings, ignores):
    points = score(findings)
    rows = []
    for item in findings:
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s:%d</td><td>%s</td><td>%s</td></tr>"
            % (item.severity, html.escape(item.rule), html.escape(item.path),
               item.line, html.escape(item.evidence), html.escape(item.fix)))
    body = "\n".join(rows) or "<tr><td colspan=\"5\">No findings.</td></tr>"
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TasteCheck report</title>
<style>
body { font-family: Georgia, serif; margin: 2rem auto; max-width: 72ch; padding: 0 1rem; line-height: 1.5; color: #1c1917; }
table { border-collapse: collapse; width: 100%%; }
th, td { border-bottom: 1px solid #d6d3d1; padding: 0.5rem; text-align: left; vertical-align: top; }
</style>
</head>
<body>
<h1>TasteCheck report</h1>
<p>Score <strong>%d of 100</strong>: %s. Scanned %d file(s), %d finding(s).</p>
<table>
<tr><th>Severity</th><th>Rule</th><th>Location</th><th>Evidence</th><th>Fix</th></tr>
%s
</table>
</body>
</html>
""" % (points, grade(points), len(files), len(findings), body)


def render_audit(files, findings, ignores):
    by_category = defaultdict(list)
    for item in findings:
        by_category[item.category].append(item)
    points = score(findings)
    lines = ["# Audit", ""]
    lines.append("Score **%d of 100**: %s." % (points, grade(points)))
    lines.append("")
    for category in ("accessibility", "responsive", "theming", "quality"):
        items = by_category.get(category, [])
        lines.append("## %s (%d)" % (category.title(), len(items)))
        lines.append("")
        if not items:
            lines.append("Nothing flagged in this category.")
        for item in items:
            lines.append("* %s %s at %s:%d. %s"
                         % (item.severity, item.rule, item.path, item.line, item.fix))
        lines.append("")
    return "\n".join(lines)


def extract_tokens(paths):
    files, errors = collect_files(paths)
    colors = Counter()
    fonts = Counter()
    spacing = Counter()
    radii = Counter()
    for path in files:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        colors.update(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", text))
        fonts.update(f.strip() for f in re.findall(r"font-family\s*:\s*([^;]+)", text))
        spacing.update(re.findall(r"(?:margin|padding)(?:-\w+)?\s*:\s*([^;]+)", text))
        radii.update(re.findall(r"border-radius\s*:\s*([^;]+)", text))
    return {
        "colors": dict(colors.most_common()),
        "fonts": dict(fonts.most_common()),
        "spacing": dict(spacing.most_common()),
        "radii": dict(radii.most_common()),
    }, errors


BRIEF_TEMPLATE = """# Product brief

## Who it is for

Name the audience in one sentence, with the situation they are in.

## The one job

State the single outcome this product must deliver, in plain words.

## Constraints

List platform, performance, brand, and deadline limits that are real.

## Voice

Describe how copy should sound, with one example sentence that fits.

## Success

Write the measurable result that means the work landed.
"""


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tastecheck",
                                     description="Design vocabulary and deterministic checks for agent built interfaces.")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("moves", help="List every design move")

    move_parser = sub.add_parser("move", help="Print the playbook for one move")
    move_parser.add_argument("name", choices=move_names())
    move_parser.add_argument("target", nargs="*", help="What the move applies to")

    for name in ("detect", "critique", "audit"):
        check = sub.add_parser(name, help="Scan files or folders")
        check.add_argument("paths", nargs="+")
        check.add_argument("--json", action="store_true", dest="as_json")
        check.add_argument("--markdown", action="store_true")
        check.add_argument("--html", action="store_true", dest="as_html")
        check.add_argument("--out", help="Write the report to this file instead of stdout")
        check.add_argument("--report-unused-ignores", action="store_true",
                           help="Fail when an inline waiver waives nothing")

    sub.add_parser("rules", help="List every detector rule")

    init_parser = sub.add_parser("init", help="Write a product brief template")
    init_parser.add_argument("--out", default="BRIEF.md")

    doc_parser = sub.add_parser("document", help="Capture the visual system from source files")
    doc_parser.add_argument("paths", nargs="+")
    doc_parser.add_argument("--out", default="STYLE.md")

    extract_parser = sub.add_parser("extract", help="Print design tokens as JSON")
    extract_parser.add_argument("paths", nargs="+")

    sub.add_parser("demo", help="Scan the bundled sloppy and clean examples")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "moves":
        by_category = defaultdict(list)
        for name in move_names():
            by_category[MOVES[name]["category"]].append(name)
        for category in ("Steer", "Review", "Finish", "Plan"):
            print("%s: %s" % (category, ", ".join(sorted(by_category[category]))))
        return 0

    if args.command == "move":
        sys.stdout.write(render_move(args.name, " ".join(args.target)))
        return 0

    if args.command == "rules":
        for rule in sorted(RULES):
            severity, category, fix = RULES[rule]
            print("%s %s (%s) %s" % (severity, rule, category, fix))
        return 0

    if args.command == "init":
        if os.path.exists(args.out):
            print("%s already exists, leaving it untouched." % args.out)
            return 0
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(BRIEF_TEMPLATE)
        print("Wrote %s" % args.out)
        return 0

    if args.command == "extract":
        tokens, errors = extract_tokens(args.paths)
        if errors:
            print("Could not read: %s" % ", ".join(errors), file=sys.stderr)
            return 1
        print(json.dumps(tokens, indent=2))
        return 0

    if args.command == "document":
        tokens, errors = extract_tokens(args.paths)
        if errors:
            print("Could not read: %s" % ", ".join(errors), file=sys.stderr)
            return 1
        lines = ["# Visual system", ""]
        for section in ("colors", "fonts", "spacing", "radii"):
            lines.append("## %s" % section.title())
            lines.append("")
            if tokens[section]:
                for value, count in tokens[section].items():
                    lines.append("* `%s` used %d time(s)" % (value, count))
            else:
                lines.append("None found in the scanned files.")
            lines.append("")
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        print("Wrote %s" % args.out)
        return 0

    if args.command == "demo":
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        examples = os.path.join(here, "examples")
        for name in ("sloppy.html", "clean.html"):
            path = os.path.join(examples, name)
            files, findings, ignores, errors = scan_paths([path])
            print("== %s ==" % name)
            sys.stdout.write(render_text(files, findings, ignores))
        return 0

    if args.command in ("detect", "critique", "audit"):
        files, findings, ignores, errors = scan_paths(args.paths)
        if errors:
            print("Could not read: %s" % ", ".join(errors), file=sys.stderr)
            return 1
        if args.as_json:
            payload = {
                "score": score(findings),
                "grade": grade(score(findings)),
                "files": files,
                "findings": [item.to_dict() for item in findings],
                "unused_ignores": [item for item in ignores if not item["used"]],
            }
            report = json.dumps(payload, indent=2) + "\n"
        elif args.command == "audit":
            report = render_audit(files, findings, ignores)
        elif args.as_html:
            report = render_html(files, findings, ignores)
        elif args.markdown or args.command == "critique":
            report = render_markdown(files, findings, ignores)
        else:
            report = render_text(files, findings, ignores)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(report)
            print("Wrote %s" % args.out)
        else:
            sys.stdout.write(report)
        unused = [item for item in ignores if not item["used"]]
        if findings or (args.report_unused_ignores and unused):
            return 2
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
