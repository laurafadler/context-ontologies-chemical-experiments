"""
Enter the licence into finished crates, without building them anew.

The licence of a series is the field `licence` in the section `series` of its setup sheet
(projects/<identifier>/setup.yaml). This script writes it into the crate with the same function the
generator uses at the end of a run (creation/root_node_functions.py: set_licence):

  - `license` {"@id": <IRI>} at the root dataset "./",
  - a contextual entity for the licence (@type CreativeWork, name, description), at the end of the graph,
    not in hasPart.

Nothing else in the crate changes - not even dateModified or datePublished of "./". The file is written
as the generator writes it (helpers/file_handling.py: save_jsonld), so a diff shows only the two additions.

Without --write the script only shows, per crate, what it would insert. Run it again with --write to save.

Usage (from the repository root):
    python generator/workflow/set_crate_licence.py                 # every crate: show what would be inserted
    python generator/workflow/set_crate_licence.py --write         # every crate: insert and save
    python generator/workflow/set_crate_licence.py pba_synthesis   # only this crate (several: list them)
"""
import argparse
import copy
import json
import sys
from pathlib import Path

# Runs from generator/workflow/ - the generator has to be on the search path.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import path_definitions  # noqa: E402
from creation.root_node_functions import licence_of_series, set_licence  # noqa: E402
from helpers.file_handling import load_jsonld, save_jsonld  # noqa: E402


def crate_files(identifiers: list) -> list:
    """The crate file of every series (open and completed), or only of the given identifiers."""
    paths = path_definitions.open_crate_paths() + path_definitions.archived_crate_paths()
    if identifiers:
        paths = [p for p in paths if path_definitions.identifier_of_crate(p) in identifiers]
        missing = set(identifiers) - {path_definitions.identifier_of_crate(p) for p in paths}
        if missing:
            sys.exit(f"No crate found for: {', '.join(sorted(missing))}")
    return paths


def main():
    parser = argparse.ArgumentParser(description="Enter the licence of the setup sheet into finished crates.")
    parser.add_argument("identifiers", nargs="*", help="only these crates (default: all)")
    parser.add_argument("--write", action="store_true", help="save the crates (without: only show)")
    args = parser.parse_args()

    for path in crate_files(args.identifiers):
        identifier = path_definitions.identifier_of_crate(path)
        shown = path.relative_to(path_definitions.BASE_FOLDER).as_posix()
        print(f"\n== {identifier}  ({shown})")

        licence = licence_of_series(identifier)
        if not licence:
            print("   The setup sheet names no licence (series.licence) - crate left unchanged.")
            continue

        crate = load_jsonld(path)
        before = copy.deepcopy(crate)
        root_licence, entity = set_licence(crate, licence)
        if crate == before:
            print(f"   Licence already set ({licence}) - nothing to do.")
            continue

        # What changed: the root's license, and the licence entity (new or changed).
        print('   Root "./" gets:    "license": ' + json.dumps(root_licence))
        print("   Licence entity:   " + json.dumps(entity, ensure_ascii=False))
        if args.write:
            save_jsonld(crate, path)
            print("   Saved.")
        else:
            print("   (not saved - run again with --write)")


if __name__ == "__main__":
    main()
