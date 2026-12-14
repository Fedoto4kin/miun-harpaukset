#!/usr/bin/env python3
"""
Automatic HTML cleanup for lessons (Module.html_content and GrammarComment.html_content).

Can be run standalone against a lessons fixture JSON without Django:
    python3 app/lessons/html_cleanup.py --dry-run --diff
    python3 app/lessons/html_cleanup.py --write

Or imported by the Django management command `clean_lessons_html`.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

# Safe named entities to decode into direct UTF-8 (preserving &nbsp;, &lt;, &gt;, &amp;, &quot;)
UTF8_ENTITIES = {
    "&auml;": "ä",
    "&Auml;": "Ä",
    "&ouml;": "ö",
    "&Ouml;": "Ö",
    "&scaron;": "š",
    "&Scaron;": "Š",
    "&aacute;": "á",
    "&Aacute;": "Á",
    "&iacute;": "í",
    "&Iacute;": "Í",
    "&ndash;": "–",
    "&mdash;": "—",
    "&laquo;": "«",
    "&raquo;": "»",
    "&ldquo;": "“",
    "&rdquo;": "”",
    "&frac12;": "½",
}
_ENTITY_RE = re.compile("|".join(re.escape(k) for k in UTF8_ENTITIES))

# Trailing empty paragraphs: <p>&nbsp;</p>, <p><br />&nbsp;</p>, <p> </p>
_TRAILING_EMPTY_P_RE = re.compile(
    r"(?:\s*<p(?:\s+[^>]*)?>(?:\s|&nbsp;|<br\s*/?>)*</p>\s*)+$",
    re.IGNORECASE,
)

# Soft hyphens
_SHY_RE = re.compile(r"&shy;|\u00ad", re.IGNORECASE)

# <strong><img ...></strong> (possibly nested <strong><strong><img></strong></strong>)
_STRONG_IMG_RE = re.compile(
    r"(?:<strong>\s*)+(<img\b[^>]*>)(?:\s*</strong>)+",
    re.IGNORECASE,
)

# Adjacent duplicate <strong><strong>...</strong></strong>
_DOUBLE_STRONG_OPEN_RE = re.compile(r"<strong>\s*<strong>", re.IGNORECASE)
_DOUBLE_STRONG_CLOSE_RE = re.compile(r"</strong>\s*</strong>", re.IGNORECASE)

# Word split across identical styled spans: e.g. Smirn</strong></span><span style="font-size:1.25em;"><strong>ovin
_SPLIT_STRONG_SPAN_RE = re.compile(
    r"(<span\s+style=\"([^\"]+)\">\s*<strong>)([^<]+)(</strong>\s*</span>)"
    r"<span\s+style=\"\2\">\s*<strong>([^<]+)</strong>\s*</span>",
    re.IGNORECASE,
)

# 1x1 spacer GIF from Word/CKEditor paste
_SPACER_IMG_RE = re.compile(
    r"<img\b(?=[^>]*\bwidth=\"1\")(?=[^>]*\bheight=\"1\")[^>]*>",
    re.IGNORECASE,
)

# Word language wrapper spans and bare <span>...</span> without attributes
_WORD_LANG_SPAN_RE = re.compile(
    r"<span(?:\s+lang=\"[^\"]+\")?>(.*?)</span>",
    re.IGNORECASE | re.DOTALL,
)

# Stray PDF page number in GC L6.7: (<i>tei</i>-) 79 &lsquo;вы&rsquo;
_STRAY_PAGE_79_RE = re.compile(
    r"(\((?:<em>|<i>)?tei(?:</em>|</i>)?-\))\s+79\s+(&lsquo;|‘)"
)

# Style block protection (e.g. L9.14 CSS quiz)
_STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>.*?</style>", re.IGNORECASE | re.DOTALL)

# <figure class="table"...>...</figure> protection for CKEditor 5 tables
_FIGURE_TABLE_OPEN_RE = re.compile(
    r"(<figure\b[^>]*\bclass=\"[^\"]*\btable\b[^\"]*\"[^>]*>\s*)(<table\b[^>]*>)",
    re.IGNORECASE,
)


@dataclass
class ChangeRecord:
    model: str
    pk: int
    label: str
    before: str
    after: str
    counts: Counter


def _decode_utf8_entities(text: str, counts: Counter) -> str:
    def repl(match: re.Match) -> str:
        counts["utf8_entities"] += 1
        return UTF8_ENTITIES[match.group(0)]

    return _ENTITY_RE.sub(repl, text)


def _strip_style_props(style: str, predicate) -> str:
    kept = []
    for part in style.split(";"):
        part_s = part.strip()
        if not part_s:
            continue
        if ":" in part_s:
            prop, val = part_s.split(":", 1)
            if predicate(prop.strip().lower(), val.strip().lower()):
                continue
        kept.append(part_s)
    return "; ".join(kept) + (";" if kept else "")


def _clean_table_tag(
    tag: str, inside_figure: bool, has_images: bool, counts: Counter
) -> str:
    orig = tag

    # Extract align attribute
    align_val = None
    align_m = re.search(r'\s+align=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
    if align_m:
        align_val = align_m.group(2).strip().lower()
        tag = tag[: align_m.start()] + tag[align_m.end() :]
        counts["table_legacy_attrs"] += 1

    # Remove HTML4 table attributes: border, cellpadding, cellspacing
    for attr in ("border", "cellpadding", "cellspacing"):
        new_tag, n = re.subn(
            rf'\s+{attr}=(["\'])[^"\']*\1', "", tag, flags=re.IGNORECASE
        )
        if n:
            tag = new_tag
            counts["table_legacy_attrs"] += n

    # Inspect/update class attribute
    class_m = re.search(r'\bclass=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
    classes = class_m.group(2).split() if class_m else []
    classes_changed = False

    if not inside_figure:
        if not classes:
            classes = ["table", "table-borderless"]
            classes_changed = True
            counts["table_added_class"] += 1
        elif "table" not in classes and any(
            c in classes for c in ("table-bordered", "table-borderless", "table-info")
        ):
            classes.insert(0, "table")
            classes_changed = True
            counts["table_added_class"] += 1

    if align_val == "center" and "mx-auto" not in classes and not inside_figure:
        classes.append("mx-auto")
        classes_changed = True
        counts["table_mx_auto"] += 1

    if classes_changed:
        cls_str = f'class="{" ".join(classes)}"'
        if class_m:
            tag = tag[: class_m.start()] + cls_str + tag[class_m.end() :]
        else:
            tag = re.sub(r"^<table\b", f"<table {cls_str}", tag, count=1)

    # Make fixed pixel width responsive: width: Npx -> width: 100%; max-width: Npx
    # Skip clamping max-width on tables containing <img> (e.g. L8.3, L9.14), where
    # nominal CKEditor width was smaller than the sum of image widths inside cells.
    if not has_images:
        tag = _make_px_width_responsive(tag, counts, "table_responsive_width")

    # Normalize extra whitespace inside <table ...>
    tag = re.sub(r"\s+>", ">", tag)
    tag = re.sub(r"\s{2,}", " ", tag)
    return tag if tag != orig else orig


def _make_px_width_responsive(tag: str, counts: Counter, counter_key: str) -> str:
    style_m = re.search(r'\bstyle=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
    if not style_m:
        return tag
    style_val = style_m.group(2)
    parts = [p.strip() for p in style_val.split(";") if p.strip()]
    has_max_width = any(
        p.split(":", 1)[0].strip().lower() == "max-width" for p in parts if ":" in p
    )
    new_parts = []
    width_converted = False
    for p in parts:
        if ":" in p:
            prop, val = p.split(":", 1)
            prop_l = prop.strip().lower()
            val_s = val.strip()
            if (
                prop_l == "width"
                and re.fullmatch(r"\d+(?:\.\d+)?px", val_s, re.IGNORECASE)
                and not has_max_width
            ):
                new_parts.append("width: 100%")
                new_parts.append(f"max-width: {val_s}")
                width_converted = True
                continue
        new_parts.append(p)
    if width_converted:
        new_style = "; ".join(new_parts) + ";"
        tag = tag[: style_m.start()] + f'style="{new_style}"' + tag[style_m.end() :]
        counts[counter_key] += 1
    return tag


def _table_ranges(text: str) -> list[tuple[int, int]]:
    """Return (start, end) character ranges of top-level <table>...</table> blocks."""
    tokens = list(re.finditer(r"<(/?)table\b[^>]*>", text, re.IGNORECASE))
    ranges: list[tuple[int, int]] = []
    depth = 0
    start = 0
    for tok in tokens:
        if tok.group(1) == "":
            if depth == 0:
                start = tok.start()
            depth += 1
        else:
            if depth > 0:
                depth -= 1
                if depth == 0:
                    ranges.append((start, tok.end()))
    return ranges


def _clean_tables(text: str, counts: Counter) -> str:
    # Make fixed pixel width responsive on CKEditor 5 <figure class="table" style="width:Npx;">
    text = re.sub(
        r'<figure\b[^>]*\bclass="[^"]*\btable\b[^"]*"[^>]*>',
        lambda m: _make_px_width_responsive(
            m.group(0), counts, "figure_table_responsive_width"
        ),
        text,
        flags=re.IGNORECASE,
    )

    # Mark tables directly inside <figure class="table">
    protected_spans: set[int] = set()
    for m in _FIGURE_TABLE_OPEN_RE.finditer(text):
        protected_spans.add(m.start(2))

    # Determine which <table> start offsets have an <img> inside their block
    tbl_ranges = _table_ranges(text)

    def has_img_for_pos(pos: int) -> bool:
        for s, e in tbl_ranges:
            if s <= pos < e:
                return "<img" in text[s:e].lower()
        return False

    def repl(match: re.Match) -> str:
        inside_fig = match.start() in protected_spans
        return _clean_table_tag(
            match.group(0),
            inside_figure=inside_fig,
            has_images=has_img_for_pos(match.start()),
            counts=counts,
        )

    return re.sub(r"<table\b[^>]*>", repl, text, flags=re.IGNORECASE)


def _clean_img_tag(tag: str, counts: Counter) -> str:
    orig = tag

    # Ensure class="img-fluid"
    class_m = re.search(r'\bclass=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
    if class_m:
        classes = class_m.group(2).split()
        if "img-fluid" not in classes:
            classes.append("img-fluid")
            tag = (
                tag[: class_m.start()]
                + f'class="{" ".join(classes)}"'
                + tag[class_m.end() :]
            )
            counts["img_fluid"] += 1
    else:
        tag = re.sub(r"^<img\b", '<img class="img-fluid"', tag, count=1)
        counts["img_fluid"] += 1

    # Convert fixed height: Mpx alongside width: Npx -> height: auto; max-width: 100%
    style_m = re.search(r'\bstyle=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
    if style_m:
        style_val = style_m.group(2)
        parts = [p.strip() for p in style_val.split(";") if p.strip()]
        prop_names = {p.split(":", 1)[0].strip().lower() for p in parts if ":" in p}
        has_px_width = any(
            ":" in p
            and p.split(":", 1)[0].strip().lower() == "width"
            and re.fullmatch(
                r"\d+(?:\.\d+)?px", p.split(":", 1)[1].strip(), re.IGNORECASE
            )
            for p in parts
        )
        new_parts = []
        changed = False
        for p in parts:
            if ":" in p:
                prop, val = p.split(":", 1)
                prop_l = prop.strip().lower()
                val_s = val.strip()
                if (
                    prop_l == "height"
                    and has_px_width
                    and re.fullmatch(r"\d+(?:\.\d+)?px", val_s, re.IGNORECASE)
                ):
                    new_parts.append("height: auto")
                    changed = True
                    continue
            new_parts.append(p)
        if has_px_width and "max-width" not in prop_names:
            new_parts.append("max-width: 100%")
            changed = True
        if changed:
            new_style = "; ".join(new_parts) + ";"
            tag = tag[: style_m.start()] + f'style="{new_style}"' + tag[style_m.end() :]
            counts["img_responsive_style"] += 1

    return tag if tag != orig else orig


def _clean_images(text: str, counts: Counter) -> str:
    # Do not add img-fluid / max-width:100% to <img> inside <table> cells:
    # under table-layout:auto, max-width:100% makes cell min-content shrink to 0
    # and crushes images inside multi-column tables (e.g. L9.14 quiz, L8.3, L5.7).
    tbl_ranges = _table_ranges(text)

    def inside_table(pos: int) -> bool:
        return any(s <= pos < e for s, e in tbl_ranges)

    return re.sub(
        r"<img\b[^>]*>",
        lambda m: (
            m.group(0)
            if inside_table(m.start())
            else _clean_img_tag(m.group(0), counts)
        ),
        text,
        flags=re.IGNORECASE,
    )


def _protect_style_blocks(text: str) -> tuple[str, list[str]]:
    blocks: list[str] = []

    def repl(match: re.Match) -> str:
        idx = len(blocks)
        blocks.append(match.group(0))
        return f"__STYLE_BLOCK_{idx}__"

    return _STYLE_BLOCK_RE.sub(repl, text), blocks


def _restore_style_blocks(text: str, blocks: list[str]) -> str:
    for idx, block in enumerate(blocks):
        text = text.replace(f"__STYLE_BLOCK_{idx}__", block)
    return text


def clean_module_html(html: str) -> tuple[str, Counter]:
    """Clean a single Module.html_content string."""
    counts: Counter = Counter()
    if not html or "[[widget:" in html:
        return html, counts

    text, style_blocks = _protect_style_blocks(html)

    # 1. Remove soft hyphens
    text, n = _SHY_RE.subn("", text)
    if n:
        counts["soft_hyphens"] += n

    # 2. Remove trailing empty paragraphs
    text, n = _TRAILING_EMPTY_P_RE.subn("", text)
    if n:
        counts["trailing_empty_p"] += n

    # 3. Clean broken wrappers: <strong><img></strong>, nested <strong>, split word spans
    text, n = _STRONG_IMG_RE.subn(r"\1", text)
    if n:
        counts["strong_around_img"] += n

    # Fix nested <strong><strong>...</strong></strong> (e.g. L8.11)
    if _DOUBLE_STRONG_OPEN_RE.search(text) and _DOUBLE_STRONG_CLOSE_RE.search(text):
        text, n1 = _DOUBLE_STRONG_OPEN_RE.subn("<strong>", text)
        text, n2 = _DOUBLE_STRONG_CLOSE_RE.subn("</strong>", text)
        counts["nested_strong"] += max(n1, n2)

    # Also handle <strong><span ...><strong>...</strong></span></strong> (e.g. L8.11)
    text, n = re.subn(
        r"<strong>\s*(<span\b[^>]*>)\s*<strong>(.*?)</strong>\s*(</span>)\s*</strong>",
        r"<strong>\1\2\3</strong>",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if n:
        counts["nested_strong"] += n

    # Merge split word spans like Smirn</strong></span><span ...><strong>ovin
    text, n = _SPLIT_STRONG_SPAN_RE.subn(r"\1\3\5\4", text)
    if n:
        counts["split_word_span"] += n

    # 4. Decode safe UTF-8 entities
    text = _decode_utf8_entities(text, counts)

    # 5. Normalize soft sign in modules: &rsquo; and U+2019 (’) -> ʼ (U+02BC)
    if "&rsquo;" in text:
        n = text.count("&rsquo;")
        text = text.replace("&rsquo;", "ʼ")
        counts["soft_sign_module"] += n
    if "’" in text:
        n = text.count("’")
        text = text.replace("’", "ʼ")
        counts["soft_sign_module"] += n

    # 6. Clean <table> attributes, classes, and responsive widths
    text = _clean_tables(text, counts)

    # 7. Make <img> responsive
    text = _clean_images(text, counts)

    text = _restore_style_blocks(text, style_blocks)
    return text, counts


def _unwrap_hard_br_paragraphs(text: str, counts: Counter) -> str:
    """
    Unwrap hard-wrapped prose paragraphs with line-break <br /> inside <p> (e.g. GC L10.3).
    Leaves list-like/example paragraphs (lines ending with ';' or containing ':' prefixes) intact.
    """

    def clean_p(match: re.Match) -> str:
        open_tag, body, close_tag = match.group(1), match.group(2), match.group(3)
        br_count = len(re.findall(r"<br\s*/?>", body, re.IGNORECASE))
        if br_count < 4:
            return match.group(0)
        # Heuristic: skip list/example paragraphs (dash-prefixed lines or lines ending with ';'/',' )
        lines = re.split(r"<br\s*/?>", body, flags=re.IGNORECASE)
        non_empty = [ln.strip() for ln in lines if ln.strip()]
        if not non_empty:
            return match.group(0)
        list_like = sum(
            1
            for ln in non_empty
            if ln.endswith((";", ",")) or re.match(r"^(?:&ndash;|–|-|•)\s+", ln)
        )
        if list_like >= 2:
            return match.group(0)
        # Require majority of breaks to be mid-sentence (line does not end with . ! ? : ;)
        mid_sentence = sum(
            1 for ln in non_empty[:-1] if not re.search(r"[.!?:;»’'\"0-9]$", ln)
        )
        if mid_sentence < len(non_empty) * 0.5:
            return match.group(0)

        # Double <br><br> becomes paragraph split; single <br> becomes space
        paragraphs = re.split(r"\s*<br\s*/?>\s*<br\s*/?>\s*", body, flags=re.IGNORECASE)
        rebuilt = []
        for para in paragraphs:
            joined = re.sub(r"\s*<br\s*/?>\s*", " ", para, flags=re.IGNORECASE).strip()
            if joined:
                rebuilt.append(f"{open_tag}{joined}{close_tag}")
        counts["gc_unwrapped_br"] += br_count
        return "\r\n\r\n".join(rebuilt)

    return re.sub(
        r"(<p(?:\s+[^>]*)?>)(.*?)(</p>)",
        clean_p,
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )


def _normalize_gc_soft_signs_and_quotes(text: str, counts: Counter) -> str:
    """
    Context-aware normalization in GrammarComment:
    - Karelian soft sign (&rsquo; / &#39;) -> ʼ (U+02BC)
    - ASCII translation quotes &#39;...&#39; -> ‘...’
    - Remaining &lsquo; / &rsquo; -> ‘ / ’ (UTF-8)
    """
    # 1. &#39; immediately after a Latin/Karelian letter -> soft sign ʼ (Pʼotr, gosʼtʼat, poisʼ, Lihoslavlʼan)
    text, n = re.subn(r"([A-Za-zäöÄÖšŠžŽčČ])&#39;", r"\1ʼ", text)
    if n:
        counts["soft_sign_gc"] += n

    # 2. Remaining paired &#39;...&#39; (translations in L4.4, L6.8) -> ‘...’
    text, n = re.subn(r"&#39;([^<>&]*?)&#39;", r"‘\1’", text)
    if n:
        counts["gc_ascii_quotes"] += n

    # 3. Soft sign &rsquo; or U+2019 in explicit mentions ("знака ’", "знака смягчения ’")
    text, n = re.subn(
        r"(знака(?:\s+смягчения)?\s+)(?:&rsquo;|’)",
        r"\1ʼ",
        text,
        flags=re.IGNORECASE,
    )
    if n:
        counts["soft_sign_gc"] += n

    # 4. Soft sign &rsquo; or U+2019 immediately after a Latin/Karelian letter (possibly across </em><em>)
    text, n = re.subn(
        r"([A-Za-zäöÄÖšŠžŽčČ])((?:</(?:em|strong)>)*(?:<(?:em|strong)>)*)(?:&rsquo;|’)",
        r"\1\2ʼ",
        text,
    )
    if n:
        counts["soft_sign_gc"] += n

    # 5. Decode remaining &lsquo; / &rsquo; to UTF-8 typographic single quotes ‘ / ’
    if "&lsquo;" in text:
        counts["utf8_entities"] += text.count("&lsquo;")
        text = text.replace("&lsquo;", "‘")
    if "&rsquo;" in text:
        counts["utf8_entities"] += text.count("&rsquo;")
        text = text.replace("&rsquo;", "’")

    return text


def clean_grammar_comment_html(html: str) -> tuple[str, Counter]:
    """Clean a single GrammarComment.html_content string."""
    counts: Counter = Counter()
    if not html:
        return html, counts

    text = html

    # 1. Remove 1x1 spacer GIF (and any empty <strong>/<b> wrapper around it)
    text, n = re.subn(
        r"(?:<(?:strong|b)>\s*)?" + _SPACER_IMG_RE.pattern + r"(?:\s*</(?:strong|b)>)?",
        "",
        text,
        flags=re.IGNORECASE,
    )
    if n:
        counts["gc_spacer_gif"] += n

    # 2. Remove stray PDF page number 79 in GC L6.7
    text, n = _STRAY_PAGE_79_RE.subn(r"\1 \2", text)
    if n:
        counts["gc_stray_page_num"] += n

    # 3. Remove soft hyphens and trailing empty paragraphs
    text, n = _SHY_RE.subn("", text)
    if n:
        counts["soft_hyphens"] += n

    text, n = _TRAILING_EMPTY_P_RE.subn("", text)
    if n:
        counts["trailing_empty_p"] += n

    # 4. Unwrap Word <span lang="en-US|fi-FI">...</span>
    while True:
        text, n = _WORD_LANG_SPAN_RE.subn(r"\1", text)
        if not n:
            break
        counts["gc_word_lang_span"] += n

    # 5. Replace <b>/<i> with <strong>/<em>
    text, n = re.subn(r"<(/?)b>", r"<\1strong>", text, flags=re.IGNORECASE)
    if n:
        counts["gc_b_to_strong"] += n // 2 or n
    text, n = re.subn(r"<(/?)i>", r"<\1em>", text, flags=re.IGNORECASE)
    if n:
        counts["gc_i_to_em"] += n // 2 or n

    # Merge adjacent </em><em> and </strong><strong> left behind after tag normalization
    text, n = re.subn(r"</em><em>", "", text, flags=re.IGNORECASE)
    if n:
        counts["gc_merged_adjacent_em"] += n
    text, n = re.subn(r"</strong><strong>", "", text, flags=re.IGNORECASE)
    if n:
        counts["gc_merged_adjacent_strong"] += n

    # 6. Strip inline margin-bottom: 13px / 0px on <p> and <li>
    def strip_mb(match: re.Match) -> str:
        tag = match.group(0)
        style_m = re.search(r'\s+style=(["\'])([^"\']*)\1', tag, re.IGNORECASE)
        if not style_m:
            return tag
        old_style = style_m.group(2)
        new_style = _strip_style_props(
            old_style,
            lambda prop, val: prop == "margin-bottom" and val in ("13px", "0px", "0"),
        )
        if new_style == old_style or (
            new_style.rstrip(";") == old_style.strip().rstrip(";")
        ):
            return tag
        counts["gc_margin_bottom"] += 1
        if new_style:
            return (
                tag[: style_m.start()] + f' style="{new_style}"' + tag[style_m.end() :]
            )
        return tag[: style_m.start()] + tag[style_m.end() :]

    text = re.sub(r"<(?:p|li)\b[^>]*>", strip_mb, text, flags=re.IGNORECASE)

    # 7. Unwrap hard line-wrapped <br /> in prose paragraphs (e.g. GC L10.3)
    text = _unwrap_hard_br_paragraphs(text, counts)

    # 8. Decode safe UTF-8 entities
    text = _decode_utf8_entities(text, counts)

    # 9. Context-aware soft sign & quotes normalization
    text = _normalize_gc_soft_signs_and_quotes(text, counts)

    # 10. Clean tables inside GCs (e.g. GC L11.7)
    text = _clean_tables(text, counts)

    return text, counts


def clean_fixture_objects(
    objects: list[dict],
) -> tuple[list[dict], list[ChangeRecord], Counter]:
    """Return cleaned copy of fixture objects, per-object ChangeRecords, and total counters."""
    lessons_num = {
        o["pk"]: o["fields"]["number"]
        for o in objects
        if o["model"] == "lessons.lesson"
    }
    mod_loc = {
        o[
            "pk"
        ]: f"L{lessons_num.get(o['fields']['lesson'], '?')}.{o['fields']['number']}"
        for o in objects
        if o["model"] == "lessons.module"
    }

    total_counts: Counter = Counter()
    changes: list[ChangeRecord] = []
    out: list[dict] = []

    for obj in objects:
        model = obj["model"]
        if model == "lessons.module":
            before = obj["fields"].get("html_content")
            if before:
                after, counts = clean_module_html(before)
                if after != before:
                    new_obj = {
                        **obj,
                        "fields": {**obj["fields"], "html_content": after},
                    }
                    out.append(new_obj)
                    total_counts.update(counts)
                    changes.append(
                        ChangeRecord(
                            model=model,
                            pk=obj["pk"],
                            label=mod_loc.get(obj["pk"], f"Module#{obj['pk']}"),
                            before=before,
                            after=after,
                            counts=counts,
                        )
                    )
                    continue
        elif model == "lessons.grammarcomment":
            before = obj["fields"].get("html_content")
            if before:
                after, counts = clean_grammar_comment_html(before)
                if after != before:
                    new_obj = {
                        **obj,
                        "fields": {**obj["fields"], "html_content": after},
                    }
                    out.append(new_obj)
                    total_counts.update(counts)
                    mod_pk = obj["fields"]["module"]
                    label = f"GC {mod_loc.get(mod_pk, f'Module#{mod_pk}')}"
                    changes.append(
                        ChangeRecord(
                            model=model,
                            pk=obj["pk"],
                            label=label,
                            before=before,
                            after=after,
                            counts=counts,
                        )
                    )
                    continue
        out.append(obj)

    return out, changes, total_counts


def format_diff(changes: list[ChangeRecord], limit: int | None = None) -> str:
    chunks = []
    for idx, ch in enumerate(changes):
        if limit is not None and idx >= limit:
            chunks.append(f"... ({len(changes) - limit} more changed records omitted)")
            break
        diff = difflib.unified_diff(
            ch.before.splitlines(),
            ch.after.splitlines(),
            fromfile=f"{ch.label} (pk={ch.pk}) before",
            tofile=f"{ch.label} (pk={ch.pk}) after",
            lineterm="",
            n=1,
        )
        chunks.append("\n".join(diff))
    return "\n\n".join(chunks)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Clean HTML in lessons fixture (Module + GrammarComment)."
    )
    parser.add_argument(
        "--fixture",
        default="app/lessons/fixtures/lessons.json",
        help="Path to lessons.json fixture",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Report changes without modifying the file (default)",
    )
    mode.add_argument(
        "--write",
        action="store_true",
        help="Write cleaned JSON back to the fixture file",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Print unified diff for changed records",
    )
    parser.add_argument(
        "--only",
        help="Filter diff output to labels containing this substring (e.g. 'L6.10' or 'GC L4.4')",
    )
    args = parser.parse_args(argv)

    path = Path(args.fixture)
    if not path.is_file():
        print(f"Fixture not found: {path}", file=sys.stderr)
        return 1

    with path.open(encoding="utf-8") as fh:
        objects = json.load(fh)

    cleaned, changes, totals = clean_fixture_objects(objects)

    mod_changes = sum(1 for c in changes if c.model == "lessons.module")
    gc_changes = sum(1 for c in changes if c.model == "lessons.grammarcomment")
    print(
        f"Changed records: {len(changes)} "
        f"(modules: {mod_changes}, grammar comments: {gc_changes})"
    )
    print("Rule counters:")
    for key, val in totals.most_common():
        print(f"  {key}: {val}")

    if args.diff:
        filtered = (
            [c for c in changes if args.only in c.label] if args.only else changes
        )
        print()
        print(format_diff(filtered))

    if args.write:
        with path.open("w", encoding="utf-8") as fh:
            json.dump(cleaned, fh, ensure_ascii=False, indent=4)
            fh.write("\n")
        print(f"\nWritten cleaned fixture to {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
