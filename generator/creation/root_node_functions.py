"""Link the RO-Crate root dataset ("./") to the entities the crate starts from.

A crate is supposed to describe itself: walking it from "./" has to reach the series, the
experiments, the devices and every task, not only the snapshots - without needing an ID to
start from.

Deliberately NOT a list of everything. Two starting points are enough, because the rest
hangs off them:

  - the cpo:ExperimentalSeries        -> experiments -> procedures -> tasks -> equipment,
                                         phases, transfers, values
  - the files (schema:MediaObject)    -> RO-Crate convention: the data of a crate are parts
                                         of its root dataset

The context aspects are no starting point and no part of the data: a context stands beside the
things that describe it (hlo:contextDescribedBy) and is reached from them; one that nothing
describes yet may stand on its own.

Anything else reachable only through these is left alone: adding it would turn hasPart from
"where the crate starts" into "everything in the crate", which says nothing.

ro-crate-metadata.json stays out on purpose - by RO-Crate convention the descriptor points
AT the root dataset (schema:about), it is not a part of it.
"""

from helpers.entities import find_entity, as_list
from helpers.properties import set_property
from helpers.ontology_functions import find_subclasses


def _is_of_type(entity: dict, type_name: str) -> bool:
    return type_name in as_list(entity.get("@type"))


def link_root_parts(namespace_collection: dict, datagraph: dict):
    """Hang the crate's starting points into the root dataset's dcterms:hasPart.

    Idempotent: set_property with multi=True does not add an entry twice.
    """
    root = find_entity(datagraph, "./")
    if root is None:
        print("[Root] No root dataset './' in the crate - skipping.")
        return

    # The file classes come from the ontology (cpo:File, cpo:Image, ...), not from a list
    # here - a new subclass of schema:MediaObject is thus included at once.
    file_types = set(find_subclasses("schema:MediaObject", namespace_collection)) | {"schema:MediaObject"}

    starting_points = []
    for entity in datagraph.get("@graph", []):
        if _is_of_type(entity, "cpo:ExperimentalSeries") or any(_is_of_type(entity, ft) for ft in file_types):
            starting_points.append(entity)

    for entity in starting_points:
        set_property(root, "dcterms:hasPart", entity, namespace_collection, True)

    print(f"[Root] {len(starting_points)} starting point(s) linked into './'.")


def name_unnamed_entities(datagraph: dict, identifier: str) -> int:
    """Give every entity of this crate that has no schema:name one read off its ID (generate_name) - RO-Crate
    recommends a name for every entity (rule 1.4). Done once, just before saving, and not where
    the entity is created: the generator asks for a name, or takes the one of the series template, only where
    none is set yet (creation/material_functions.py, task_functions.py) - a name set on creation would change
    those questions. The label the questions show is the same either way (get_display_label falls back to
    generate_name). Entities of libraries or other crates are left alone; no rdfs:label besides schema:name.
    Returns the number of names given."""
    from helpers.identifiers import generate_name
    own = f"crate:{identifier}/"
    given = 0
    for entity in datagraph.get("@graph", []):
        if str(entity.get("@id", "")).startswith(own) and not entity.get("schema:name"):
            entity["schema:name"] = generate_name(entity["@id"])
            given += 1
    return given


def finish_root_dataset(datagraph: dict, now: str):
    """What RO-Crate asks of the root dataset ("./"), set just before saving (rule 4a.3): name and
    description - those of the series -, datePublished (this run) and its parts under hasPart, the
    schema.org property of the RO-Crate context.

    Inside the crate the parts stay dcterms:hasPart (a device and its parts, a snapshot and its
    files): schema:hasPart is narrower (a CreativeWork's parts) and does not fit a device. Only the
    root uses the RO-Crate property, so that RO-Crate tools find the parts.
    The licence is set right after this by set_licence (field `licence` of the setup sheet, rule 4a.3)."""
    root = find_entity(datagraph, "./")
    if root is None:
        return
    parts = as_list(root.pop("dcterms:hasPart", None)) + as_list(root.get("hasPart"))
    unique = []
    for part in parts:
        if part not in unique:
            unique.append(part)
    if unique:
        root["hasPart"] = unique
    series = next((e for e in datagraph.get("@graph", []) if _is_of_type(e, "cpo:ExperimentalSeries")), None)
    if series is not None:
        name = series.get("schema:name")
        description = series.get("schema:description")
        if name:
            root["name"] = name
        if description:
            root["description"] = description
    root["datePublished"] = now


# ---------------------------------------------------------------------------
# Licence of the crate (RO-Crate 1.3: the Root Data Entity MUST have a `license`)
# ---------------------------------------------------------------------------

# The licences a crate can carry: IRI -> (name, description) of its contextual entity. RO-Crate recommends
# the licence as a contextual entity of its own (@type CreativeWork, with name and description), the
# root pointing at it with {"@id": <IRI>}. The IRI is the one the README of the repository names. A licence
# that is not in this table stops the run: add it here first, with its name and description.
LICENCES = {
    "https://creativecommons.org/licenses/by/4.0/":
        ("CC BY 4.0", "Creative Commons Attribution 4.0 International"),
    "https://creativecommons.org/licenses/by-nc-sa/4.0/":
        ("CC BY-NC-SA 4.0", "Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International"),
    "https://opensource.org/licenses/MIT":
        ("MIT", "MIT License"),
}


def licence_of_series(identifier: str):
    """The licence IRI of the series: the field `licence` in the section `series` of its setup sheet
    (projects/<identifier>/setup.yaml). None if there is no sheet or the field is empty."""
    import yaml
    import path_definitions
    sheet_path = path_definitions.setup_sheet_path(identifier)
    if not sheet_path.exists():
        return None
    sheet = yaml.safe_load(sheet_path.read_text(encoding="utf-8")) or {}
    licence = (sheet.get("series") or {}).get("licence")
    return str(licence).strip() if licence else None


def set_licence(datagraph: dict, iri: str):
    """Set the licence of the crate: `license` {"@id": iri} at the root dataset "./" and a contextual
    entity for the licence (@type CreativeWork, name, description from LICENCES), appended at the end of
    the graph. The licence entity is not a part of the crate (no hasPart).

    Idempotent: run twice, the crate stays the same. A licence entity set earlier for another licence of
    the table is taken out, if nothing else points at it. Returns (root licence, licence entity) as they
    are now in the crate."""
    if iri not in LICENCES:
        raise ValueError(f"Unknown licence {iri!r} - add it to LICENCES in creation/root_node_functions.py "
                         f"(known: {', '.join(LICENCES)})")
    root = find_entity(datagraph, "./")
    if root is None:
        raise ValueError("No root dataset './' in the crate.")
    graph = datagraph.setdefault("@graph", [])

    # A licence of the table set earlier and now replaced: its entity goes, unless something else uses it.
    earlier = (root.get("license") or {}).get("@id") if isinstance(root.get("license"), dict) else None
    root["license"] = {"@id": iri}
    if earlier and earlier != iri and earlier in LICENCES:
        still_used = any(earlier in str(value) for entity in graph if entity.get("@id") != earlier
                         for value in entity.values())
        if not still_used:
            graph[:] = [entity for entity in graph if entity.get("@id") != earlier]

    name, description = LICENCES[iri]
    entity = find_entity(datagraph, iri)
    if entity is None:
        entity = {"@id": iri}
        graph.append(entity)
    entity["@type"] = "CreativeWork"
    entity["name"] = name
    entity["description"] = description
    return root["license"], entity
