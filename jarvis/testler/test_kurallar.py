import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kurallar as k

C = Path("/x/calisma")
E = k.ON_EK


@pytest.mark.parametrize("arac,girdi,tam,pencere,beklenen", [
    (E + "ekran_goruntusu", {}, False, "", "izin"),
    ("Grep", {"pattern": "x", "path": "/home/u/.ssh"}, True, "", "kritik"),
    ("Grep", {"pattern": "x", "path": "/baska"}, False, "", "sor"),
    ("Grep", {"pattern": "şifre alanı"}, False, "", "izin"),
    ("Glob", {"pattern": "/home/u/**"}, False, "", "sor"),
    ("Read", {"file_path": "/home/u/.claude/eklenti/yontem/SKILL.md"}, False, "", "izin"),
    ("Read", {"file_path": "/home/u/.claude/eklenti/.env"}, True, "", "kritik"),
    ("Read", {"file_path": "/home/u/.claude/eklenti/../gizli.json"}, False, "", "kritik"),
    ("Write", {"file_path": "/home/u/.claude/eklenti/a.md"}, True, "", "kritik"),
    ("WebFetch", {"url": "https://tr.wikipedia.org/wiki/Jarvis"}, False, "", "izin"),
    ("WebFetch", {"url": "https://x.com/?q=" + "a" * 100}, False, "", "sor"),
    ("WebFetch", {"url": "http://127.0.0.1:8765/"}, True, "", "sor"),
    ("WebFetch", {"url": "https://ev.tail1.ts.net/"}, True, "", "sor"),
    (E + "tikla", {"amac": "50 kredi ile üret"}, True, "", "kritik"),
    (E + "tikla", {"amac": "Menüyü aç"}, False, "", "sor"),
    (E + "tikla", {"amac": "Menüyü aç"}, True, "", "izin"),
    (E + "tikla", {"amac": "MESAJI GÖNDER"}, True, "", "kritik"),
    (E + "tikla", {"amac": "SİL düğmesi"}, True, "", "kritik"),
    (E + "tikla", {"amac": "Siparişi tamamla"}, True, "", "kritik"),
    (E + "tikla", {"amac": "Devam", "geri_alinamaz": True}, True, "", "kritik"),
    (E + "tikla", {"amac": "Şifre alanını seç"}, True, "", "izin"),
    (E + "tikla", {"amac": "Şifreyi değiştir"}, True, "", "kritik"),
    (E + "yaz", {"amac": "metin", "metin": "x"}, True, "Windows PowerShell", "kritik"),
    (E + "tus_bas", {"amac": "aç", "tus": "Win + R"}, True, "", "kritik"),
    (E + "tus_bas", {"amac": "kaydet", "tus": "ctrl+s"}, True, "", "izin"),
    (E + "ac", {"amac": "aç", "hedef": "https://www.etsy.com"}, True, "", "izin"),
    (E + "ac", {"amac": "aç", "hedef": "C:\\a\\x.EXE"}, True, "", "kritik"),
    (E + "ac", {"amac": "aç", "hedef": "PowerShell"}, True, "", "kritik"),
    ("Bash", {"command": "ls"}, True, "", "kritik"),
    ("PowerShell", {"command": "dir"}, True, "", "kritik"),
    ("Write", {"file_path": "/x/calisma/a.txt"}, True, "", "izin"),
    ("Write", {"file_path": "/x/calisma/../kurallar.txt"}, True, "", "sor"),
    ("Write", {"file_path": "/x/calisma/a.bat"}, True, "", "kritik"),
    ("Read", {"file_path": "/home/u/.ssh/id_rsa"}, True, "", "kritik"),
    ("Read", {"file_path": "/baska/a.txt"}, False, "", "sor"),
    ("mcp__posta__gonder", {}, True, "", "kritik"),
    (E + "hafizaya_yaz", {"bilgi": "a"}, True, "", "sor"),
])
def test_karar(arac, girdi, tam, pencere, beklenen):
    assert k.karar(arac, girdi, tam, C, pencere, [Path("/home/u/.claude/eklenti")]) == beklenen
