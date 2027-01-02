import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bilgi


def test_dizin(tmp_path):
    (tmp_path / "skiller/istem").mkdir(parents=True)
    (tmp_path / "skiller/istem/SKILL.md").write_text(
        "\ufeff---\nname: istem-yazici\ndescription: >\n  Görsel istemi\n  yazar.\n---\ngövde metni", encoding="utf-8")
    (tmp_path / "DURUM.md").write_text("gizli içerik", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git/x.md").write_text("x")
    d = bilgi.dizin([str(tmp_path), "/olmayan"])
    assert "istem-yazici: Görsel istemi yazar." in d
    assert "DURUM.md" in d
    assert "gizli içerik" not in d and "gövde metni" not in d and ".git" not in d


def test_bos():
    assert bilgi.dizin([]) == ""
