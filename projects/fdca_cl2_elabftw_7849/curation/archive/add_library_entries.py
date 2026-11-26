"""
Library entries for the eLabFTW case study (Lennard Schulte's record 7849, FDCA-Cl2 synthesis),
written in the night of 02./03.10.2026 by Claude Code - every entry says where it comes from:

- chemical entity library: the six new substances (PubChem answers in curation/pubchem/) with molar
  mass, the lookup task; DMF and nitrogen exist already.
- reaction library: the record as a dataset (as reaction:Record_AI4Green_AI4-001) and the reaction
  FDCA + 2 SOCl2 -> FDCA-Cl2 + 2 SO2 + 2 HCl, DMF as catalyst (coefficient 0).
- people library: Lennard Schulte with his eLabFTW identifier; organization library: his membership,
  a site of the AVT and a lab of his team ("SVT Labor"), copied from Lab 108 (assumed size, textbook air).
- device library: a three-necked flask 100 mL as a template (copied from the round-bottom flask 50 mL,
  dimensions scaled) and one flask of that kind in the new lab.

Runs once; stops if an entry exists already. Each library is written back in its own format.

Usage (from the repository root):
    python projects/fdca_cl2_elabftw_7849/curation/add_library_entries.py
"""
import copy
import json
import math
import re
from pathlib import Path

LIB = Path("libraries")
PUBCHEM = Path("projects/fdca_cl2_elabftw_7849/curation/pubchem/fdca_cl2_substances.json")
STAMP = "2026-10-03T01:00:00Z"
RECORD = "reaction:Record_eLabFTW_7849"
BY = "suggested by Claude Code in the night of 02./03.10.2026 for the eLabFTW case study, not yet confirmed"


def load(name):
    raw = (LIB / name).read_bytes()
    data = json.loads(raw.decode("utf-8"))
    crlf = b"\r\n" in raw
    trail = "\n" if raw.replace(b"\r\n", b"\n").endswith(b"}\n") else ""
    return data, crlf, trail, raw


def dump(name, data, crlf, trail, raw):
    text = json.dumps(data, indent=2, ensure_ascii=False) + trail
    if crlf:
        text = text.replace("\n", "\r\n")
    (LIB / name).write_bytes(text.encode("utf-8"))


def check_roundtrip(name):
    data, crlf, trail, raw = load(name)
    text = json.dumps(data, indent=2, ensure_ascii=False) + trail
    if crlf:
        text = text.replace("\n", "\r\n")
    assert text.encode("utf-8") == raw, f"{name} cannot be rewritten without loss"


def ref(i):
    return {"@id": i}


def as_list(v):
    return v if isinstance(v, list) else ([] if v is None else [v])


def add(graph, entries):
    ids = {e["@id"] for e in graph}
    for e in entries:
        assert e["@id"] not in ids, f"{e['@id']} exists already"
        graph.append(e)
        ids.add(e["@id"])


def task_times(task_id, assumption_task, written):
    """Start (assumed: stamped when written down), end and duration of a library task - as the
    library's other tasks have them."""
    return [
        {"@id": f"{task_id}_StartTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"],
         "hlo:hasReference": ref(f"{task_id}_StartTime_Reference_1")},
        {"@id": f"{task_id}_StartTime_Reference_1", "@type": ["time:Instant", "hlo:Reference"],
         "hlo:hasReferenceType": ref("hlo:Assumed"),
         "rdfs:comment": f"No record of when this was done. Stamped with the moment the entries were written down ({written}) - an upper bound, not the moment it happened.",
         "rdf:value": {"@value": written, "@type": "xsd:dateTime"},
         "cpo:hasDeterminationTask": ref(assumption_task)},
        {"@id": f"{task_id}_EndTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"]},
        {"@id": f"{task_id}_Duration", "@type": ["time:Duration", "hlo:Fixed", "hlo:Actual"]},
    ]


