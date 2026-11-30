"""Read constant baselines straight from the .mdl text so the UI always matches the model."""
import re
from pathlib import Path

_NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def parse_constants(mdl_path: Path) -> dict:
    text = Path(mdl_path).read_text(encoding="utf-8", errors="replace").replace("\r", "")
    body = text.split("\\\\\\---///")[0]
    out = {}
    # "NAME = number" followed by a tab-indented "~" unit line
    for m in re.finditer(rf"^([^\t\n~|=][^\n=]*?)\s*=\s*({_NUM})\s*\n\t~", body, flags=re.M):
        name = m.group(1).strip().strip('"').replace("\\_", "_")
        out[name] = float(m.group(2))
    return out
