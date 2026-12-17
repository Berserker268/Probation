"""Compare static graphics calls in the application and tests to the Lab 3 template."""
import ast
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "3D_OpenGL_Intro.py"


def calls(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8-sig"))
    aliases = {
        item.asname: item.name
        for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
        for item in node.names if item.asname
    }
    found = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Name):
            name = aliases.get(node.func.id, node.func.id)
        elif isinstance(node.func, ast.Attribute):
            name = node.func.attr
        else:
            continue
        if re.match(r"gl(?:u|ut)?[A-Z]", name):
            found.add(name)
    return found


def main():
    files = set(ROOT.glob("*.py")) - {TEMPLATE}
    for package in ROOT.iterdir():
        if (package / "__init__.py").is_file():
            files.update(package.rglob("*.py"))
    used = set().union(*(calls(path) for path in files))
    extra = used - calls(TEMPLATE)
    if extra:
        raise SystemExit(f"Outside template: {sorted(extra)}")
    print(f"All {len(used)} graphics calls across {len(files)} files match the template.", *sorted(used))


if __name__ == "__main__":
    main()
