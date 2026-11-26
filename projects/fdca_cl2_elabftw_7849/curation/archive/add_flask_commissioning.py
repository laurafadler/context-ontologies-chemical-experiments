"""
A usage history for the three-necked flask of the eLabFTW case study (03.10.2026): without one,
Device_Information_R3 and Device_Time_R1 warn - the flask has no usage before the series. When it was
put into service is not known; its end is stamped with the start of the day of the record
(19.02.2026, 00:00 CET) - an upper bound, assumed by Claude Code. The start stays empty.

Runs once after add_library_entries.py; stops if the entries exist already.

Usage (from the repository root):
    python projects/fdca_cl2_elabftw_7849/curation/add_flask_commissioning.py
"""
import json
from pathlib import Path

LIB = Path("libraries/device_library.jsonld")
FLASK = "device:three_neck_flask_100mL_01"
TASK = "task:commissioning_three_neck_flask_100mL_01"
ASSUMING = "task:assuming_three_neck_flask_100mL_01_commissioning"
STAMP = "2026-10-03T03:00:00Z"
UPPER = "2026-02-18T23:00:00Z"
BY = "suggested by Claude Code in the night of 02./03.10.2026 for the eLabFTW case study, not yet confirmed"


def ref(i):
    return {"@id": i}


def times(task_id, assumption_task):
    return [
        {"@id": f"{task_id}_StartTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"],
         "hlo:hasReference": ref(f"{task_id}_StartTime_Reference_1")},
        {"@id": f"{task_id}_StartTime_Reference_1", "@type": ["time:Instant", "hlo:Reference"],
         "hlo:hasReferenceType": ref("hlo:Assumed"),
         "rdfs:comment": f"No record of when this was done. Stamped with the moment the entries were written down ({STAMP}) - an upper bound, not the moment it happened.",
         "rdf:value": {"@value": STAMP, "@type": "xsd:dateTime"},
         "cpo:hasDeterminationTask": ref(assumption_task)},
        {"@id": f"{task_id}_EndTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"]},
        {"@id": f"{task_id}_Duration", "@type": ["time:Duration", "hlo:Fixed", "hlo:Actual"]},
    ]


def main():
    raw = LIB.read_bytes()
    crlf = b"\r\n" in raw
    data = json.loads(raw.decode("utf-8"))
    text = json.dumps(data, indent=2, ensure_ascii=False)
    assert (text.replace("\n", "\r\n") if crlf else text).encode("utf-8") == raw, "device library cannot be rewritten without loss"
    graph = data["@graph"]
    by_id = {e["@id"]: e for e in graph}
    assert TASK not in by_id
    new = [
        {"@id": TASK, "@type": ["cpo:CommissioningTask", "hlo:Fixed"],
         "schema:name": "Commissioning of three-necked flask 100 mL no. 1",
         "schema:description": (f"The flask was put into service before the experiment of the eLabFTW record 7849 (19.02.2026); "
                                f"when and by whom is not known ({BY})."),
         "cpo:hasStartTime": ref(f"{TASK}_StartTime"), "cpo:hasEndTime": ref(f"{TASK}_EndTime"),
         "cpo:hasDuration": ref(f"{TASK}_Duration"), "cpo:usedEquipment": [ref(FLASK)]},
        {"@id": f"{TASK}_StartTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"]},
        {"@id": f"{TASK}_EndTime", "@type": ["time:Instant", "hlo:Fixed", "hlo:Actual"],
         "hlo:hasReference": ref(f"{TASK}_EndTime_Reference_1")},
        {"@id": f"{TASK}_EndTime_Reference_1", "@type": ["time:Instant", "hlo:Reference"],
         "hlo:hasReferenceType": ref("hlo:Assumed"),
         "rdfs:comment": ("Not known when the flask was put into service. Stamped with the start of the day of the eLabFTW record "
                          f"7849 (19.02.2026 00:00 CET) - an upper bound, not the moment it happened ({BY})."),
         "rdf:value": {"@value": UPPER, "@type": "xsd:dateTime"},
         "cpo:hasDeterminationTask": ref(ASSUMING)},
        {"@id": f"{TASK}_Duration", "@type": ["time:Duration", "hlo:Fixed", "hlo:Actual"]},
        {"@id": ASSUMING, "@type": ["cpo:AssumptionTask", "hlo:Fixed"],
         "schema:name": "Assuming when the three-necked flask 100 mL no. 1 was put into service",
         "schema:description": ("The flask of the eLabFTW record 7849 has no records. It was in service before the experiment, so "
                                "the end of its commissioning is stamped with the start of the day of the record - an upper bound."),
         "cpo:performedBy": [ref("person:LauraFadler")],
         "cpo:hasStartTime": ref(f"{ASSUMING}_StartTime"), "cpo:hasEndTime": ref(f"{ASSUMING}_EndTime"),
         "cpo:hasDuration": ref(f"{ASSUMING}_Duration"),
         "cpo:determines": [ref(f"{TASK}_EndTime_Reference_1")]},
    ] + times(ASSUMING, "task:assuming_device_library_task_times")
    graph += new
    times_task = by_id["task:assuming_device_library_task_times"]
    determines = times_task.get("cpo:determines")
    times_task["cpo:determines"] = (determines if isinstance(determines, list) else [determines]) + [ref(f"{ASSUMING}_StartTime_Reference_1")]
    flask = by_id[FLASK]
    flask["cpo:hasUsageHistory"] = [ref(TASK)]
    flask["cpo:lastUsedPurpose"] = ref(TASK)
    flask["cpo:lastUsedTime"] = ref(f"{TASK}_EndTime")
    text = json.dumps(data, indent=2, ensure_ascii=False)
    LIB.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print("Commissioning of the flask added.")


if __name__ == "__main__":
    main()
