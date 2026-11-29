# Context ontologies for chemical experiments

**Two ontologies with SHACL shapes and a Python generator that describe chemical experiments as
RO-Crates, together with the context needed to reuse their data.**

This repository accompanies the master thesis "From Data to Knowledge in Automated Laboratories:
Semantic Enrichment of Experimental Data" (Laura Fadler, Chair of Process Systems Engineering (SVT),
RWTH Aachen University, with external supervision at the University of Cambridge, 2026).

In short: a generator turns an ELN export (or lab files) plus a setup sheet into an RO-Crate
(`ro-crate-metadata.json`, JSON-LD). It is built on two ontologies developed in the thesis:

- **HLO** (Higher Level Ontology): levels of description (library entry / series / experiment),
  Actual, Evidence and Reference, and the context requirements
- **CPO** (Chemical Process Ontology): devices, materials, phases, molecules, reactions, tasks

SHACL shapes check whether a crate contains everything its context requires. Every answer the
generator receives is recorded together with its source in an answer file, so it is always clear
where a value comes from.

## Where to start reading

- [`docs/shape_overview.html`](docs/shape_overview.html): the 89 context requirements - what each one
  asks, how its SHACL shape checks it, and a short guide to the terms. GitHub shows HTML files only as
  source: download the file and open it in a browser.
- [`docs/property_overview.html`](docs/property_overview.html) and
  [`docs/property_overview/`](docs/property_overview/README.md): which properties each class has on
  each level (the Markdown version is readable directly on GitHub).
- [`docs/class_maps.html`](docs/class_maps.html): one map per class - the classes it points at,
  through which properties, and how strongly they are asked for.
- [`docs/rules_crate.md`](docs/rules_crate.md): the rules every crate follows; the ontologies,
  requirements and shapes refer to them by number ("rule 7.16").
- [`ontologies/`](ontologies/) and [`shapes/`](shapes/): the two ontologies and the SHACL shapes.
- A finished crate, e.g.
  [`projects/amidation_ai4green_ai4_001/crate_completed/ro-crate-metadata.json`](projects/amidation_ai4green_ai4_001/crate_completed/ro-crate-metadata.json)
  (large - better downloaded than opened on GitHub).

## Example series

| Folder | What it is | Included |
|---|---|---|
| `projects/amidation_ai4green_ai4_001/` | amide coupling from the public AI4Green example export of the ELN Consortium | everything: input, setup sheet, answer file, curation files, crate, reports |
| `projects/fdca_cl2_elabftw_7849/` | chlorination of 2,5-furandicarboxylic acid to FDCA-Cl2, from an eLabFTW record (RWTH Aachen); only the two steps ticked as finished in the record | everything: input, setup sheet, answer file, curation files, crate, reports |
| `projects/fdca_cl2_elabftw_7849_all_steps/` | the same record, with all six steps of the procedure assumed done as written | everything: input, setup sheet, answer file, curation files, crate, reports |
| `projects/pba_synthesis/` | synthesis of Prussian blue analogues by co-precipitation in an annular flow reactor (Accelerated Materials), two experiments, lab files only (no ELN) | everything: input, setup sheet, answer file, curation files, crate, reports |
| `projects/hydrogenation_rdy_2026_09/` | batch hydrogenation of adiponitrile over platinum, two experiments, lab files only (no ELN) | the crate and its reports; the input files are not included yet |

The thesis uses further example series. Their data belong to other people and are not part of this
repository yet.

## Layout

```
projects/<crate_identifier>/ one folder per series (the identifier is the crate's short name)
  input/                     ELN export and lab files the crate is built from
  core/                      core files of the ELN records (neutral JSON)
  curation/                  PubChem answers, curation decisions of this series
  setup.yaml                 setup sheet: what only a person knows about the setup
  answers.txt                answer file: every answer of the generator, with its source
  crate/                     ro-crate-metadata.json and file overviews (open series)
  crate_completed/           instead of crate/ once the series is completed
  reports/                   SHACL baseline, RO-Crate validator, coverage, key catalogue
libraries/                   the libraries (*_library.jsonld) - fixed entries the crates point to
ontologies/                  HigherLevelOntology.rdf, ChemicalProcessOntology.rdf
shapes/                      context requirements, data quality, quantity kinds, functions (SHACL)
generator/
  main.py, path_definitions.py   entry point; every path of the project
  creation/, helpers/            building the crate
  config/                        units and quantity kinds, prefix table
  interfaces/eln/                ELN reader, profiles (AI4Green, Chemotion, eLabFTW), adapter (see its README)
  interfaces/pubchem/            PubChem lookup
  workflow/                      new project, isolated copy, answer driver, SHACL, reports,
                                 library checks and entries, the three overviews in docs/
  tests/                         tests of the generator (run_all_tests.py runs every <name>_test.py)
docs/                        overviews, rules, guide for a new series, how to add library entries
```

