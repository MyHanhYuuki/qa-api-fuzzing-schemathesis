"""PR-3 (TC-010): the pages 1 → last_page of a product listing are a partition of the listing: together exactly `total`
products, no product on two pages, and last_page = ceil(total / per_page).

AC-6; pagination by `page` is required (Q14), pages outside 1 → last_page are not part of the property (Q13). Inputs:
an optional brand (index), a sort (none, price or name, asc or desc) and an optional price range. Runs on both versions.
test_pr3_listing_spans_pages is the data guard (a single page partitions trivially)."""
import pytest
from hypothesis import given, note, strategies as st

from catalog import all_pages

SORTS = [None, "price,asc", "price,desc", "name,asc", "name,desc"]


@pytest.fixture(scope="module")
def brands(api):
    r = api.get("/brands")
    assert r.status_code == 200, r.text[:200]
    return [b["id"] for b in r.json()]


@pytest.mark.tc("TC-010")
@pytest.mark.version("with-bugs", "sprint5")
@given(brand=st.none() | st.integers(min_value=0, max_value=50), sort=st.sampled_from(SORTS),
       price=st.none() | st.tuples(st.integers(min_value=0, max_value=100), st.integers(min_value=0, max_value=100)))
def test_pr3_pages_partition_the_listing(api, brands, brand, sort, price):
    params = {}
    if brand is not None:
        params["by_brand"] = brands[brand % len(brands)]
    if sort:
        params["sort"] = sort
    if price:
        params["between"] = f"price,{price[0]},{price[0] + price[1]}"
    items, first = all_pages(api, "/products", params)
    ids = [p["id"] for p in items]
    per_page, last, total = first.get("per_page"), first.get("last_page") or 1, first.get("total")
    note(f"params={params} total={total} per_page={per_page} last_page={last} got={len(ids)} unique={len(set(ids))}")
    assert len(ids) == len(set(ids)), "một sản phẩm nằm ở hai trang"
    assert len(ids) == total, f"hợp các trang {len(ids)} khác total {total}"
    if total:
        assert last == -(-total // per_page), f"last_page {last} khác ceil(total / per_page)"


@pytest.mark.tc("TC-010")
@pytest.mark.version("with-bugs", "sprint5")
def test_pr3_listing_spans_pages(api):
    r = api.get("/products", params={"page": 1})
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert (body.get("last_page") or 1) >= 2, f"danh sách chỉ có {body.get('last_page')} trang: PR-3 chỉ đúng một cách rỗng"
