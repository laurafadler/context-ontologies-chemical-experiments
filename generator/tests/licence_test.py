"""
Test of creation/root_node_functions.py set_licence: the licence of a crate (`license` at "./" and a
contextual entity CreativeWork with name and description, at the end of the graph, not in hasPart).

Cases: set on a crate without licence; set twice (nothing changes the second time); another licence of the
table replaces the first and its entity goes; an unknown IRI stops with an error. Works on a small crate in
memory, no file is written.

Run from the repository root:
    python generator/tests/licence_test.py
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from creation.root_node_functions import set_licence  # noqa: E402

CC_BY = "https://creativecommons.org/licenses/by/4.0/"
MIT = "https://opensource.org/licenses/MIT"
CRATE = {"@context": [], "@graph": [
    {"@id": "ro-crate-metadata.json", "@type": "CreativeWork", "about": {"@id": "./"}},
    {"@id": "./", "@type": "Dataset", "hasPart": [{"@id": "crate:x/ExperimentalSeries"}], "name": "x",
     "datePublished": "2026-11-01T00:00:00+00:00"},
    {"@id": "crate:x/ExperimentalSeries", "@type": "cpo:ExperimentalSeries"},
]}

ok = True


def check(label: str, good: bool):
    global ok
    ok &= good
    print(f"{'ok ' if good else 'FAIL'} {label}")


crate = copy.deepcopy(CRATE)
set_licence(crate, CC_BY)
root, last = crate["@graph"][1], crate["@graph"][-1]
check("root gets license", root["license"] == {"@id": CC_BY} and list(root)[-1] == "license")
check("licence entity at the end", last == {"@id": CC_BY, "@type": "CreativeWork", "name": "CC BY 4.0",
                                            "description": "Creative Commons Attribution 4.0 International"})
check("nothing else changed", crate["@graph"][:-1] == [CRATE["@graph"][0], {**CRATE["@graph"][1], "license": {"@id": CC_BY}},
                                                       CRATE["@graph"][2]])
check("not in hasPart", {"@id": CC_BY} not in root["hasPart"])

once = copy.deepcopy(crate)
set_licence(crate, CC_BY)
check("set twice: no change", crate == once)

set_licence(crate, MIT)
ids = [e["@id"] for e in crate["@graph"]]
check("another licence replaces the first", crate["@graph"][1]["license"] == {"@id": MIT}
      and MIT in ids and CC_BY not in ids)

try:
    set_licence(copy.deepcopy(CRATE), "https://example.org/my-licence")
    check("unknown licence stops", False)
except ValueError:
    check("unknown licence stops", True)

print("ALL OK" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
