from pathlib import Path
import json
import re
import sys

EXPECTED = {
    "Methodology": "knowledge", "Glossary": "knowledge", "Reference": "knowledge",
    "Architecture": "knowledge", "ADR": "knowledge",
    "Vision": "specification", "Actor": "specification", "Product Goal": "specification",
    "Capability": "specification", "Use Case": "specification", "Feature": "specification",
    "Requirement": "specification", "Roadmap": "specification",
    "Epic": "work", "Use-Case Slice": "work", "User Story": "work",
    "Enhancement": "work", "Task": "work", "Bug": "work", "Research": "work",
    "Specification Change": "work",
}
SLUGS = {"Product Goal": "product-goal", "Use Case": "use-case",
         "Use-Case Slice": "use-case-slice", "Specification Change": "specification-change"}
root = Path(__file__).resolve().parents[1] / "ISSUE_TEMPLATE"
errors = []
for issue_type, category in EXPECTED.items():
    filename = SLUGS.get(issue_type, issue_type.lower().replace(" ", "-")) + ".yml"
    path = root / filename
    if not path.is_file():
        errors.append(f"missing form: {filename}")
        continue
    text = path.read_text(encoding="utf-8")
    type_match = re.search(r"^type:\s*(.+)$", text, re.M)
    label_match = re.search(r"^  - \"category:([^\"]+)\"$", text, re.M)
    if not type_match or json.loads(type_match.group(1)) != issue_type:
        errors.append(f"wrong issue type in {filename}")
    if not label_match or label_match.group(1) != category:
        errors.append(f"wrong category label in {filename}")
    if '  - "needs-triage"' not in text or "body:" not in text:
        errors.append(f"missing triage label or body in {filename}")
forms = list(root.glob("*.yml"))
if len(forms) != len(EXPECTED) + 1:
    errors.append(f"expected {len(EXPECTED)} forms plus config.yml; found {len(forms)} YAML files")
if not (root / "config.yml").is_file() or "blank_issues_enabled: false" not in (root / "config.yml").read_text():
    errors.append("issue form config must disable uncategorized blank issues")
if errors:
    print("\n".join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f"validated {len(EXPECTED)} issue forms and config")
