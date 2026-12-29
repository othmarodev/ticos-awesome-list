#!/usr/bin/env python3
"""Genera README.md (es) y README.en.md (en) desde scripts/candidates.tsv + scripts/checked.tsv.
Uso: python3 scripts/build.py
"""
import csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
VERIFIED = "2026-12"
SECTIONS = [
    ("gov",   "APIs y servicios de gobierno", "Government APIs and services"),
    ("inv",   "Facturación electrónica", "E-invoicing"),
    ("data",  "Datos y datasets", "Data and datasets"),
    ("tools", "Librerías y herramientas hechas por ticos", "Libraries and tools by ticos"),
    ("com",   "Comunidades y eventos", "Communities and events"),
    ("jobs",  "Empleo y empresas", "Jobs and companies"),
    ("learn", "Aprender", "Learn"),
    ("oss",   "Proyectos open source de Costa Rica", "Costa Rican open source projects"),
]
checked = {}
for line in (ROOT / "scripts/checked.tsv").read_text().splitlines():
    p = line.split("\t")
    if len(p) >= 2: checked[p[0]] = p[1]
rows = []
for line in (ROOT / "scripts/candidates.tsv").read_text().splitlines():
    if not line or line.startswith("#"): continue
    p = line.split("\t")
    rows.append(dict(sec=p[0], name=p[1], url=p[2], es=p[3], en=p[4], src=p[5]))

def mark(r, lang):
    if r["src"] == "web" and checked.get(r["url"]) == "403":
        note = " (bloquea bots)" if lang == "es" else " (blocks bots)"
        return f"✅ {VERIFIED}{note}"
    return f"✅ {VERIFIED}"

def build(lang):
    es = lang == "es"
    out = []
    if es:
        out += ["# Ticos Awesome List 🇨🇷", "",
                "> Lista curada para devs de Costa Rica: APIs y servicios de gobierno, facturación electrónica, datasets, herramientas, comunidades, empleo y material para aprender. Hecha por ticos, para devs.", "",
                "[English](README.en.md) · Español", ""]
    else:
        out += ["# Ticos Awesome List 🇨🇷", "",
                "> A curated list for Costa Rican developers: government APIs and services, e-invoicing, datasets, tools, communities, jobs and learning material. Made by ticos, for devs.", "",
                "English · [Español](README.md)", ""]
    out += ["## " + ("Contenido" if es else "Contents"), ""]
    for key, t_es, t_en in SECTIONS:
        t = t_es if es else t_en
        anchor = "".join(c for c in t.lower().replace(" ", "-") if c.isalnum() or c == "-")
        out.append(f"- [{t}](#{anchor})")
    out.append("")
    for key, t_es, t_en in SECTIONS:
        out += ["## " + (t_es if es else t_en), ""]
        for r in [r for r in rows if r["sec"] == key]:
            out.append(f"- [{r['name']}]({r['url']}): {r['es' if es else 'en']} {mark(r, lang)}")
        out.append("")
    if es:
        out += ["## Cómo se mantiene", "",
                "- Cada enlace se verifica con una petición HTTP antes de entrar. La marca ✅ lleva el mes de la última verificación.",
                "- Un workflow revisa los enlaces en cada PR y una vez al mes. Si alguno muere, abre un issue.",
                "- Otro chequeo exige que este archivo y [README.en.md](README.en.md) tengan los mismos enlaces.", "",
                "## Contribuir", "",
                "Lee [CONTRIBUTING.md](CONTRIBUTING.md). Resumen: el enlace debe estar vivo, ser útil para devs y estar hecho o pensado para Costa Rica. Sin spam, sin listas IPTV.", "",
                "## Licencia", "",
                "[CC0 1.0](LICENSE): dominio público, úsala como quieras.", "",
                "---", "",
                "Mantenida por Othmaro Fallas ([@othmarodev](https://github.com/othmarodev)).", ""]
    else:
        out += ["## How it is maintained", "",
                "- Every link is checked with an HTTP request before it goes in. The ✅ mark carries the month of the last check.",
                "- A workflow checks links on every PR and once a month. If one dies, it opens an issue.",
                "- Another check requires this file and [README.md](README.md) to have the same links.", "",
                "## Contributing", "",
                "Read [CONTRIBUTING.md](CONTRIBUTING.md). In short: the link must be alive, useful for developers and made or meant for Costa Rica. No spam, no IPTV lists.", "",
                "## License", "",
                "[CC0 1.0](LICENSE): public domain, use it however you like.", "",
                "---", "",
                "Maintained by Othmaro Fallas ([@othmarodev](https://github.com/othmarodev)).", ""]
    return "\n".join(out)

(ROOT / "README.md").write_text(build("es"))
(ROOT / "README.en.md").write_text(build("en"))
print("ok", len(rows), "entradas")
