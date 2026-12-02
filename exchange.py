#!/usr/bin/env python3
"""Record local case inventories, outbound manifests and receipt notices."""
import argparse
import json
from pathlib import Path


def initial_state():
    return {"cases": {}, "dispatches": {}, "arrivals": {}}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def need_text(record, keys):
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    for key in keys:
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"{key} must be a nonempty string")


def insert_unique(table, key, row):
    previous = table.get(key)
    if previous is not None and previous != row:
        raise ValueError(f"{key} has already been used for another record")
    table[key] = row
    return row


def add_case(state, row):
    need_text(row, ("case_id", "origin", "revision"))
    contents = row.get("documents")
    if not isinstance(contents, list) or not contents:
        raise ValueError("a case must have an inventory of documents")
    identities = set()
    for document in contents:
        need_text(document, ("document_id", "label"))
        identifier = document["document_id"]
        if identifier in identities:
            raise ValueError("duplicate document identifier")
        identities.add(identifier)
    key = f'{row["origin"]}/{row["case_id"]}/{row["revision"]}'
    return insert_unique(state["cases"], key, row)


def dispatch(state, row):
    need_text(row, ("dispatch_id", "case_key", "recipient"))
    if row["case_key"] not in state["cases"]:
        raise ValueError("unknown case revision")
    return insert_unique(state["dispatches"], row["dispatch_id"], row)


def acknowledge(state, row):
    need_text(row, ("arrival_id", "dispatch_id", "site"))
    return insert_unique(state["arrivals"], row["arrival_id"], row)


def trace(state, identifier):
    if identifier not in state["dispatches"]:
        raise ValueError("unknown dispatch")
    item = state["dispatches"][identifier]
    arrivals = [row for row in state["arrivals"].values() if row["dispatch_id"] == identifier]
    return {"dispatch": item, "notices": arrivals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path, default=Path("case-book.json"))
    actions = parser.add_subparsers(dest="action", required=True)
    handlers = {"catalog": add_case, "dispatch": dispatch, "arrive": acknowledge}
    for name in handlers:
        actions.add_parser(name).add_argument("record", type=Path)
    actions.add_parser("trace").add_argument("dispatch_id")
    arguments = parser.parse_args()
    try:
        state = read_json(arguments.book) if arguments.book.is_file() else initial_state()
        if arguments.action == "trace":
            result = trace(state, arguments.dispatch_id)
        else:
            result = handlers[arguments.action](state, read_json(arguments.record))
            write_json(arguments.book, state)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
