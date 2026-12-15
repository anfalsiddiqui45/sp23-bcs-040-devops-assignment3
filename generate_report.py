import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

source, destination = map(Path, sys.argv[1:3])
root = ET.parse(source).getroot()
suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
tests = failures = errors = skipped = 0
details = []
for suite in suites:
    for case in suite.findall("testcase"):
        tests += 1
        result = "passed"
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                if tag == "failure": failures += 1
                elif tag == "error": errors += 1
                else: skipped += 1
                result = tag
                break
        details.append({"test": f"{case.get('classname', '')}.{case.get('name', '')}".strip("."), "result": result})
report = {"summary": {"total": tests, "passed": tests - failures - errors - skipped,
                      "failed": failures + errors, "skipped": skipped}, "tests": details}
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(report, indent=2))