def append_determines(graph, task_id, new_ids):
    task = next(e for e in graph if e["@id"] == task_id)
    task["cpo:determines"] = as_list(task.get("cpo:determines")) + [ref(i) for i in new_ids]


# ---------------------------------------------------------------------------------------------
# Substances
# ---------------------------------------------------------------------------------------------
SUBSTANCES = {
    # Name in the PubChem file -> (ID, name in the entry, how the dataset calls it, choice of the CAS number)
    "2,5-Furandicarboxylic acid": ("chem:FurandicarboxylicAcid", "2,5-Furandicarboxylic acid", "FDCA", None),
    "Thionyl chloride": ("chem:ThionylChloride", "Thionyl chloride", "SOCl2", None),
    "2,5-Furandicarbonyl dichloride": ("chem:FurandicarbonylDichloride", "2,5-Furandicarbonyl dichloride",
                                       "2,5-furandicarboxylic acid chloride' (in the title 'FDCA-Cl2", None),
    "Hydrogen chloride": ("chem:HydrogenChloride", "Hydrogen chloride", "hcl", "7647-01-0"),
    "Sulfur dioxide": ("chem:SulfurDioxide", "Sulfur dioxide", "so2", "7446-09-5"),
    "Hexane": ("chem:Hexane", "Hexane", "hexane", "110-54-3"),
}
LOOKUP_TASK = "task:looking_up_elabftw_7849_substances"


def chemical_entries():
    rows = {r["name"]: r for r in json.loads(PUBCHEM.read_text(encoding="utf-8"))}
    entries, determined = [], []
    for name, (cid_id, label, called, cas_choice) in SUBSTANCES.items():
        row = rows[name]
        cas = cas_choice or row["cas_candidates"][0]
        url = f"https://pubchem.ncbi.nlm.nih.gov/compound/{row['CID']}"
        comment = (f"Imported on 03.10.2026 from the ELN record {RECORD}, where it is called '{called}' in the free text; "
                   f"the record gives no structure. The structure (SMILES {row['query_smiles']}) was written by curation "
                   f"({BY}); identifiers and molar mass from PubChem, looked up by that SMILES: {url}.")
        if len(row["cas_candidates"]) > 1:
            comment += (f" PubChem lists {len(row['cas_candidates'])} CAS-like numbers; {cas} chosen as the one the "
                        f"substance is usually sold under ({BY}).")
        entries.append({
            "@id": cid_id, "@type": ["chebi:ChemicalEntity", "chebi:Molecule", "hlo:Fixed"],
            "schema:name": label, "cpo:hasCAS": cas, "cpo:hasSMILES": row["ConnectivitySMILES"], "cpo:hasInChI": row["InChI"],
            "cpo:hasMolecularFormula": row["MolecularFormula"], "cpo:hasInChIKey": row["InChIKey"],
            "cpo:hasPubChemCID": str(row["CID"]), "schema:comment": comment,
            "cpo:hasMolarMass": ref(f"{cid_id}_MolarMass"), "schema:subjectOf": ref(RECORD)})
        entries.append({"@id": f"{cid_id}_MolarMass", "@type": ["cpo:Parameter", "hlo:Fixed", "hlo:Actual"],
                        "qudt:hasQuantityKind": ref("quantitykind:MolarMass"),
                        "hlo:hasReference": ref(f"{cid_id}_MolarMass_Reference_1")})
        entries.append({"@id": f"{cid_id}_MolarMass_Reference_1", "@type": ["cpo:Parameter", "hlo:Reference"],
                        "hlo:hasReferenceType": ref("hlo:Literature"), "hlo:hasSource": url,
                        "rdfs:comment": f"Molecular weight given by PubChem (CID {row['CID']}), computed there from the molecular formula {row['MolecularFormula']}.",
                        "qudt:value": {"@value": row["MolecularWeight"], "@type": "xsd:decimal"},
                        "qudt:hasUnit": ref("unit:GM-PER-MOL"), "cpo:hasDeterminationTask": ref(LOOKUP_TASK)})
        determined.append(f"{cid_id}_MolarMass_Reference_1")
    entries.append({
        "@id": LOOKUP_TASK, "@type": ["cpo:LiteratureLookupTask", "hlo:Fixed"],
        "schema:name": "Looking up the substances of the eLabFTW record 7849 on PubChem",
        "schema:description": ("Identifiers, molecular formula and molecular weight of the six new substances of the FDCA-Cl2 "
                               "synthesis (eLabFTW record 7849), looked up on PubChem by SMILES written by curation - the record "
                               "names the substances only in its free text; query run by Claude Code with "
                               "generator/interfaces/pubchem/pubchem_lookup.py on 03.10.2026. CAS numbers chosen from the PubChem synonyms."),
        "cpo:performedBy": [ref("person:LauraFadler")],
        "cpo:hasStartTime": ref(f"{LOOKUP_TASK}_StartTime"), "cpo:hasEndTime": ref(f"{LOOKUP_TASK}_EndTime"),
        "cpo:hasDuration": ref(f"{LOOKUP_TASK}_Duration"),
        "cpo:determines": [ref(i) for i in determined]})
    entries += task_times(LOOKUP_TASK, "task:assuming_chemical_entity_library_task_times", STAMP)
    return entries


