import requests

from nebrains.config import NEBRAINS_TOOLS_INGESTION_BASEURL as BASEURL
from .const import JobStatus


def get_status(id: str):
    resp = requests.get(f"{BASEURL}/workflow/{id}")
    resp.raise_for_status()
    json_resp = resp.json()
    return json_resp


def submit(
    name: str, *, track_provenance: bool = False, token: str, **kwargs
) -> JobStatus:
    from .workflow_template import _find

    wft = _find(name=name)
    if len(wft) == 0:
        raise FileNotFoundError
    if len(wft) > 1:
        raise RuntimeError
    (wft,) = wft

    missing_required = []
    extra_kwarg = []
    for param_name in wft["required"]:
        if param_name not in kwargs:
            missing_required.append(param_name)
    for param_name in kwargs.keys():
        if param_name not in wft["param_names"]:
            extra_kwarg.append(param_name)

    if len(missing_required) > 0 or len(extra_kwarg) > 0:
        msg = "Error submitting: "
        if len(missing_required) > 0:
            msg += "The following param_names are required, but not present: "
            msg += ", ".join(missing_required)
        if len(extra_kwarg):
            msg += "The following param_names are not listed, but are provided: "
            msg += ", ".join(extra_kwarg)
        raise RuntimeError(msg)

    resp = requests.post(
        f"{BASEURL}/workflow",
        params={
            "track_provenance": track_provenance,
        },
        headers={
            "Authorization": f"Bearer {token}",
            "Content-type": "application/json",
        },
        json={"workflow_spec": {"name": name, **kwargs}},
    )
    resp.raise_for_status()
    return resp.json()
