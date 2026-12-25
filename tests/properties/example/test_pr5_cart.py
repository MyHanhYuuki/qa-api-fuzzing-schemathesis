"""PR-5 (TC-003): the cart is a state machine; after every step the cart of the API equals a reference model.

Runs on sprint5 only (sprint5-with-bugs has no /carts; fuzz/scope.json declares TC-003 for sprint5, so a skip on another
version would make the run incomplete, never green: FG-13). Model (Q3, Q4 of the example feature): adding a product
already in the cart ADDS the quantities, setting the quantity replaces it, removing deletes the line; the total is
the sum of quantity × product.price of the answer and must equal the sum with the catalogue prices (the cart answer has
no total field). Products are the first five of GET /products, chosen by index so a shrunk sequence holds no ULID.
Mutation hook of NC-4: QA_NC=NC-4 makes the model wrong (adding replaces the quantity): the machine must fail with a
short sequence add → add of the same product."""
import os

import httpx
import pytest
from hypothesis import note, strategies as st
from hypothesis.stateful import RuleBasedStateMachine, initialize, invariant, precondition, rule

NC4 = os.environ.get("QA_NC") == "NC-4"
BASE = os.environ.get("TS_BASE", "")


class CartMachine(RuleBasedStateMachine):
    @initialize()
    def new_cart(self):
        self.c = httpx.Client(base_url=BASE, timeout=20)
        products = self.c.get("/products").json()["data"][:5]
        self.pids = [p["id"] for p in products]
        self.prices = {p["id"]: float(p["price"]) for p in products}
        r = self.c.post("/carts")
        assert r.status_code == 201, r.text[:200]
        self.cart = r.json()["id"]
        self.model = {}

    @rule(idx=st.integers(min_value=0, max_value=4), qty=st.integers(min_value=1, max_value=5))
    def add(self, idx, qty):
        pid = self.pids[idx]
        r = self.c.post(f"/carts/{self.cart}", json={"product_id": pid, "quantity": qty})
        assert r.status_code == 200, r.text[:200]
        self.model[pid] = qty if NC4 else self.model.get(pid, 0) + qty

    @precondition(lambda self: self.model)
    @rule(data=st.data(), qty=st.integers(min_value=1, max_value=10))
    def set_quantity(self, data, qty):
        pid = data.draw(st.sampled_from(sorted(self.model)))
        r = self.c.put(f"/carts/{self.cart}/product/quantity", json={"product_id": pid, "quantity": qty})
        assert r.status_code == 200, r.text[:200]
        self.model[pid] = qty

    @precondition(lambda self: self.model)
    @rule(data=st.data())
    def remove(self, data):
        pid = data.draw(st.sampled_from(sorted(self.model)))
        r = self.c.delete(f"/carts/{self.cart}/product/{pid}")
        assert r.status_code == 204, r.text[:200]
        del self.model[pid]

    @invariant()
    def matches_model(self):
        if not hasattr(self, "cart"):
            return
        items = self.c.get(f"/carts/{self.cart}").json()["cart_items"]
        got = {i["product_id"]: i["quantity"] for i in items}
        note(f"api={got} model={self.model}")
        assert got == self.model
        total = round(sum(i["quantity"] * float(i["product"]["price"]) for i in items), 2)
        assert total == round(sum(q * self.prices[p] for p, q in self.model.items()), 2)

    def teardown(self):
        if hasattr(self, "c"):
            self.c.close()


@pytest.fixture(autouse=True)
def _guarded(base_url):
    """TS_BASE goes through the target guard of tests/conftest.py before the machine sends anything."""
    assert BASE.rstrip("/") == base_url


test_pr5_cart_state_machine = pytest.mark.tc("TC-003")(pytest.mark.version("sprint5")(CartMachine.TestCase))