# ---------------------------------------------------------------------------------------------
# Reaction and dataset
# ---------------------------------------------------------------------------------------------
REACTION = "reaction:Chlorination_FDCA_ThionylChloride"
LIT = ("Literature procedure quoted in the record: https://pubs.acs.org/doi/10.1021/acs.iecr.5c01863 "
       "(Ind. Eng. Chem. Res.)")
PARTICIPANTS = [
    # (short name, substance, role, coefficient, note)
    ("FDCA", "chem:FurandicarboxylicAcid", "cpo:Substrate", -1.0,
     "From the ELN (eLabFTW 7849): 'FDCA', 0.1 mol in the free text. Role Substrate and coefficient -1 by curation: its skeleton ends up in the product"),
    ("ThionylChloride", "chem:ThionylChloride", "cpo:Reagent", -2.0,
     "From the ELN (eLabFTW 7849): 'SOCl2', 0.35 mol in the free text - an excess (3.5 equivalents). Coefficient -2 by curation: one SOCl2 per carboxylic acid group; the excess is distilled off after the reaction"),
    ("DMF", "chem:Molecule_0018", "cpo:Catalyst", 0.0,
     "From the ELN (eLabFTW 7849): 'N,N-dimethylformamide', molar ratio 0.01:1 to FDCA. Role Catalyst, coefficient 0 by curation: catalytic amount, not used up (Vilsmeier-type activation of thionyl chloride)"),
    ("FDCACl2", "chem:FurandicarbonylDichloride", "cpo:Product", 1.0,
     "From the ELN (eLabFTW 7849): '2,5-furandicarboxylic acid chloride', the crystals obtained; coefficient 1"),
    ("SulfurDioxide", "chem:SulfurDioxide", "cpo:Byproduct", 2.0,
     "Named in the ELN (eLabFTW 7849) only in the adjustment 'N2 Purge ... to remove hcl/so2 faster'. Coefficient 2 by curation: one SO2 per acid chloride group"),
    ("HydrogenChloride", "chem:HydrogenChloride", "cpo:Byproduct", 2.0,
     "Named in the ELN (eLabFTW 7849) only in the adjustment 'N2 Purge ... to remove hcl/so2 faster'. Coefficient 2 by curation: one HCl per acid chloride group"),
]


