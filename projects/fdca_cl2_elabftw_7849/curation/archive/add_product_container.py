"""
A container for the isolated product of the eLabFTW case study (04.10.2026, Claude Code; container assumed from a
template - decided by Laura Fadler): without a device the product of variant B (all steps) cannot be reached by a
transfer - a transfer needs a port on both sides. The record says nothing about where the crystals were kept.

Copied from the template device:three_neck_flask_100mL (a glass cup of 100 mL with one opening, dimensions assumed):
the sample vial template (device:vial_template) is a 2 mL GC vial for single use in Lab 109 and would not hold the
about 19 g of crystals. Copied as well: the exemplar no. 1 in the SVT lab and its commissioning (end assumed as an
upper bound, start of the day of the record) - so that the container has a usage history before the series.

Runs once; stops if the entries exist already.

Usage (from the repository root):
    python projects/fdca_cl2_elabftw_7849/curation/add_product_container.py
"""
import json
from pathlib import Path

LIB = Path("libraries/device_library.jsonld")
OLD, NEW = "three_neck_flask_100mL", "product_container_100mL"
BY = "suggested by Claude Code on 04.10.2026 for the eLabFTW case study (container assumed from a template - Laura Fadler)"


def ref(i):
    return {"@id": i}


def as_list(v):
    return v if isinstance(v, list) else ([] if v is None else [v])


def main():
    raw = LIB.read_bytes()
    crlf = b"\r\n" in raw
    data = json.loads(raw.decode("utf-8"))
    text = json.dumps(data, indent=2, ensure_ascii=False)
    assert (text.replace("\n", "\r\n") if crlf else text).encode("utf-8") == raw, "device library cannot be rewritten without loss"
    graph = data["@graph"]
    by_id = {e["@id"]: e for e in graph}
    assert f"device:{NEW}" not in by_id, "the product container exists already"

    old = [e for e in graph if OLD in e["@id"]]
    old_ids = {e["@id"] for e in old}
    new = []
    for e in old:
        t = json.dumps(e, ensure_ascii=False)
        for a, b in ((OLD, NEW), ("Three-necked flask 100 mL", "Product container 100 mL"),
                     ("three-necked flask 100 mL", "product container 100 mL"), ("three-necked flask 100 ml", "product container 100 ml")):
            t = t.replace(a, b)
        new.append(json.loads(t))
    n = {e["@id"]: e for e in new}

    template = n[f"device:{NEW}"]
    template["schema:name"] = "Product container 100 mL (template)"
    template["rdfs:comment"] = (
        "TEMPLATE of a glass container for an isolated product: a plain glass cup of 100 mL with one opening. Assumed - the "
        "eLabFTW record 7849 does not say where the crystals were kept. Copied from device:three_neck_flask_100mL (same assumed "
        f"geometry and glass), not from the sample vial template, which holds 2 mL ({BY}).")
    n[f"device:{NEW}_Form"]["rdfs:comment"] = (
        "Glass cup of the container kind: an assumed body of 56 mm across and 56 mm tall and an assumed 1.5 mm wall; the inner "
        f"dimensions and both volumes follow from them. Copied from the three-necked flask 100 mL ({BY}).")
    n[f"task:assuming_{NEW}_dimensions"]["schema:description"] = (
        "Assumed outer dimensions and a typical wall thickness, copied from the three-necked flask 100 mL - the container "
        "was not measured.")
    exemplar = n[f"device:{NEW}_01"]
    exemplar["schema:name"] = "Product container 100 mL no. 1 (SVT lab)"
    exemplar["rdfs:comment"] = (
        f"The container the isolated product of the eLabFTW record 7849 was kept in, of the kind device:{NEW}, in the SVT lab "
        f"of the AVT - assumed, the record does not name one ({BY}).")
    commissioning = f"task:commissioning_{NEW}_01"
    exemplar["cpo:hasUsageHistory"] = [ref(commissioning)]
    exemplar["cpo:lastUsedPurpose"] = ref(commissioning)
    exemplar["cpo:lastUsedTime"] = ref(f"{commissioning}_EndTime")
    n[commissioning]["schema:name"] = "Commissioning of product container 100 mL no. 1"
    n[commissioning]["schema:description"] = (
        "The container was put into service before the experiment of the eLabFTW record 7849 (19.02.2026); when and by whom "
        f"is not known ({BY}).")
    n[f"{commissioning}_EndTime_Reference_1"]["rdfs:comment"] = (
        "Not known when the container was put into service. Stamped with the start of the day of the eLabFTW record 7849 "
        f"(19.02.2026 00:00 CET) - an upper bound, not the moment it happened ({BY}).")
    assuming = n[f"task:assuming_{NEW}_01_commissioning"]
    assuming["schema:name"] = "Assuming when the product container 100 mL no. 1 was put into service"
    assuming["schema:description"] = (
        "The container of the eLabFTW record 7849 is assumed and has no records. It was in service before the experiment, so "
        "the end of its commissioning is stamped with the start of the day of the record - an upper bound.")

    # Back references of the library tasks that already point at the flask entries (cpo:determines in both directions).
    for task in graph:
        if task["@id"] in old_ids:
            continue
        added = [i["@id"].replace(OLD, NEW) for i in as_list(task.get("cpo:determines"))
                 if isinstance(i, dict) and i.get("@id") in old_ids]
        if added:
            task["cpo:determines"] = as_list(task["cpo:determines"]) + [ref(i) for i in added]
    graph += new
    text = json.dumps(data, indent=2, ensure_ascii=False)
    LIB.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print(f"{len(new)} entries of the product container added.")


if __name__ == "__main__":
    main()
