"""İzin kuralları. Karar modelin sözüne değil bu dosyaya bağlıdır.

izin   : sormadan çalışır
sor    : telefondan onay ister, sesle "evet" yeterlidir
kritik : her modda onay ister, ekrana dokunmak gerekir
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

IZIN, SOR, KRITIK = "izin", "sor", "kritik"
ON_EK = "mcp__bilgisayar__"

OKUMA = {"Glob", "Grep", "WebSearch", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskList",
         "TaskGet", "ToolSearch", ON_EK + "ekran_goruntusu", ON_EK + "bekle",
         ON_EK + "gizli_bilgi_iste"}
EKRAN = {ON_EK + a for a in ("tikla", "kaydir", "yaz", "tus_bas", "ac")}
KOMUT = {"Bash", "PowerShell"}
DOSYA = {"Write", "Edit", "NotebookEdit"}

_KRITIK_SOZ = re.compile(
    r"\b(gonder|yolla|ilet|sil(?!in)|kaldir|satin|siparis|ode|odeme|havale|transfer|yayinla|paylas|"
    r"yukle|onayla|kabul|imzala|abone|iptal|hesab|kart|sozlesme|"
    r"send|submit|delete|remove|erase|buy|purchase|order|checkout|pay|publish|post|upload|"
    r"accept|agree|confirm|subscribe|cancel|install|uninstall|format)|(sifre|parola|password)\w*\s+(degis|sifirla|yenile|change|reset)")
_TERMINAL = re.compile(r"(powershell|terminal|komut istemi|command prompt|cmd\.exe|xterm|\bbash\b|"
                       r"calistir$|^run$|kayit defteri|registry editor|gorev zamanlayici)")
_GIZLI_YOL = re.compile(r"(\.ssh|\.env\b|\.aws|credential|login data|cookies|\.pem$|\.kdbx|id_rsa|"
                        r"\.claude|sifre|parola|password|[\\/]veri[\\/])")
_CALISIR = re.compile(r"\.(exe|msi|bat|cmd|ps1|vbs|js|jse|wsf|scr|com|reg|lnk|hta|jar|py)\b")
_TEHLIKELI_TUS = {"win+r", "win+x", "alt+f4", "shift+delete", "delete", "ctrl+shift+esc"}


def sade(metin: str) -> str:
    """Küçük harf, Türkçe harfler ascii. 'SİL', 'Sıl', 'sil' aynı olur."""
    metin = str(metin).replace("İ", "i").replace("I", "i").replace("ı", "i").lower()
    return "".join(c for c in unicodedata.normalize("NFKD", metin) if not unicodedata.combining(c))


def _icinde(yol: str, kok: Path) -> bool:
    try:
        p = Path(yol)
        (p if p.is_absolute() else kok / p).resolve().relative_to(kok.resolve())
        return True
    except (ValueError, OSError):
        return False


def karar(arac: str, girdi: dict, tam_kontrol: bool, calisma: Path, pencere: str = "") -> str:
    if arac in OKUMA:
        return IZIN
    if arac == "Read":
        yol = str(girdi.get("file_path", ""))
        if _GIZLI_YOL.search(sade(yol)):
            return KRITIK
        return IZIN if tam_kontrol or _icinde(yol, calisma) else SOR
    if arac == "WebFetch":
        return IZIN if tam_kontrol else SOR
    if arac in DOSYA:
        yol = str(girdi.get("file_path") or girdi.get("notebook_path") or "")
        if _GIZLI_YOL.search(sade(yol)) or _CALISIR.search(sade(yol)):
            return KRITIK
        return IZIN if tam_kontrol and _icinde(yol, calisma) else SOR
    if arac in EKRAN:
        if girdi.get("geri_alinamaz"):
            return KRITIK
        if _KRITIK_SOZ.search(sade(girdi.get("amac", ""))):
            return KRITIK
        if arac != ON_EK + "kaydir" and _TERMINAL.search(sade(pencere)):
            return KRITIK
        if arac == ON_EK + "tus_bas" and sade(girdi.get("tus", "")).replace(" ", "") in _TEHLIKELI_TUS:
            return KRITIK
        if arac == ON_EK + "ac":
            hedef = sade(girdi.get("hedef", ""))
            if not hedef.startswith(("http://", "https://")) and (
                    _CALISIR.search(hedef) or _TERMINAL.search(hedef) or hedef in {"cmd", "regedit"}):
                return KRITIK
        return IZIN if tam_kontrol else SOR
    if arac == ON_EK + "hafizaya_yaz":
        return SOR
    # Komut satırı bilgisayarda her şeyi yapabilir, tanınmayan araç da öyle.
    return KRITIK