def reaction_entries():
    entries = [{
        "@id": RECORD, "@type": ["schema:Dataset"],
        "schema:name": "FDCA-Cl2 Synthesis (eLabFTW record 7849)",
        "schema:identifier": "eLabFTW 20260219-9a537ac4872dd80d2572fce76311d33d387753c5",
        "schema:creator": ref("person:LennardSchulte"),
        "rdfs:comment": ("Record 7849 of the eLabFTW instance of RWTH Aachen (https://research.eln.rwth-aachen.de/experiments.php?mode=view&id=7849), "
                         "exported by Lennard Schulte as an .eln file on 29.09.2026 (eLabFTW 6.0.5). The library entries it is about were "
                         "imported from it (schema:about / schema:subjectOf). From the ELN: its creator is the author of the record; who "
                         "planned or performed the experiment the record does not say. All chemistry is free text - the record has no "
                         "structured substances. " + LIT + "."),
        "schema:about": [ref(i) for _, i, *_ in PARTICIPANTS] + [ref("chem:Hexane"), ref(REACTION)]}]
    entries.append({
        "@id": REACTION, "@type": ["cpo:StoichiometricReaction", "hlo:Fixed"],
        "schema:name": "Chlorination of 2,5-furandicarboxylic acid with thionyl chloride",
        "schema:description": "2,5-Furandicarboxylic acid + 2 Thionyl chloride > 2,5-Furandicarbonyl dichloride + 2 Sulfur dioxide + 2 Hydrogen chloride (DMF catalytic)",
        "schema:comment": ("Net balance of the acid chloride formation in the eLabFTW record 7849 (FDCA-Cl2 Synthesis). The record names the "
                           "substances only in its free text and gives no reaction equation; participants, roles and coefficients written by "
                           f"curation ({BY}). The by-products SO2 and HCl follow from the reaction of a carboxylic acid with thionyl "
                           "chloride (textbook chemistry); the record names them in its adjustment 'N2 Purge ... to remove hcl/so2 faster'. "
                           "A net balance, not a mechanism. " + LIT + ". No RInChI."),
        "cpo:hasParticipant": [ref(f"{REACTION}_Participant_{p[0]}") for p in PARTICIPANTS],
        "schema:subjectOf": ref(RECORD)})
    for short, substance, role, coefficient, note in PARTICIPANTS:
        entries.append({
            "@id": f"{REACTION}_Participant_{short}", "@type": ["cpo:ReactionParticipant", "hlo:Fixed"],
            "dcterms:hasPart": ref(substance), "cpo:hasChemicalRole": ref(role),
            "cpo:hasStoichiometricCoefficient": coefficient, "cpo:participatesIn": ref(REACTION),
            "schema:comment": f"{note} ({BY})."})
    return entries


# ---------------------------------------------------------------------------------------------
# Person (the People Library cannot be rewritten without loss - insert text)
# ---------------------------------------------------------------------------------------------
PERSON = {
    "@id": "person:LennardSchulte", "@type": ["schema:Person", "hlo:Fixed"],
    "schema:name": "Lennard Schulte", "schema:givenName": "Lennard", "schema:familyName": "Schulte",
    "org:memberOf": [ref("organization:RWTHAachen"), ref("organization:AVT")],
    "schema:identifier": ref("identifier:LennardSchulte_eLabFTW"),
    "schema:description": ("Author of the eLabFTW records 7849 and 8218 (FDCA-Cl2 synthesis), imported with them on 03.10.2026. "
                           "No ORCID in the export. Membership of RWTH Aachen and the AVT from the e-mail address "
                           f"(avt.rwth-aachen.de) and the eLabFTW instance of RWTH Aachen ({BY}); his eLabFTW team is 'SVT Labor'.")}
IDENTIFIER = {"@id": "identifier:LennardSchulte_eLabFTW", "@type": ["schema:PropertyValue"],
              "schema:propertyID": "eLabFTW (research.eln.rwth-aachen.de)",
              "schema:value": "person://b3e0cf6085dca8830e0189871ced7978f241fc877f98f632c2eb63b6c9c3be61?hash_algo=sha256 (user id 451)"}