## Running it

With Python 3.14 and `pip install -r dependencies.txt`, from the repository root:

```
# check a crate against the shapes
python generator/workflow/run_shacl.py --crate projects/amidation_ai4green_ai4_001/crate_completed/ro-crate-metadata.json

# check the libraries and the context requirements
python generator/workflow/run_shacl.py --libraries
python generator/workflow/check_library_consistency.py
python generator/workflow/check_context_requirements_consistency.py

# start a new series of your own (walk-through: docs/new_series_guide.md)
python generator/workflow/new_project.py <crate_identifier> [--eln <export.eln> | --experiments <n>]
```

Several tests and checks need internet access (the RO-Crate JSON-LD context, PubChem, QUDT). Some
tests refer to example series that are not part of this repository. The generator commits the
libraries to Git at the end of a real run, so run it in a clone of this repository, not in a
downloaded ZIP.

## Notes on this version

- The libraries are shared by all series, so they also contain entries from series that are not
  published here; some usage histories therefore point to crates that are not in this repository.
- The overviews in `docs/` were generated with all example series of the thesis. Built again in
  this repository, their usage counts change, so the `--check` of the overview scripts reports them
  as out of date here.
- The crates record the Git commit of the library state they were built against. Those commits
  belong to the development repository and do not exist here.
- Comments in the libraries and curation files often say who suggested or confirmed a value
  (including "suggested by Claude Code", an AI coding assistant used during development). This
  provenance is kept on purpose.
- The namespaces `http://www.semanticweb.org/lf576/...` and `http://example.org/...` are
  placeholders of this version.

## Citation

If you use this work, please cite the thesis:

Laura Fadler. *From Data to Knowledge in Automated Laboratories: Semantic Enrichment of
Experimental Data.* Master thesis, RWTH Aachen University, 2026.


## Acknowledgements and sources of the data

The example series are based on data that others kindly made available:

- **Chlorination of FDCA** (`fdca_cl2_elabftw_7849`, `fdca_cl2_elabftw_7849_all_steps`): Lennard Schulte
  (Chair of Process Systems Engineering, RWTH Aachen University) provided the eLabFTW record.
- **Wood fractionation** (`chemotion_example`): Congjian Lin contributed to the Chemotion ELN setup and provided the demo dataset on which this series is based.
- **Synthesis of Prussian blue analogues** (`pba_synthesis`): Chuyue Li shared the data, and Meng Kong
  described the experiments together with me.
- **Amidation** (`amidation_ai4green_ai4_001`): the public AI4Green example export from the repository
  of the ELN Consortium, [TheELNFileFormat](https://github.com/TheELNConsortium/TheELNFileFormat).
- **Hydrogenation** (`hydrogenation_rdy_2026_09`): a case study from the lecture material
  "Kinetics and Mass Transfer in Multiphase Catalytic Hydrogenations" by Alexei A. Lapkin (2016).

Many thanks to all of them.


## Licence

## Licence

Unless stated otherwise, the contents of this repository are licensed under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
(see [`LICENSE`](LICENSE.txt)). If you reuse material from this repository, please cite the thesis as given above.

Third-party material keeps its own licence:
- `projects/amidation_ai4green_ai4_001/input/eln/ai4green_export_workbook_2024-08-27.eln` (and its copy in
  `input/additional_files_for_crate/`): example export from
  [TheELNFileFormat](https://github.com/TheELNConsortium/TheELNFileFormat), MIT licence.
- `projects/fdca_cl2_elabftw_7849/` and `projects/fdca_cl2_elabftw_7849_all_steps/`: based on an eLabFTW
  export licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); these
  folders are licensed under CC BY-NC-SA 4.0 as well.
