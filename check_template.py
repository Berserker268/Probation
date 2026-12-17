import ast
from pathlib import Path


def calls(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8-sig"))
    return {node.func.id for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id.startswith("gl")}


used = calls("campus.py") | calls("visibility.py") | calls("controls.py")
extra = used - calls("3D_OpenGL_Intro.py")
if extra:
    raise SystemExit(f"Outside template: {sorted(extra)}")
print(f"All {len(used)} graphics calls match the template:", *sorted(used))