def add_person():
    path = LIB / "people_library.jsonld"
    text = path.read_text(encoding="utf-8")
    assert "person:LennardSchulte" not in text
    block = ",\n".join(_indent(json.dumps(e, indent=2, ensure_ascii=False), 6) for e in (PERSON, IDENTIFIER))
    # As with Joe Davies: after the last entry, before the end of the list "@graph".
    tail = re.search(r"\n      }\n    \n\n  \]\n}\s*$", text)
    assert tail, "unexpected end of people_library.jsonld"
    text = text[:tail.start()] + "\n      },\n" + block + "\n    \n\n  ]\n}" + text[tail.end():].rstrip() + ("\n" if text.endswith("\n") else "")
    json.loads(text)
    path.write_text(text, encoding="utf-8", newline="")


def _indent(text, n):
    return "\n".join(" " * n + line for line in text.splitlines())


# ---------------------------------------------------------------------------------------------
# Site, laboratory (copy of Lab 108) and membership
# ---------------------------------------------------------------------------------------------
LAB_NOTE = ("Added on 03.10.2026 for the eLabFTW case study (Lennard Schulte's record 7849): his eLabFTW team is 'SVT Labor'; "
            "which room, its size and its air are not known. Copied from the entries of Lab 108 - assumed size, textbook air "
            f"({BY}).")


def clone(entries, replacements):
    out = []
    for e in entries:
        text = json.dumps(e, ensure_ascii=False)
        for old, new in replacements:
            text = text.replace(old, new)
        out.append(json.loads(text))
    return out


def organization_entries(graph):
    by_id = {e["@id"]: e for e in graph}
    site_old = [e for e in graph if "CEB_PFD" in e["@id"] and e["@id"] != "site:CEB_PFD"]
    lab_old = [e for e in graph if "L108" in e["@id"]]
    site = {"@id": "site:RWTH_AVT", "@type": ["org:Site", "hlo:Fixed"],
            "schema:name": "AVT, RWTH Aachen (building not known)",
            "rdfs:comment": "Site of the lab of Lennard Schulte's team. " + LAB_NOTE.replace("Copied from the entries of Lab 108", "Gravity copied from the CEB site"),
            "cpo:hasRoom": [ref("lab:AVT_SVT_Lab")], "cpo:hasEnergyField": ref("energyfield:EnergyField_RWTH_AVT_Fixed")}
    new = [site] + clone(site_old, [("CEB_PFD", "RWTH_AVT")])
    new += clone(lab_old, [("L108", "AVT_SVT_Lab"), ("Lab 108", "SVT lab"), ("site:CEB_PFD", "site:RWTH_AVT")])
    lab = next(e for e in new if e["@id"] == "lab:AVT_SVT_Lab")
    lab["schema:name"] = "SVT lab (AVT, RWTH Aachen)"
    lab["rdfs:comment"] = LAB_NOTE
    # Who determined what the copy carries: the shared tasks get the new values in addition.
    old_ids = {e["@id"] for e in site_old + lab_old}
    for task in graph:
        if task["@id"] in old_ids:
            continue
        added = [i["@id"].replace("L108", "AVT_SVT_Lab").replace("CEB_PFD", "RWTH_AVT")
                 for i in as_list(task.get("cpo:determines")) if isinstance(i, dict) and i.get("@id") in old_ids]
        if added:
            task["cpo:determines"] = as_list(task["cpo:determines"]) + [ref(i) for i in added]
    rooms = by_id["task:assuming_room_dimensions"]
    rooms["schema:description"] = ("No room was measured. All are taken as 4 m x 5 m x 2.5 m - one and the same modelling decision, "
                                   "which is why one task covers them (the SVT lab of the AVT added on 03.10.2026).")
    # Membership (rule 2.8: memberOf and hasMember in pairs)
    for org in ("organization:RWTHAachen", "organization:AVT"):
        members = as_list(by_id[org].get("org:hasMember"))
        by_id[org]["org:hasMember"] = members + [ref("person:LennardSchulte")]
    return new


# ---------------------------------------------------------------------------------------------
# Three-neck flask 100 mL (copy of the round-bottom flask 50 mL, mass scaled)
# ---------------------------------------------------------------------------------------------
OLD_T, NEW_T = "round_bottom_flask_50mL", "three_neck_flask_100mL"
EXEMPLAR = "device:three_neck_flask_100mL_01"


