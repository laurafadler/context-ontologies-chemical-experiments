# Archived curation scripts of the eLabFTW case study

Laura Fadler, 09.10.2026: phase the curation scripts out - new library entries are made with
`generator/workflow/library_entries/` (rule 2.16).

- `add_library_entries.py` (02./03.10.2026) - the library entries of Lennard Schulte's record 7849 (FDCA-Cl2
  synthesis); every entry says where it comes from;
- `add_flask_commissioning.py` (03.10.2026) - a usage history for the three-necked flask, starting with an assumed
  commissioning (`Device_Time_R1`, `Device_Information_R3`);
- `add_product_container.py` (04.10.2026) - a container for the isolated product of variant B (all steps).

They ran once; their entries are in the libraries. **Do not run them again** - each stops at an entry that exists,
and their paths still assume the folder `curation/`. The last state in `curation/` is commit `c490264`.
