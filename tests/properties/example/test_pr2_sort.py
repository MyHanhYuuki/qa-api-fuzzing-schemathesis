"""PR-2 (TC-001): products sorted by price ascending never decrease, inside a page and across the page boundary.

Inputs: an optional brand (index into GET /brands of the seeded data) and a page 1–6. Mutation hook of NC-3:
QA_NC=NC-3 reverses the oracle (demands non-increasing prices), so the test must fail and Hypothesis must shrink to
a short example; run_tests.py removes QA_NC from the environment of a normal run. The property holds vacuously on an
empty list or a single page, so test_pr2_sorted_list_spans_pages checks the sorted list has data on two pages."""
import os

import pytest
from hypothesis import given, note, strategies as st

NC3 = os.environ.get("QA_NC") == "NC-3"


def ordered(a, b):
    return a >= b if NC3 else a <= b


@pytest.fixture(scope="module")
def brands(api):
    r = api.get("/brands")
    assert r.status_code == 200, r.text[:200]
    return [b["id"] for b in r.json()]


@pytest.mark.tc("TC-001")
@pytest.mark.version("with-bugs")
@given(brand=st.none() | st.integers(min_value=0, max_value=50), page=st.integers(min_value=1, max_value=6))
def test_pr2_price_ascending_across_pages(api, brands, brand, page):
    params = {"sort": "price,asc", "page": page}
    if brand is not None:
        params["by_brand"] = brands[brand % len(brands)]
    r = api.get("/products", params=params)
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    prices = [float(p["price"]) for p in body["data"]]
    note(f"page={page} params={params} prices={prices} last_page={body.get('last_page')}")
    assert all(ordered(a, b) for a, b in zip(prices, prices[1:])), prices
    if prices and page < body["last_page"]:
        nxt = api.get("/products", params={**params, "page": page + 1}).json()["data"]
        if nxt:
            assert ordered(prices[-1], float(nxt[0]["price"])), (prices[-1], nxt[0]["price"])


@pytest.mark.tc("TC-001")
@pytest.mark.version("with-bugs")
def test_pr2_sorted_list_spans_pages(api):
    r = api.get("/products", params={"sort": "price,asc", "page": 1})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert body["data"] and (body.get("last_page") or 1) >= 2, \
        f"danh sách sắp xếp có {len(body['data'])} sản phẩm, last_page={body.get('last_page')}: PR-2 chỉ đúng một cách rỗng"