def fmt(x):
    return f"{x:.6g}"


def device_entries(graph):
    template_old = [e for e in graph if OLD_T in e["@id"]]
    new = clone(template_old, [(OLD_T, NEW_T), ("round-bottom flask 50 ml", "three-necked flask 100 ml"),
                               ("Round-bottom flask 50 mL", "Three-necked flask 100 mL")])
    by_id = {e["@id"]: e for e in new}
    od, h, wall, rho = 0.056, 0.056, 0.0015, 2500.0
    inner_d, inner_h = od - 2 * wall, h - wall
    v_in = math.pi / 4 * inner_d ** 2 * inner_h
    v_out = math.pi / 4 * od ** 2 * h
    v_glass = v_out - v_in
    mass = v_glass * rho
    p = f"device:{NEW_T}"
    m = f"material:{NEW_T}_Body_SolidPhase"

    def setv(i, value, comment=None):
        by_id[i]["qudt:value"] = {"@value": repr(round(value, 12)) if isinstance(value, float) else value, "@type": "xsd:decimal"}
        if comment:
            by_id[i]["rdfs:comment"] = comment

    def task_text(i, text):
        by_id[i]["schema:description"] = text

    setv(f"{p}_OuterDiameter_Reference_1", "0.056", "Assumed outer diameter of the body, 56 mm - a 100 mL flask approximated as a cup, scaled from the 50 mL flask (45 mm). Not measured.")
    setv(f"{p}_OuterHeight_Reference_1", "0.056", "Assumed height of the body without the necks, 56 mm. Not measured.")
    setv(f"{p}_InnerDiameter_Evidence_1", inner_d, f"0.056 m - 2 x 0.0015 m = {fmt(inner_d)} m. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_InnerDiameter", f"0.056 m - 2 x 0.0015 m = {fmt(inner_d)} m.")
    setv(f"{p}_InnerHeight_Evidence_1", inner_h, f"0.056 m - 0.0015 m = {fmt(inner_h)} m. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_InnerHeight", f"0.056 m - 0.0015 m = {fmt(inner_h)} m.")
    setv(f"{p}_InnerVolume_Evidence_1", v_in, f"pi/4 x ({fmt(inner_d)} m)^2 x {fmt(inner_h)} m = {fmt(v_in)} m3. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_InnerVolume", f"pi/4 x ({fmt(inner_d)} m)^2 x {fmt(inner_h)} m = {fmt(v_in)} m3.")
    setv(f"{p}_OuterVolume_Evidence_1", v_out, f"pi/4 x (0.056 m)^2 x 0.056 m = {fmt(v_out)} m3. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_OuterVolume", f"pi/4 x (0.056 m)^2 x 0.056 m = {fmt(v_out)} m3.")
    setv(f"{m}_Volume_Evidence_1", v_glass, f"Outer volume minus inner volume: {fmt(v_out)} m3 - {fmt(v_in)} m3 = {fmt(v_glass)} m3. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_Body_SolidPhase_Volume", f"Outer volume minus inner volume: {fmt(v_out)} m3 - {fmt(v_in)} m3 = {fmt(v_glass)} m3.")
    setv(f"{m}_Mass_Evidence_1", mass, f"{fmt(v_glass)} m3 x 2500 kg/m3 = {fmt(mass)} kg. Assumed geometry, not measured.")
    task_text(f"task:calculating_{NEW_T}_Body_SolidPhase_Mass", f"{fmt(v_glass)} m3 x 2500 kg/m3 = {fmt(mass)} kg.")
    # Ratios, in case the template carries values
    for i, e in by_id.items():
        if "qudt:value" in e and i.endswith(("HeightToDiameterRatio_Evidence_1", "DiameterRatio_Evidence_1")):
            raise SystemExit(f"ratio with a value in the template: {i} - not scaled")
    form = by_id[f"{p}_Form"]
    form["rdfs:comment"] = ("Glass cup of the container kind: an assumed body of 56 mm across and 56 mm tall without the necks, and "
                            "an assumed 1.5 mm wall; the inner dimensions and both volumes follow from them. Scaled from the "
                            f"round-bottom flask 50 mL ({BY}).")
    template = by_id[p]
    template["schema:name"] = "Three-necked flask 100 mL (template)"
    template["rdfs:comment"] = ("TEMPLATE of a reaction flask kind: the flasks of the lab specialize it and take over form, glass and "
                                "opening. Approximated as a plain glass cup with one opening - the round bottom and the three necks are "
                                "left out (the record only says 'a 100 mL three-necked flask'). Copied from device:round_bottom_flask_50mL "
                                f"with scaled dimensions ({BY}).")
    by_id[f"task:assuming_{NEW_T}_dimensions"]["schema:description"] = (
        "Assumed outer dimensions (scaled from the 50 mL flask) and a typical wall thickness - the glass was not measured.")
    by_id[f"task:assuming_{NEW_T}_dimensions"]["cpo:performedBy"] = [ref("person:LauraFadler")]
    # Time stamps of the copied tasks: written now
    for e in new:
        if e["@id"].endswith("_StartTime_Reference_1") and "rdf:value" in e:
            e["rdf:value"] = {"@value": STAMP, "@type": "xsd:dateTime"}
            e["rdfs:comment"] = f"No record of when this was done. Stamped with the moment the entries were written down ({STAMP}) - an upper bound, not the moment it happened."
    exemplar = {
        "@id": EXEMPLAR, "@type": ["cpo:Vessel", "hlo:Fixed"],
        "schema:name": "Three-necked flask 100 mL no. 1 (SVT lab)",
        "rdfs:comment": ("The reaction flask of the eLabFTW record 7849 ('a 100 mL three-necked flask'), of the kind "
                         f"device:{NEW_T}, in the SVT lab of the AVT. Which flask it was is not known ({BY})."),
        "hlo:specializationOf": ref(p), "cpo:locatedInsideOf": ref("lab:AVT_SVT_Lab")}
    new.append(exemplar)
    old_ids = {e["@id"] for e in template_old}
    for task in graph:
        if task["@id"] in old_ids:
            continue
        added = [i["@id"].replace(OLD_T, NEW_T) for i in as_list(task.get("cpo:determines"))
                 if isinstance(i, dict) and i.get("@id") in old_ids]
        if added:
            task["cpo:determines"] = as_list(task["cpo:determines"]) + [ref(i) for i in added]
    return new


