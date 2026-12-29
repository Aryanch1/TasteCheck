"""Deterministic design checks.

Every rule is a plain pattern or measurement over source text. No model,
no network, no API key. A finding always carries the file, the line, the
rule id, a severity from P0 (blocking) to P3 (polish), the evidence, and
one concrete fix.
"""

import re
from html.parser import HTMLParser

RULES = {
    "purple-blue-gradient": ("P2", "quality", "Purple to blue gradient is the default agent look. Pick a hue from the product story instead."),
    "gradient-text": ("P2", "quality", "Gradient text rarely survives contrast checks. Use a solid color with real hierarchy."),
    "glass-blur": ("P3", "quality", "Heavy backdrop blur over busy backgrounds hurts readability. Use a solid surface."),
    "default-font-only": ("P3", "theming", "One default font for everything reads as unfinished. Pair a display face or set a clear scale."),
    "tiny-text": ("P1", "accessibility", "Text under 12 pixels is hard to read. Raise it to at least 12, ideally 14 or more."),
    "low-contrast": ("P0", "accessibility", "Text contrast is below 4.5 to 1. Darken the text or lighten the ground until it passes."),
    "gray-on-color": ("P2", "accessibility", "Gray text on a colored fill usually fails contrast. Use a tint of the fill or near black."),
    "cramped-padding": ("P2", "quality", "Padding under 6 pixels makes content feel squeezed. Give the box room to breathe."),
    "huge-radius-card": ("P3", "quality", "Very large corner radius on cards reads as a template. Match radius to the system scale."),
    "pill-everything": ("P3", "quality", "Pill shapes on many controls flatten hierarchy. Reserve pills for tags or one primary action."),
    "centered-everything": ("P3", "quality", "Centered text everywhere hides structure. Left align body copy and lists."),
    "skipped-heading": ("P1", "accessibility", "Heading levels jump, which breaks screen reader navigation. Step down one level at a time."),
    "multiple-h1": ("P2", "accessibility", "More than one top level heading confuses the outline. Keep one h1 per page."),
    "missing-alt": ("P1", "accessibility", "Image has no alt text. Describe it, or mark it decorative with empty alt."),
    "missing-lang": ("P1", "accessibility", "Page has no language attribute. Add lang so assistive tools pronounce correctly."),
    "missing-viewport": ("P1", "responsive", "No viewport meta tag, so phones render a shrunken desktop page. Add the viewport tag."),
    "missing-title": ("P2", "quality", "Page has no title element. Add a short descriptive title."),
    "outline-removed": ("P0", "accessibility", "Focus outline is removed with no visible replacement. Style :focus-visible instead."),
    "dead-link": ("P2", "quality", "Link points nowhere. Give it a real destination or use a button for actions."),
    "vague-link-text": ("P3", "accessibility", "Link text does not say where it goes. Name the destination in the link itself."),
    "lorem-ipsum": ("P2", "quality", "Placeholder Latin is still in the page. Write real copy or realistic sample data."),
    "slop-phrase": ("P3", "quality", "Generic marketing phrase. Say the specific thing the product does."),
    "emoji-icon": ("P3", "quality", "Emoji used as interface icon renders differently on every platform. Use a real icon set."),
    "nested-card": ("P2", "quality", "Card inside a card adds borders without meaning. Flatten one level or use spacing."),
    "icon-tile-heading": ("P3", "quality", "Rounded icon tile above every heading is a template tell. Vary the treatment or drop the tile."),
    "no-reduced-motion": ("P2", "accessibility", "Animation exists with no reduced motion handling. Add a prefers-reduced-motion block."),
    "fixed-wide-width": ("P1", "responsive", "Fixed width over 1200 pixels will overflow smaller screens. Use max-width with fluid sizing."),
    "small-tap-target": ("P1", "responsive", "Interactive height under 40 pixels is hard to tap. Aim for 44 pixels or more."),
    "tight-line-height": ("P2", "quality", "Line height under 1.3 crowds body text. Use about 1.5 for reading copy."),
    "long-line-length": ("P3", "quality", "Measure over 90 characters tires the eye. Cap text width near 65 characters."),
    "all-caps-block": ("P3", "quality", "Long all caps text is slow to read. Reserve caps for short labels."),
    "shadow-everywhere": ("P3", "quality", "Shadows on many elements flatten depth. Use elevation only where layers truly stack."),
}

