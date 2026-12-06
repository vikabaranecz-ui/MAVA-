#!/usr/bin/env python3
"""Show 'from € XX / m²' on product pages and texture cards, from tools/prices.json.

Prices are per m², excl. VAT. A null price shows nothing. Re-runnable.
Usage: edit tools/prices.json, then  python3 tools/apply_prices.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRICES = json.loads((ROOT / "tools" / "prices.json").read_text())["prices"]
L = {
    "en": ("From", "/ m²", "excl. VAT", "from"),
    "nl": ("Vanaf", "/ m²", "excl. btw", "vanaf"),
    "fr": ("À partir de", "/ m²", "HTVA", "à partir de"),
}


def money(v, lang):
    s = str(int(v)) if float(v).is_integer() else f"{v:.2f}"
    return f"€ {s.replace('.', ',')}" if lang != "en" else f"€{s}"


def run():
    for lang, (frm, per, vat, frm_l) in L.items():
        for p in (ROOT / lang).rglob("*.html"):
            h = p.read_text(encoding="utf-8")
            orig = h
            h = re.sub(r'\s*<p class="(?:price|card__price)"[^>]*>.*?</p>', "", h)  # reset
            # product page: after the lead paragraph inside .pdp-info
            m = re.search(r'<button type="button" class="btn btn--solid" data-sample="([a-z-]+)"', h)
            if m and PRICES.get(m.group(1)) is not None and '<div class="pdp-actions">' in h:
                v = PRICES[m.group(1)]
                h = h.replace('<div class="pdp-actions">',
                              f'<p class="price">{frm} {money(v, lang)} {per}<small>{vat}</small></p>\n      <div class="pdp-actions">', 1)
            # cards: after card title
            def card(mm):
                block, slug = mm.group(0), mm.group(1)
                v = PRICES.get(slug)
                if v is None:
                    return block
                return re.sub(r'(<h3 class="card__title">.*?</h3>)',
                              lambda t: t.group(1) + f'<p class="card__price">{frm_l} {money(v, lang)} {per}</p>', block, count=1, flags=re.S)
            h = re.sub(r'<article class="card[^"]*"[^>]*>(?:(?!</article>).)*?data-sample="([a-z-]+)".*?</article>', card, h, flags=re.S)
            if h != orig:
                p.write_text(h, encoding="utf-8")
                print("updated", p.relative_to(ROOT))


if __name__ == "__main__":
    run()
