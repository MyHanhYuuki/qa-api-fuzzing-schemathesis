"""PR-6 (TC-011): product search finds every product whose name has a word starting with the keyword and returns
only products whose name contains the keyword.

AC-7; rule of Q12: name only, case-insensitive; a meaningful keyword has at least 3 characters and is not an English
joining word. Soundness: every result name contains the keyword (a match inside a word is accepted, a match on the
description only is not). Completeness: every product of the catalogue (default listing plus rental listing) with a
name word starting with the keyword is in the result.
Input: a product of the default listing (index into the listing sorted by name, so a shrunk example holds no id), one
of its meaningful words, a prefix length ≥ 3 and a letter case. Runs on both versions.
test_pr6_catalogue_has_keywords is the data guard (no keyword would mean nothing is searched)."""
import pytest
from hypothesis import given, note, strategies as st

from catalog import all_pages, keywords_of, may_find, must_find

CASES = {"lower": str.lower, "upper": str.upper, "title": str.title}


@pytest.fixture(scope="module")
def catalogue(api):
    listing, first = all_pages(api, "/products")
    rentals, rfirst = all_pages(api, "/products", {"is_rental": "true"})
    # The expected set comes from the version under test: a listing that does not add up is a testware error, not a red
    # property (review of step 1, D-08).
    assert len(listing) == first["total"] and len(rentals) == rfirst["total"], "danh sách đọc được khác total"
    shop = sorted((p for p in listing if keywords_of(p["name"])), key=lambda p: p["name"])
    every = {p["id"]: p["name"] for p in listing + rentals}
    return shop, every


@pytest.mark.tc("TC-011")
@pytest.mark.version("with-bugs", "sprint5")
@given(data=st.data())
def test_pr6_search_matches_name_words(api, catalogue, data):
    shop, every = catalogue
    product = shop[data.draw(st.integers(min_value=0, max_value=len(shop) - 1), label="product")]
    word = data.draw(st.sampled_from(keywords_of(product["name"])), label="word")
    size = data.draw(st.integers(min_value=3, max_value=len(word)), label="prefix")
    keyword = CASES[data.draw(st.sampled_from(sorted(CASES)), label="case")](word[:size])
    found, _ = all_pages(api, "/products/search", {"q": keyword})
    got = {p["id"]: p["name"] for p in found}
    wrong = sorted(n for n in got.values() if not may_find(n, keyword))
    missing = sorted(n for i, n in every.items() if must_find(n, keyword) and i not in got)
    note(f"keyword={keyword!r} got={sorted(got.values())} wrong={wrong} missing={missing}")
    assert not wrong, f"kết quả không khớp từ khoá {keyword!r}: {wrong}"
    assert not missing, f"bỏ sót sản phẩm khớp từ khoá {keyword!r}: {missing}"


@pytest.mark.tc("TC-011")
@pytest.mark.version("with-bugs", "sprint5")
def test_pr6_catalogue_has_keywords(catalogue):
    shop, every = catalogue
    assert len(shop) >= 10 and len(every) >= len(shop), f"danh mục có {len(shop)} sản phẩm có từ khoá: PR-6 không thử được gì"
