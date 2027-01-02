"""Sahibinin notları ve iş yöntemleri. Dosyalar yerinde kalır, Jarvis yalnız dizinini bilir ve okur."""
from __future__ import annotations

import os
import re
from pathlib import Path

ATLA = {".git", "node_modules", "__pycache__", ".venv", "venv", "veri"}
EN_COK_NOT = 150


def _bas(yol: Path) -> tuple[str, str]:
    """SKILL.md başlığından ad ve açıklama."""
    try:
        with open(yol, encoding="utf-8-sig", errors="replace") as f:
            metin = f.read(6000)
    except OSError:
        return "", ""
    m = re.match(r"---\s*\n(.*?)\n---", metin, re.S)
    alan = {"name": "", "description": ""}
    son = ""
    for satir in (m.group(1).splitlines() if m else []):
        b = re.match(r"(\w[\w-]*):\s*(.*)", satir)
        if b:
            son = b.group(1)
            if son in alan:
                alan[son] = b.group(2).strip(" >|\"'")
        elif son in alan:
            alan[son] = f"{alan[son]} {satir.strip()}".strip()
    return alan["name"], alan["description"]


def tara(klasorler: list[str]) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """({yöntem adı: (açıklama, yol)}, [not dosyaları: yeni olan önce])"""
    yontem: dict[str, tuple[str, str]] = {}
    notlar: list[tuple[float, str]] = []
    for kok in klasorler:
        for dizin, altlar, dosyalar in os.walk(kok):
            altlar[:] = sorted(a for a in altlar if a not in ATLA)
            for ad in dosyalar:
                yol = Path(dizin) / ad
                if ad == "SKILL.md":
                    isim, aciklama = _bas(yol)
                    yontem.setdefault(isim or yol.parent.name, (aciklama, str(yol)))
                elif ad.lower().endswith(".md"):
                    try:
                        notlar.append((yol.stat().st_mtime, str(yol)))
                    except OSError:
                        continue
    return yontem, [y for _, y in sorted(notlar, reverse=True)]


def dizin(klasorler: list[str]) -> str:
    """Sistem yönergesine eklenecek kısa dizin. Dosya içeriği buraya girmez."""
    klasorler = [k for k in klasorler if Path(k).is_dir()]
    if not klasorler:
        return ""
    yontem, notlar = tara(klasorler)
    satir = ["", "## Sahibinin notları ve iş yöntemleri",
             "Klasörler: " + ", ".join(klasorler)]
    if yontem:
        satir += ["", "### Yöntemler (işe başlamadan önce dosyasını Read ile oku ve uygula)"]
        satir += [f"- {ad}: {ac[:260]} [{yol}]" for ad, (ac, yol) in sorted(yontem.items())]
    if notlar:
        satir += ["", "### Notlar (en yeni önce, gerekince oku; aramak için Grep)"]
        satir += [f"- {y}" for y in notlar[:EN_COK_NOT]]
        if len(notlar) > EN_COK_NOT:
            satir.append(f"- ve {len(notlar) - EN_COK_NOT} not daha, Glob ile bulunur")
    return "\n".join(satir) + "\n"
