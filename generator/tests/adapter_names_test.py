"""
Test of answers of the adapter (interfaces/eln/adapter.py) added for the eLabFTW case study: a transfer a task aims at, written readably in the sheet ("<species> from <phase> to
<phase>"), is found among the generator's options; "reactions: []" answers the question which
reactions are relevant with none; lower and upper bounds have their unit (bounds_unit). Uses the sheets
of projects/fdca_cl2_elabftw_7849 and fdca_cl2_elabftw_7849_all_steps.

Run from the repository root:
    python generator/tests/adapter_names_test.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "generator"))

from interfaces.eln.adapter import SetupAdapter  # noqa: E402

adapter = SetupAdapter(ROOT / "projects/fdca_cl2_elabftw_7849/setup.yaml", ROOT)
OPTIONS = [
    "Transfer 25-Furandicarboxylic acid-PortCrossing-from-FDCA Phase-to-Liquid Phase three neck flask 100mL 01 opening SeriesSpecific",
    "Transfer Thionyl chloride-PortCrossing-from-SOCl2 Phase-to-Liquid Phase three neck flask 100mL 01 opening SeriesSpecific",
    "Transfer NN-Dimethylformamide-PortCrossing-from-DMF Phase-to-Liquid Phase three neck flask 100mL 01 opening SeriesSpecific",
]
ok = True


def check(label, got, wanted):
    global ok
    good = got == wanted
    ok &= good
    print(f"{'ok ' if good else 'FAIL'} {label:55} {got!r}")


check("readable transfer -> its option", adapter._transfer_option(OPTIONS, "Thionyl chloride from SOCl2_Phase to Liquid_Phase"), OPTIONS[1])
check("species with digits and commas", adapter._transfer_option(OPTIONS, "2,5-Furandicarboxylic acid from FDCA_Phase to Liquid_Phase"), OPTIONS[0])
check("wrong phase -> nothing", adapter._transfer_option(OPTIONS, "Thionyl chloride from DMF_Phase to Liquid_Phase"), None)
check("not a transfer -> nothing", adapter._transfer_option(OPTIONS, "Thionyl chloride"), None)
check("two fitting options -> nothing", adapter._transfer_option(OPTIONS + [OPTIONS[1].replace("SeriesSpecific", "Copy")],
                                                                  "Thionyl chloride from SOCl2_Phase to Liquid_Phase"), None)
answer = adapter(key="series:1/task:Adding_DMF/aims_at", prompt="", options=OPTIONS, answer_type=str, required=False, stored=None)
check("aims_at of a task from the sheet", answer[0] if answer else None, OPTIONS[2])
answer = adapter(key="fixed/reactions", prompt="", options=None, answer_type=str, required=False, stored=None)
check("reactions: [] -> none", answer[0] if answer else None, "")
# Bounds (lower/upper) have a common unit: bounds_unit (the variant with all steps).
both = SetupAdapter(ROOT / "projects/fdca_cl2_elabftw_7849_all_steps/setup.yaml", ROOT)
answer = both(key="series:1/experiment:1/material:Reaction_Mixture/phase:Liquid_Phase/temperature/reference_bounds_unit",
              prompt="", options=["unit:DEG_C", "unit:K", "No unit / not applicable"], answer_type=str, required=False, stored=None)
check("unit of lower/upper bounds", answer[0] if answer else None, "DEG_C")
# The concentration of a species is asked at the species itself, without "concentration/" (Chemotion):
# answered from the value with "quantity: concentration", its quantity kind from "quantity_kind".
chemotion = SetupAdapter(ROOT / "projects/chemotion_example/setup.yaml", ROOT)
PD = "series:1/experiment:1/material:Catalyst_Charge/phase:Catalyst_Charge_Phase/species:Palladium/"
KINDS = ["AmountOfSubstanceConcentration", "MassConcentration", "MassFraction", "MoleFraction", "PartialPressure", "VolumeFraction"]
for field, options, wanted in (("reference_quantity_kind", KINDS, "MassFraction"),
                               ("reference_scalar_value", None, "5 %"),
                               ("reference_type", ["Literature", "Assumption", "Planned"], "Literature")):
    answer = chemotion(key=PD + field, prompt="", options=options, answer_type=str, required=False, stored=None)
    check(f"concentration of a species: {field}", answer[0] if answer else None, wanted)
# "No further one" needs the list of the place answered first, as in a run.
chemotion(key=PD + "quantities_with_reference", prompt="", options=["concentration", "mass", "amountofsubstance"],
          answer_type=str, required=False, stored=None)
answer = chemotion(key=PD + "reference:2/have_another_reference", prompt="", options=None, answer_type=str, required=False, stored=None)
check("concentration of a species: no second reference", answer[0] if answer else None, "No")
answer = chemotion(key=PD + "mass/evidence_scalar_value", prompt="", options=None, answer_type=str, required=False, stored=None)
check("mass of the species stays its own quantity", answer[0] if answer else None, "5")
# A task of only some experiments (field "experiments"): named per experiment, not for the series, and a part
# of its section only there.
pba = SetupAdapter(ROOT / "projects/pba_synthesis/setup.yaml", ROOT)
ONLY_2 = ["Running the K1 reactor a second time", "Emptying the waste beaker"]
for number, wanted in ((1, ""), (2, "; ".join(ONLY_2))):
    answer = pba(key=f"series:1/experiment:{number}/extra_task_names", prompt="", options=None, answer_type=str, required=False, stored=None)
    check(f"tasks of only experiment {number}", answer[0] if answer else None, wanted)
answer = pba(key="series:1/extra_task_names", prompt="", options=None, answer_type=str, required=False, stored=None)
check("a task of one experiment is no task of the series", any(name in (answer or ("",))[0] for name in ONLY_2), False)
answer = pba(key="series:1/task:Main_operation/same_parts_in_all_experiments", prompt="", options=["Yes", "No"], answer_type=str,
             required=False, stored=None)
check("its section varies", answer[0] if answer else None, "No")
SECTION = ["Running the K1 reactor", "Running the K1 reactor a second time", "Entering the run parameters", "Taking a sample",
           "Logging the run"]
for number, second in ((1, False), (2, True)):
    answer = pba(key=f"series:1/experiment:{number}/task:Main_operation/parts", prompt="", options=SECTION, answer_type=str,
                 required=False, stored=None)
    check(f"part of its section in experiment {number}", "a second time" in (answer or ("",))[0], second)
# Planned once, assumed twice (the second run): it occurred twice; the first occurrence has both statements.
RUN = ("series:1/experiment:2/occurrences/place:k1_mfc_flow_channel_outlet/"
       "transfer:Nitrogen-PortCrossing-from-Stream_Air_MFC_Phase-to-Stream_Air_Feed_Phase/")
answer = pba(key=RUN + "number_of_occurrences", prompt="", options=None, answer_type=str, required=False, stored=None)
check("counts of different statements -> the largest", answer[0] if answer else None, "2")
for k, wanted in ((1, "Planning the series"), (2, "Assuming that the PBA formed")):
    answer = pba(key=f"series:1/experiment:2/task:for-PBA_Ferrocyanide_Mn_Ni_Occurrence_{k}_Status_Reference_1_ExperimentSpecific/name",
                 prompt="", options=None, answer_type=str, required=False, stored=None)
    check(f"first statement of occurrence {k} names its task", answer[0] if answer else None, wanted)
print("ALL OK" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
