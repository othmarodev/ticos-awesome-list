#!/usr/bin/env python3
"""Detecta "soft 404": paginas que responden 200 pero dicen que no existen,
redirigen a un lander/parking o estan vacias. Un chequeo solo por codigo HTTP no las ve.
Uso: python3 scripts/check_soft404.py [candidates.tsv]
Sale con 1 si encuentra alguna. Solo revisa entradas con src=web.
"""
import re, sys, time, pathlib, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "curl/8.0 (ticos-awesome-list link check)"
# Frases que, en <title> o en un encabezado, indican "no existe" (es/en).
NOT_FOUND = re.compile(
    r"(not found|no encontrad|no existe|doesn.?t exist|page unavailable|p[aá]gina no disponible"
    r"|error 404|404 error|\b404\b)", re.I)
# Redireccion por JS o meta hacia un lander/parking.
PARKED = re.compile(
    r"(window\.location(\.href)?\s*=\s*[\"']/lander|this domain (is|may be) for sale"
    r"|domain (is )?parked|buy this domain|el dominio est[aá] en venta)", re.I)


def excluded():
    """Mismas exclusiones que lychee: una sola fuente de verdad (.lychee.toml)."""
    cfg = (ROOT / ".lychee.toml").read_text()
    m = re.search(r"exclude\s*=\s*\[(.*?)\]", cfg, re.S)
    return [re.compile(x) for x in re.findall(r"'([^']+)'", m.group(1))] if m else []


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        body = r.read(400_000).decode("utf-8", "replace")
        return r.status, r.geturl(), body


def problems(url, status, final, body):
    out = []
    head = re.findall(r"<(?:title|h1)[^>]*>(.*?)</(?:title|h1)>", body, re.I | re.S)
    head = " | ".join(re.sub(r"<[^>]+>|\s+", " ", h).strip() for h in head)
    if NOT_FOUND.search(head):
        out.append(f"titulo/encabezado dice 'no encontrado': {head[:80]!r}")
    if PARKED.search(body):
        out.append("redirige a un lander o el dominio esta en venta")
    text = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>|<[^>]+>", " ", body)
    if len(text.split()) < 15 and "<script" not in body.lower():
        out.append("pagina casi vacia")
    # Redireccion a la raiz del sitio cuando se pidio una ruta profunda.
    a, b = urllib.parse.urlparse(url), urllib.parse.urlparse(final)
    if a.path.strip("/") and not b.path.strip("/") and a.hostname.split(".")[-2:] == b.hostname.split(".")[-2:]:
        out.append(f"la ruta redirige a la portada ({final})")
    return out


def main():
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "scripts/candidates.tsv"
    urls = sorted({p[2] for p in (l.split("\t") for l in src.read_text().splitlines()
                                  if l and not l.startswith("#")) if len(p) > 5 and p[5] == "web"})
    skip = excluded()
    urls = [u for u in urls if not any(r.search(u) for r in skip)]
    bad = 0
    for u in urls:
        found = None
        for intento in range(3):  # los 5xx suelen ser transitorios: reintenta antes de reportar
            try:
                st, final, body = fetch(u)
                found = problems(u, st, final, body)
            except urllib.error.HTTPError as e:
                # 403 de bots esta documentado en CONTRIBUTING; otros codigos los ve lychee.
                found = [] if e.code == 403 else [f"HTTP {e.code}"]
                if e.code < 500:
                    break
            except Exception as e:  # sin red, DNS, TLS
                found = [f"no respondio ({type(e).__name__})"]
            if not found or intento == 2:
                break
            time.sleep(8)
        for f in found:
            bad += 1
            print(f"SOFT-404  {u}\n          {f}")
        time.sleep(1.0)
    print(f"{len(urls)} URLs revisadas, {bad} problema(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
