"""Run with Python 3 and PyYAML next to a checkout of celery-web/leaf-lab."""
import hashlib
import json
import zipfile
from pathlib import Path

import yaml

site = Path(__file__).resolve().parent
source = site.parent / "leaf-lab" / "skills" / "celery-leaf-lab"
files = ("SKILL.md", "LICENSE", "agents/openai.yaml")
payload = {name: (source / name).read_bytes() for name in files}
frontmatter = yaml.safe_load(payload["SKILL.md"].decode().split("---", 2)[1])
if frontmatter["name"] != source.name or frontmatter["license"] != "MIT-0":
    raise ValueError("Check the skill name and license before publishing")

output = site / ".well-known" / "agent-skills"
output.mkdir(parents=True, exist_ok=True)
archive = output / (source.name + ".zip")
with zipfile.ZipFile(archive, "w") as bundle:
    for name, data in payload.items():
        info = zipfile.ZipInfo(name)
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        bundle.writestr(info, data)

index = {
    "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
    "skills": [{
        "name": source.name,
        "type": "archive",
        "description": frontmatter["description"],
        "url": "/" + archive.relative_to(site).as_posix(),
        "digest": "sha256:" + hashlib.sha256(archive.read_bytes()).hexdigest(),
    }],
}
(output / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
