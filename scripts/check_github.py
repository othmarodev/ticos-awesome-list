#!/usr/bin/env python3
"""Verifica las entradas src=gh con la API de GitHub: que existan y no esten archivadas.
Avisa (sin fallar) si un repo no recibe cambios hace mas de 24 meses.
Requiere `gh` autenticado (en CI, GH_TOKEN). Uso: python3 scripts/check_github.py
"""
import json, pathlib, subprocess, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = [l.split("\t") for l in (ROOT / "scripts/candidates.tsv").read_text().splitlines()
        if l and not l.startswith("#")]
urls = sorted({p[2] for p in rows if len(p) > 5 and p[5] == "gh"})


def api(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    return (json.loads(r.stdout) if r.returncode == 0 else None), r.stderr.strip()


bad = stale = 0
limit = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=730)
for u in urls:
    parts = u.removeprefix("https://github.com/").strip("/").split("/")
    if len(parts) == 1:  # organizacion o usuario
        data, err = api(f"users/{parts[0]}")
        if not data:
            bad += 1; print(f"MISSING   {u}  ({err[:60]})")
        continue
    data, err = api(f"repos/{parts[0]}/{parts[1]}")
    if not data:
        bad += 1; print(f"MISSING   {u}  ({err[:60]})"); continue
    if data.get("archived"):
        bad += 1; print(f"ARCHIVED  {u}")
    pushed = datetime.datetime.fromisoformat(data["pushed_at"].replace("Z", "+00:00"))
    if pushed < limit:
        stale += 1; print(f"STALE     {u}  (ultimo push {pushed:%Y-%m})")
print(f"{len(urls)} entradas GitHub revisadas, {bad} problema(s), {stale} sin cambios >24 meses")
sys.exit(1 if bad else 0)
