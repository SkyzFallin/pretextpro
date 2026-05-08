from __future__ import annotations

import json
import zipfile
from typing import Any


def write_bundle(path: str, *, plan_md: str, plan_json: dict[str, Any]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("plan.md", plan_md)
        z.writestr("plan.json", json.dumps(plan_json, indent=2, ensure_ascii=False, default=str))
        z.writestr(
            "README.txt",
            "pretextpro evidence bundle\n"
            "Authorized red-team use only. Do not redistribute outside the engagement.\n",
        )
