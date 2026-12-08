from typing import TypedDict

class WFParam(TypedDict):
    type: str

class WFTmpl(TypedDict):
    name: str
    desc: str
    param_names: list[str]
    properties: dict[str, WFParam]
    required: list[str]

class JobStatus(TypedDict):
    id: str
    status: str
