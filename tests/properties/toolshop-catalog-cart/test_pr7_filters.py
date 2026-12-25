"""PR-7 (TC-012, TC-013): filters of the product listing return only products with the filtered attribute.

PR-7a (TC-012), AC-8 and Q9: is_rental=true returns only rental products, is_rental=false only products that are not
rented. PR-7b (TC-013), AC-8, Q10 and Q11: by_brand or by_category (leaf categories only) returns only products of that
brand or category, and no rental product (a filter narrows the default listing; rental products show only with
is_rental=true). Inputs by index into GET /brands, GET /categories of the seeded data and a page 1–3. Runs on both
versions. The data guards check each filter returns products for at least one value."""
import pytest
from hypothesis import assume, given, note, strategies as st

from catalog import brand_id, category_id, rental


@pytest.fixture(scope="module")
def values(api):
    brands = [b["id"] for b in api.get("/brands").json()]
    leaves = [c["id"] for c in api.get("/categories").json() if c.get("parent_id")]
    return {"by_brand": brands, "by_category": leaves}


def listing(api, params, page):
    r = api.get("/products", params={**params, "page": page})
    assert r.status_code == 200, f"{params} page {page}: {r.status_code} {r.text[:200]}"
    body = r.json()
    return body["data"], body


@pytest.mark.tc("TC-012")
@pytest.mark.version("with-bugs", "sprint5")
@given(flag=st.booleans(), page=st.integers(min_value=1, max_value=3))
def test_pr7a_rental_flag(api, flag, page):
    data, body = listing(api, {"is_rental": "true" if flag else "false"}, page)
    assume(page <= max(body.get("last_page") or 1, 1))
    wrong = [(p["name"], p.get("is_rental")) for p in data if rental(p) != flag]
    note(f"is_rental={flag} page={page} total={body.get('total')} wrong={wrong}")
    assert not wrong, f"is_rental={str(flag).lower()} trả sản phẩm sai hình thức thuê: {wrong}"


@pytest.mark.tc("TC-012")
@pytest.mark.version("with-bugs", "sprint5")
def test_pr7a_both_flags_have_products(api):
    for flag in ("true", "false"):
        data, body = listing(api, {"is_rental": flag}, 1)
        assert data, f"is_rental={flag} trả rỗng: PR-7a chỉ đúng một cách rỗng"


@pytest.mark.tc("TC-013")
@pytest.mark.version("with-bugs", "sprint5")
@given(kind=st.sampled_from(["by_brand", "by_category"]), index=st.integers(min_value=0, max_value=30),
       page=st.integers(min_value=1, max_value=3))
def test_pr7b_brand_and_category_filters(api, values, kind, index, page):
    value = values[kind][index % len(values[kind])]
    data, body = listing(api, {kind: value}, page)
    assume(page <= max(body.get("last_page") or 1, 1))
    attr = brand_id if kind == "by_brand" else category_id
    wrong = [p["name"] for p in data if attr(p) != value]
    rented = [p["name"] for p in data if rental(p)]
    note(f"{kind}=index {index % len(values[kind])} page={page} total={body.get('total')} wrong={wrong} rental={rented}")
    assert not wrong, f"{kind} trả sản phẩm khác giá trị lọc: {wrong}"
    assert not rented, f"{kind} trả sản phẩm cho thuê (không có ở danh sách mặc định): {rented}"


@pytest.mark.tc("TC-013")
@pytest.mark.version("with-bugs", "sprint5")
def test_pr7b_filters_have_products(api, values):
    for kind in ("by_brand", "by_category"):
        assert any(listing(api, {kind: v}, 1)[0] for v in values[kind]), f"{kind}: mọi giá trị trả rỗng: PR-7b chỉ đúng một cách rỗng"