SLOP_PHRASES = [
    "unlock the power", "seamless experience", "cutting edge", "cutting-edge",
    "revolutionize", "supercharge", "game changer", "game-changer",
    "welcome to our website", "in today's fast-paced", "elevate your",
    "take it to the next level", "harness the power", "delve into",
]

VAGUE_LINKS = {"click here", "here", "learn more", "read more", "more", "link"}

GRADIENT_HUES = (
    "purple", "violet", "indigo", "#6366f1", "#8b5cf6", "#a855f7", "#7c3aed",
    "#3b82f6", "#2563eb", "#60a5fa", "#4f46e5",
)

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]"
)

IGNORE_RE = re.compile(r"tastecheck-disable\s+([a-z0-9-]+)\s*:\s*(.+)")


class Finding:
    def __init__(self, rule, path, line, evidence):
        severity, category, fix = RULES[rule]
        self.rule = rule
        self.path = path
        self.line = line
        self.severity = severity
        self.category = category
        self.evidence = evidence.strip()[:160]
        self.fix = fix

    def to_dict(self):
        return {
            "rule": self.rule,
            "severity": self.severity,
            "category": self.category,
            "path": self.path,
            "line": self.line,
            "evidence": self.evidence,
            "fix": self.fix,
        }


def _hex_to_rgb(value):
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if len(value) != 6:
        return None
    try:
        return tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except ValueError:
        return None