def main():
    for name in ("chemical_entity_library.jsonld", "reaction_library.jsonld", "organization_library.jsonld", "device_library.jsonld"):
        check_roundtrip(name)

    data, *fmt_ = load("chemical_entity_library.jsonld")
    add(data["@graph"], chemical_entries())
    dmf = next(e for e in data["@graph"] if e["@id"] == "chem:Molecule_0018")
    dmf["schema:subjectOf"] = as_list(dmf.get("schema:subjectOf")) + [ref(RECORD)]
    append_determines(data["@graph"], "task:assuming_chemical_entity_library_task_times", [f"{LOOKUP_TASK}_StartTime_Reference_1"])
    dump("chemical_entity_library.jsonld", data, *fmt_)

    data, *fmt_ = load("reaction_library.jsonld")
    add(data["@graph"], reaction_entries())
    dump("reaction_library.jsonld", data, *fmt_)

    data, *fmt_ = load("organization_library.jsonld")
    add(data["@graph"], organization_entries(data["@graph"]))
    dump("organization_library.jsonld", data, *fmt_)

    data, *fmt_ = load("device_library.jsonld")
    add(data["@graph"], device_entries(data["@graph"]))
    dump("device_library.jsonld", data, *fmt_)

    add_person()
    print("Library entries added.")


if __name__ == "__main__":
    main()
