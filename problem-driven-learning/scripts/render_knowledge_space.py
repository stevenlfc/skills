"""Render three offline HTML views from a shared knowledge.json."""

import argparse
import json
from pathlib import Path


STAGES = {
    1: "01-problem.html",
    2: "02-map.html",
    3: "03-mechanisms.html",
}


def validate(model, stages):
    for key in ("title", "updated", "current", "problem", "planes", "links", "investigations", "updates"):
        if key not in model:
            raise ValueError(f"Missing model field: {key}")
    planes = set()
    nodes = set()
    for plane in model["planes"]:
        plane_id = plane["id"]
        if not isinstance(plane_id, str) or not plane_id or "/" in plane_id or plane_id in planes:
            raise ValueError(f"Invalid or duplicate plane ID: {plane_id!r}")
        planes.add(plane_id)
        local = set()
        for node in plane["nodes"]:
            node_id = node["id"]
            if not isinstance(node_id, str) or not node_id or "/" in node_id or node_id in local:
                raise ValueError(f"Invalid or duplicate node ID: {plane_id}/{node_id}")
            local.add(node_id)
            nodes.add(f"{plane_id}/{node_id}")
        if not local and 2 in stages:
            raise ValueError(f"Knowledge map plane has no nodes: {plane_id}")
        for edge in plane.get("edges", []):
            for endpoint in (edge["from"], edge["to"]):
                if endpoint not in local:
                    raise ValueError(f"Unknown local edge endpoint: {plane_id}/{endpoint}")
    if 2 in stages and not planes:
        raise ValueError("Stage 2 requires one or more populated planes")
    current = model["current"]
    if (current.get("plane") or current.get("node")) and f'{current.get("plane")}/{current.get("node")}' not in nodes:
        raise ValueError("Current learning position must refer to an existing node")
    for edge in model["links"]:
        if any(edge[key] not in nodes for key in ("from", "to")):
            raise ValueError(f"Unknown cross-plane edge endpoint: {edge}")
    investigation_ids = set()
    for item in model["investigations"]:
        if item["ref"] not in nodes:
            raise ValueError(f"Unknown investigation node: {item['ref']}")
        if item["id"] in investigation_ids:
            raise ValueError(f"Duplicate investigation ID: {item['id']}")
        investigation_ids.add(item["id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("knowledge", type=Path)
    stage_arg = parser.add_mutually_exclusive_group()
    stage_arg.add_argument("--stage", type=int, choices=STAGES, help="Choose a stage. Default: 1.")
    stage_arg.add_argument("--all", action="store_true", help="Render all three stages after approval.")
    parser.add_argument("--preview", action="store_true",
                        help="Render one stage 2/3 review from a JSON file inside a reviews directory.")
    args = parser.parse_args()
    selected = list(STAGES) if args.all else [args.stage or 1]
    if args.preview and (args.stage not in (2, 3) or args.knowledge.resolve().parent.name != "reviews"):
        parser.error("--preview requires --stage 2 or 3 and a JSON file inside a reviews directory")
    try:
        model = json.loads(args.knowledge.read_text(encoding="utf-8-sig"))
        validate(model, selected)
        if not args.preview:
            approvals = model.get("approved", {})
            required = {key for stage in selected if stage >= 2 for key in range(2, stage + 1)}
            for stage in sorted(required):
                proposal = approvals.get(str(stage)) if isinstance(approvals, dict) else None
                if not isinstance(proposal, str) or not proposal.strip():
                    raise ValueError(f"Official render requires an approved proposal ID for stage {stage}")
    except (TypeError, KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))

    template = Path(__file__).with_name("knowledge_space.html").read_text(encoding="utf-8")
    published = selected if args.preview else [
        stage for stage, filename in STAGES.items() if stage in selected or args.knowledge.with_name(filename).exists()
    ]
    for stage in selected:
        output = args.knowledge.with_suffix(".html") if args.preview else args.knowledge.with_name(STAGES[stage])
        view = dict(model)
        view["preview"] = args.preview
        if stage == 1:
            view["links"] = []
            view["investigations"] = []
            view["updates"] = []
            current = model["current"]
            view["planes"] = [
                {"id": plane["id"], "title": plane["title"], "nodes": [
                    {"id": node["id"], "title": node["title"]}
                    for node in plane["nodes"] if node["id"] == current.get("node")
                ]}
                for plane in model["planes"] if plane["id"] == current.get("plane")
            ]
        elif stage == 2:
            view["investigations"] = ([{"ref": item["ref"]} for item in model["investigations"]]
                                      if 3 in published else [])
            view["updates"] = []
        payload = json.dumps(view, ensure_ascii=False, separators=(",", ":"))
        payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        page = (template.replace("__STAGE_NUMBER__", str(stage))
                .replace("__PUBLISHED_STAGES__", json.dumps(published))
                .replace("__OUTPUT_FILE__", json.dumps(output.name))
                .replace("__KNOWLEDGE_DATA__", payload))
        if output.exists() and output.read_text(encoding="utf-8") == page:
            continue
        output.write_text(page, encoding="utf-8", newline="\n")
        print(output)


if __name__ == "__main__":
    main()