def _luminance(rgb):
    def channel(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(foreground, background):
    fg = _hex_to_rgb(foreground)
    bg = _hex_to_rgb(background)
    if fg is None or bg is None:
        return None
    lum_fg = _luminance(fg)
    lum_bg = _luminance(bg)
    lighter = max(lum_fg, lum_bg)
    darker = min(lum_fg, lum_bg)
    return (lighter + 0.05) / (darker + 0.05)


class _StructureParser(HTMLParser):
    """Tracks heading order, images, links, and card nesting."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []
        self.images = []
        self.links = []
        self.nested_cards = []
        self._stack = []
        self._link = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        line = self.getpos()[0]
        classes = (attr.get("class") or "").split()
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append((int(tag[1]), line))
        if tag == "img":
            self.images.append((attr, line))
        if tag == "a":
            self._link = [attr.get("href") or "", "", line]
        is_card = any("card" in name for name in classes)
        if is_card and any(item[1] for item in self._stack):
            self.nested_cards.append(line)
        if tag not in ("img", "br", "hr", "input", "meta", "link"):
            self._stack.append((tag, is_card))

    def handle_endtag(self, tag):
        if tag == "a" and self._link is not None:
            self.links.append(tuple(self._link))
            self._link = None
        for index in range(len(self._stack) - 1, -1, -1):
            if self._stack[index][0] == tag:
                del self._stack[index:]
                break

    def handle_data(self, data):
        if self._link is not None:
            self._link[1] += data


def _css_blocks(text):
    """Yield (selector, body, start_line) for simple CSS rule blocks."""
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", text):
        selector = match.group(1).strip().splitlines()[-1].strip()
        start_line = text.count("\n", 0, match.start()) + 1
        yield selector, match.group(2), start_line


def _declaration(body, name):
    match = re.search(r"(?<![-\w])%s\s*:\s*([^;]+)" % re.escape(name), body)
    return match.group(1).strip() if match else None


def scan_text(text, path):
    """Return (findings, ignores) where ignores maps line to (rule, reason)."""
    findings = []
    lines = text.splitlines()
    lower = text.lower()
    is_html = "<html" in lower or "<body" in lower or path.endswith((".html", ".htm"))

    def add(rule, line, evidence):
        findings.append(Finding(rule, path, line, evidence))

    # Whole file checks
    if is_html:
        if not re.search(r"<html[^>]*\blang\s*=", lower):
            add("missing-lang", 1, "<html> without lang")
        if "name=\"viewport\"" not in lower and "name='viewport'" not in lower:
            add("missing-viewport", 1, "no viewport meta tag")
        if "<title" not in lower:
            add("missing-title", 1, "no title element")

    parser = _StructureParser()
    try:
        parser.feed(text)
    except Exception:
        parser = None
    if parser is not None:
        previous = 0
        h1_count = 0
        for level, line in parser.headings:
            if level == 1:
                h1_count += 1
                if h1_count > 1:
                    add("multiple-h1", line, "second h1 heading")
            if previous and level > previous + 1:
                add("skipped-heading", line, "heading jumps h%d to h%d" % (previous, level))
            previous = level
        for attr, line in parser.images:
            if "alt" not in attr:
                add("missing-alt", line, "img src=%s" % (attr.get("src") or ""))
        for href, label, line in parser.links:
            if href.strip() in ("", "#", "javascript:void(0)"):
                add("dead-link", line, "href=%r" % href)
            if label.strip().lower() in VAGUE_LINKS:
                add("vague-link-text", line, "link text %r" % label.strip())
        for line in parser.nested_cards:
            add("nested-card", line, "card nested inside card")

    # Count based tells
    pill_lines = [i + 1 for i, line in enumerate(lines)
                  if re.search(r"border-radius\s*:\s*(9999|999|100)px|border-radius\s*:\s*50%", line)]
    if len(pill_lines) >= 4:
        add("pill-everything", pill_lines[0], "%d pill radius declarations" % len(pill_lines))
    center_lines = [i + 1 for i, line in enumerate(lines) if "text-align: center" in line or "text-align:center" in line]
    if len(center_lines) >= 5:
        add("centered-everything", center_lines[0], "%d centered blocks" % len(center_lines))
    shadow_lines = [i + 1 for i, line in enumerate(lines) if "box-shadow" in line]
    if len(shadow_lines) >= 8:
        add("shadow-everywhere", shadow_lines[0], "%d box-shadow declarations" % len(shadow_lines))
    blur_lines = [i + 1 for i, line in enumerate(lines) if "backdrop-filter" in line]
    if len(blur_lines) >= 3:
        add("glass-blur", blur_lines[0], "%d backdrop blur declarations" % len(blur_lines))
    if ("@keyframes" in lower or "transition" in lower) and "prefers-reduced-motion" not in lower:
        line_no = next(i + 1 for i, line in enumerate(lines)
                       if "@keyframes" in line or "transition" in line)
        add("no-reduced-motion", line_no, "animation without reduced motion handling")
    fonts = set(re.findall(r"font-family\s*:\s*['\"]?([A-Za-z][A-Za-z ]+)", text))
    if fonts and len(fonts) == 1 and next(iter(fonts)).strip().lower() in ("inter", "roboto", "arial", "helvetica"):
        line_no = next(i + 1 for i, line in enumerate(lines) if "font-family" in line)
        add("default-font-only", line_no, "only font family is %s" % next(iter(fonts)).strip())

    # CSS block checks
    for selector, body, start_line in _css_blocks(text):
        color = _declaration(body, "color")
        background = _declaration(body, "background-color") or _declaration(body, "background")
        if color and background:
            color_hex = re.search(r"#[0-9a-fA-F]{3,6}", color)
            bg_hex = re.search(r"#[0-9a-fA-F]{3,6}", background)
            if color_hex and bg_hex:
                ratio = contrast_ratio(color_hex.group(0), bg_hex.group(0))
                if ratio is not None and ratio < 4.5:
                    add("low-contrast", start_line,
                        "%s color %s on %s is %.2f to 1" % (selector, color_hex.group(0), bg_hex.group(0), ratio))
                gray = color_hex.group(0).lower() in ("#6b7280", "#9ca3af", "#808080", "#777", "#777777", "#888", "#888888")
                if gray and bg_hex.group(0).lower() not in ("#fff", "#ffffff", "#000", "#000000"):
                    add("gray-on-color", start_line, "%s gray text on %s" % (selector, bg_hex.group(0)))
        if "icon" in selector and "border-radius" in body and ("background" in body):
            add("icon-tile-heading", start_line, "%s is a rounded icon tile" % selector)
        if re.search(r"(^|[.\s#])button\b|btn", selector):
            height = _declaration(body, "height")
            if height:
                match = re.match(r"(\d+(?:\.\d+)?)px", height)
                if match and float(match.group(1)) < 40:
                    add("small-tap-target", start_line, "%s height %s" % (selector, height))

    # Line checks
    for index, line in enumerate(lines):
        line_no = index + 1
        low = line.lower()
        if "linear-gradient" in low and sum(1 for hue in GRADIENT_HUES if hue in low) >= 2:
            add("purple-blue-gradient", line_no, line)
        if "background-clip: text" in low or "-webkit-background-clip: text" in low:
            add("gradient-text", line_no, line)
        match = re.search(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", low)
        if match and float(match.group(1)) < 12:
            add("tiny-text", line_no, line)
        match = re.search(r"(?<![-\w])padding\s*:\s*(\d+(?:\.\d+)?)px", low)
        if match and float(match.group(1)) < 6:
            add("cramped-padding", line_no, line)
        match = re.search(r"border-radius\s*:\s*(\d+(?:\.\d+)?)px", low)
        if match and float(match.group(1)) >= 28 and "card" in low:
            add("huge-radius-card", line_no, line)
        if re.search(r"outline\s*:\s*(none|0)\b", low) and ":focus" not in lower:
            add("outline-removed", line_no, line)
        if "lorem ipsum" in low:
            add("lorem-ipsum", line_no, line)
        for phrase in SLOP_PHRASES:
            if phrase in low:
                add("slop-phrase", line_no, line)
                break
        if is_html and EMOJI_RE.search(line) and ("<button" in low or "<a " in low or "<h" in low or "<li" in low):
            add("emoji-icon", line_no, line)
        match = re.search(r"(?<![-\w])width\s*:\s*(\d{4,})px", low)
        if match and int(match.group(1)) > 1200 and "max-width" not in low:
            add("fixed-wide-width", line_no, line)
        match = re.search(r"line-height\s*:\s*(\d+(?:\.\d+)?)\s*(;|})", low)
        if match and float(match.group(1)) < 1.3 and ("body" in low or "p" in low or "font-size" in low):
            add("tight-line-height", line_no, line)
        match = re.search(r"max-width\s*:\s*(\d+(?:\.\d+)?)ch", low)
        if match and float(match.group(1)) > 90:
            add("long-line-length", line_no, line)
        text_only = re.sub(r"<[^>]+>", "", line).strip()
        if len(text_only) >= 60 and text_only == text_only.upper() and any(c.isalpha() for c in text_only):
            add("all-caps-block", line_no, line)

    # Inline ignores: a comment on the same line or the line above waives
    # one rule for that finding. Unused waivers are reported back so they
    # can be cleaned up instead of silently swallowing future findings.
    ignores = []
    for index, line in enumerate(lines):
        match = IGNORE_RE.search(line)
        if match:
            ignores.append({"rule": match.group(1), "reason": match.group(2).strip(),
                            "line": index + 1, "used": False})
    kept = []
    for finding in findings:
        waived = False
        for ignore in ignores:
            if ignore["rule"] == finding.rule and ignore["line"] in (finding.line, finding.line - 1):
                ignore["used"] = True
                waived = True
                break
        if not waived:
            kept.append(finding)
    kept.sort(key=lambda item: (item.severity, item.path, item.line, item.rule))
    return kept, ignores


SEVERITY_POINTS = {"P0": 15, "P1": 8, "P2": 4, "P3": 2}


def score(findings):
    points = 100 - sum(SEVERITY_POINTS[item.severity] for item in findings)
    return max(0, points)


def grade(points):
    if points >= 90:
        return "Ship ready"
    if points >= 75:
        return "Close, polish the list"
    if points >= 55:
        return "Needs a focused pass"
    return "Rework before shipping"
