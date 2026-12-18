#!/usr/bin/env python3
"""Build a curated source handover without reading secrets or live cache data."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "generated-artifacts" / "cns-handover"
OUTPUT.mkdir(parents=True, exist_ok=True)
runtime = {"react", "react-dom", "cors", "dotenv", "express", "node-cron", "node-fetch"}
build = {"@tailwindcss/postcss", "postcss", "tailwindcss", "tsx", "typescript",
         "vite", "esbuild", "@types/node", "@types/react", "@types/react-dom",
         "@types/express"}
manifest = json.loads((ROOT / "package.json").read_text())
all_deps = {**manifest.get("dependencies", {}), **manifest.get("devDependencies", {})}

with tempfile.TemporaryDirectory(dir=OUTPUT) as temp:
    root = Path(temp) / "cns-calendar-handover"
    source = root / "calendar-source"
    records = []

    def put(relative, content, provenance):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        data = content.encode() if isinstance(content, str) else content
        path.write_bytes(data)
        records.append({"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
                        "provenance": provenance})

    for folder in ("src", "server", "public"):
        for item in sorted((ROOT / folder).rglob("*")):
            if not item.is_file() or item.is_symlink() or item.suffix == ".code-workspace":
                continue
            relative = item.relative_to(ROOT).as_posix()
            if item.suffix == ".json":
                # Never copy supplied/demo records that may contain customer data.
                put("calendar-source/" + relative, "[]\n", "Demo data replaced with empty array")
            else:
                put("calendar-source/" + relative, item.read_bytes(), "Source snapshot")
    for relative in ("index.html", "vite.config.js", "postcss.config.js",
                     "tailwind.config.js", "script/build.ts"):
        put("calendar-source/" + relative, (ROOT / relative).read_bytes(), "Source snapshot")
    curated = {
        "name": "cns-job-calendar-source",
        "version": "1.0.0",
        "private": True,
        "type": "module",
        "license": manifest.get("license", "UNLICENSED"),
        "description": "Porting reference; integrate using the CNS dependency and build conventions",
        "scripts": {
            "dev:web": "vite --host 0.0.0.0 --port 5000",
            "dev:api": "node server/index.js",
            "build": "tsx script/build.ts",
            "start": "NODE_ENV=production node dist/index.mjs",
            "test": "node --test server/case-sync.test.js",
        },
        "dependencies": {key: all_deps[key] for key in sorted(runtime)},
        "devDependencies": {key: all_deps[key] for key in sorted(build)},
    }
    put("calendar-source/package.json", json.dumps(curated, indent=2) + "\n",
        "Curated dependency reference; standalone commands aligned to supplied source")
    tsconfig = {
        "include": ["src/**/*", "server/**/*"],
        "exclude": ["node_modules", "dist", "dist-v2"],
        "compilerOptions": {
            "noEmit": True, "module": "ESNext", "moduleResolution": "bundler",
            "target": "ES2022", "jsx": "preserve", "allowJs": True,
            "skipLibCheck": True, "esModuleInterop": True,
            "types": ["node", "vite/client"],
        },
    }
    put("calendar-source/tsconfig.json", json.dumps(tsconfig, indent=2) + "\n",
        "Reference include paths aligned to supplied source; CNS owns typecheck policy")
    for item in sorted((ROOT / "docs/cns-handover").iterdir()):
        if item.is_file():
            put(item.name, item.read_bytes(), "Handover documentation")
    # Scan only the curated payload, never environment files or live records.
    forbidden = re.compile(r"replit", re.I)
    private_key = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
    for record in records:
        text = (root / record["path"]).read_text()
        if forbidden.search(text) or private_key.search(text):
            raise RuntimeError("Delivery content check failed: " + record["path"])
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    put("MANIFEST.json", json.dumps({
        "sourceRevision": revision,
        "note": "Working-tree source snapshot; per-file checksums identify delivered content.",
        "excluded": ["Git history", "live cache", "secrets", "uploaded files",
                     "internal workspace metadata", "repository deployment scripts",
                     "original broad dependency manifest and lockfile", "compiled output"],
        "files": records.copy(),
    }, indent=2) + "\n", "Package inventory")
    put("SHA256SUMS", "".join(f'{r["sha256"]}  {r["path"]}\n' for r in records),
        "Payload checksums")
    archive = OUTPUT / "cns-calendar-handover.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for item in sorted(root.rglob("*")):
            if item.is_file():
                bundle.write(item, "cns-calendar-handover/" + item.relative_to(root).as_posix())
    # Supply the agent brief separately for easy reading before extracting.
    (OUTPUT / "AGENT_INSTRUCTIONS.md").write_bytes(
        (root / "AGENT_INSTRUCTIONS.md").read_bytes())
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
    print(json.dumps({"archive": str(archive.relative_to(ROOT)),
                      "files": len(records), "bytes": archive.stat().st_size,
                      "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}, indent=2))
