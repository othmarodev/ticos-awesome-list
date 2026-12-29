#!/usr/bin/env python3
"""Falla si README.md y README.en.md no tienen exactamente los mismos enlaces externos."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
pat = re.compile(r"\]\((https?://[^)\s]+)\)")
a = set(pat.findall((root / "README.md").read_text()))
b = set(pat.findall((root / "README.en.md").read_text()))
if a != b:
    for u in sorted(a - b): print("solo en README.md:", u)
    for u in sorted(b - a): print("solo en README.en.md:", u)
    sys.exit(1)
print(f"paridad ok ({len(a)} enlaces)")
