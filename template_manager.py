import os
import re
import random
from typing import Dict

TEMPLATES_DIR = os.path.join("templates","html")


def list_templates():
    out = []
    if not os.path.isdir(TEMPLATES_DIR):
        return out
    for fname in sorted(os.listdir(TEMPLATES_DIR)):
        if fname.lower().endswith(".html"):
            out.append({"id": fname.replace('.html',''), "filename": fname, "path": os.path.join(TEMPLATES_DIR, fname)})
    return out


def load_template(filename: str) -> str:
    path = os.path.join(TEMPLATES_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def render_template(html: str, context: Dict[str,str]) -> str:
    # simple placeholder replacement {KEY}
    out = html
    for k, v in context.items():
        out = out.replace("{" + k + "}", str(v))
    return out


def sample_context(name="Recipient", tfns=None):
    if not tfns:
        tfns = ["+1-555-010-0001","+1-555-010-0002"]
    return {"NAME": name, "ID": ''.join(random.choices('ABCDEFGH0123456789', k=8)), "TFN": random.choice(tfns)}
