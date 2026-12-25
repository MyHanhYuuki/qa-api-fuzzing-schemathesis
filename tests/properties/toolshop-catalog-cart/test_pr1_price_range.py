"""PR-1 (TC-002): filtering by a price range returns only products whose price lies in [low, high], on every page.

AC-3; bounds inclusive (Q2). Input: low 0–200, width 0–100 (whole units, between=price,<low>,<high>), page 1–6 (pages after last_page are discarded). Runs on
both versions (sprint5 is the control that the oracle can hold). test_pr1_range_has_products is the data guard: the
property holds vacuously when the filter always returns nothing."""
import pytest
from hypothesis import assume, given, note, strategies as st


@pytest.mark.tc("TC-002")
@pytest.mark.version("with-bugs", "sprint5")
@given(low=st.integers(min_value=0, max_value=200), width=st.integers(min_value=0, max_value=100),
       page=st.integers(min_value=1, max_value=6))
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
@pytest.mark.version("with-bugs", "sprint5")
def test_pr1_range_has_products(api):
    r = api.get("/products", params={"between": "price,0,200", "page": 1})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert (body.get("total") or 0) > 0 and body["data"], \
        f"khoảng giá 0–200 trả rỗng (total={body.get('total')}): PR-1 chỉ đúng một cách rỗng"
