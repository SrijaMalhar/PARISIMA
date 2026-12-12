import json, ast, sys
from IPython.core.inputtransformer2 import TransformerManager
tm = TransformerManager()
for path in sys.argv[1:]:
    nb = json.load(open(path))
    bad = 0
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code":
            continue
        src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
        first = src.split("\n")[0]
        if first.startswith("%%writefile"):
            if first.endswith(".py"):
                try: ast.parse(src.split("\n", 1)[1])
                except SyntaxError as e: print(path, "cell", i, e); bad += 1
            continue
        if first.startswith("%%bash"):
            continue
        try:
            ast.parse(tm.transform_cell(src))
        except SyntaxError as e:
            print(path, "cell", i, e); bad += 1
    print(path, "code cells checked, problems:", bad)
