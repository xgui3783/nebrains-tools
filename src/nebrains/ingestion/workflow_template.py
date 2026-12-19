import json
import sys
from textwrap import dedent

from nebrains.config import NEBRAINS_TOOLS_INGESTION_BASEURL as BASEURL
from .util import iter_paginate
from .const import WFTmpl


def _find(name: str = None):
    workflowspecs: list[WFTmpl] = list(iter_paginate(f"{BASEURL}/workflow_specs"))
    return [s for s in workflowspecs if name is None or s["name"] == name]


def ls(format: str = "column"):
    wfts = _find()
    if format == "json":
        print(json.dumps(wfts), file=sys.stderr)
        return
    if format != "column":
        raise ValueError(f"Unknown format: {format!r}, expected 'column' or 'json'")
    width = max((len(wft['name']) for wft in wfts), default=0)
    for wft in wfts:
        first_line = wft['desc'].splitlines()[0] if wft['desc'] else ""
        print(f"{wft['name']:<{width}}  {first_line}", file=sys.stdout)


def show(name: str, format: str = "column"):
    single = _find(name=name)
    if len(single) == 0:
        raise FileNotFoundError
    if len(single) > 1:
        raise RuntimeError
    single, = single
    if format == "json":
        print(json.dumps(single), file=sys.stderr)
        return
    if format != "column":
        raise ValueError(f"Unknown format: {format!r}, expected 'column' or 'json'")
    properties = single.get('properties', {})
    param_names = single['param_names']
    width = max((len(name) for name in param_names), default=0)
    params = "\n        ".join(
        f"{name:<{width}}  {properties.get(name, {}).get('type', 'unknown')}"
        for name in param_names
    )
    msg = dedent(f"""{single['name']}
    {single['desc']}

    param_names:
        {params}

    required:
        {", ".join(single['required'])}
    """)
    print(msg, file=sys.stdout)
