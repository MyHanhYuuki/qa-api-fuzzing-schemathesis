"""PR-1 (TC-002): filtering by a price range returns only products whose price lies in the range, on every page.

Input: a range [low, high] in whole units 0–200 (between=price,<low>,<high>, the filter of the Toolshop web shop) and
a page 1–3. Bounds are inclusive (Q2 of the example feature). The property holds vacuously on an empty page ("the
filter always returns nothing" would pass it), so test_pr1_range_has_products checks the whole range has products."""
import pytest
from hypothesis import assume, given, note, strategies as st


@pytest.mark.tc("TC-002")
@pytest.mark.version("with-bugs")
@given(low=st.integers(min_value=0, max_value=200), width=st.integers(min_value=0, max_value=100),
       page=st.integers(min_value=1, max_value=3))
def test_pr1_prices_inside_range(api, low, width, page):
    high = low + width
    r = api.get("/products", params={"between": f"price,{low},{high}", "page": page})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assume(page <= max(body.get("last_page") or 1, 1))
    prices = [float(p["price"]) for p in body["data"]]
    note(f"range=[{low}, {high}] page={page} prices={prices} total={body.get('total')}")
    assert all(low <= p <= high for p in prices), prices


@pytest.mark.tc("TC-002")
@pytest.mark.version("with-bugs")
def test_pr1_range_has_products(api):
    r = api.get("/products", params={"between": "price,0,200", "page": 1})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert (body.get("total") or 0) > 0 and body["data"], \
        f"khoảng giá 0–200 trả rỗng (total={body.get('total')}): PR-1 chỉ đúng một cách rỗng"
