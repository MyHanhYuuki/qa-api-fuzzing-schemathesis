"""NC-1 spec mutation: a copy of the spec where the 200 response of GET /products/{productId} also requires a field the
API never sends (nc1_fake_field). The downloaded spec is never touched; only the copy is written.

The response schema is wrapped in allOf (the shared $ref schema stays as it is, other operations do not change)."""
import json
from pathlib import Path

PATH, METHOD = "/products/{productId}", "get"
EXPECTED = {("ST108", "GET /products/{productId}")}


def mutate(src, dst, broken=True):
    """Write a copy of src to dst; with broken=True the copy carries the fake required field."""
    d = json.loads(Path(src).read_text(encoding="utf-8"))
    if broken:
        content = d["paths"][PATH][METHOD]["responses"]["200"]["content"]["application/json"]
        content["schema"] = {"allOf": [content["schema"], {
            "type": "object", "required": ["nc1_fake_field"], "properties": {"nc1_fake_field": {"type": "string"}}}]}
    Path(dst).write_text(json.dumps(d), encoding="utf-8", newline="\n")
    return Path(dst)
