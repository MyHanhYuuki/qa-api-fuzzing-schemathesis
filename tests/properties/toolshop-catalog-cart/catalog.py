"""Helpers shared by the property tests of toolshop-catalog-cart: read whole paginated listings, product attributes that
differ between the two versions (with-bugs: brand_id, category_id, is_rental 0/1; sprint5: nested brand / category,
ULID ids, is_rental true/false), and words of a product name. Reads only (GET)."""
import re

WORD = re.compile(r"[0-9a-z]+")
STOPWORDS = {"with", "and", "for", "the"}  # Q12: a meaningful keyword is not an English joining word


def all_pages(api, path, params=None, limit=40):
    """Every item of a paginated listing (pages 1 → last_page) and the first page body."""
    params = dict(params or {})
    first = api.get(path, params={**params, "page": 1})
    assert first.status_code == 200, f"{path} {params}: {first.status_code} {first.text[:200]}"
    body = first.json()
    items = list(body["data"])
    last = body.get("last_page") or 1
    assert last <= limit, f"{path} {params}: last_page={last}"
    for page in range(2, last + 1):
        r = api.get(path, params={**params, "page": page})
        assert r.status_code == 200, f"{path} {params} page {page}: {r.status_code} {r.text[:200]}"
        items += r.json()["data"]
    return items, body


def brand_id(p):
    return (p.get("brand") or {}).get("id", p.get("brand_id"))


def category_id(p):
    return (p.get("category") or {}).get("id", p.get("category_id"))


def rental(p):
    return bool(p.get("is_rental"))


def words(name):
    return WORD.findall(name.lower())


def keywords_of(name):
    """Words of a name a shopper may search for (Q12): at least 3 characters, not a joining word."""
    return [w for w in words(name) if len(w) >= 3 and w not in STOPWORDS]


def must_find(name, keyword):
    """Q12, completeness: a product whose name has a word starting with the keyword must be found (case-insensitive)."""
    k = keyword.lower()
    return any(w.startswith(k) for w in words(name))


def may_find(name, keyword):
    """Q12, soundness: a result must show the keyword in its name (substring, case-insensitive); a match inside a word
    (ham → Sledgehammer) is accepted, a match on the description only is not."""
    return keyword.lower() in name.lower()
