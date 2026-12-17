import os, re

lucide_keys = set()
pkg_path = "frontend/node_modules/lucide-react/dist/cjs/lucide-react.js"
if os.path.exists(pkg_path):
    with open(pkg_path, "r", encoding="utf-8") as f:
        txt = f.read()
        lucide_keys = set(re.findall(r"exports\.([A-Za-z0-9_]+)\s*=", txt))
print(f"Found {len(lucide_keys)} lucide icons in installed package")

missing = []
for root, dirs, files in os.walk("frontend/src"):
    for file in files:
        if file.endswith((".tsx", ".ts")):
            fp = os.path.join(root, file)
            with open(fp, "r", encoding="utf-8") as f:
                content = f.read()
            for m in re.finditer(r"import\s*\{([^}]+)\}\s*from\s*['\"]lucide-react['\"]", content):
                icons = [x.strip().split(" as ")[0].strip() for x in m.group(1).split(",") if x.strip()]
                for ic in icons:
                    if ic not in lucide_keys and len(lucide_keys) > 0:
                        missing.append((ic, fp))

for ic, fp in missing:
    print(f"MISSING ICON: {ic} in {fp}")
print(f"Total missing: {len(missing)}")
