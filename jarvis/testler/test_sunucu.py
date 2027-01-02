import asyncio
import sys
from pathlib import Path

import pytest
from aiohttp import WSServerHandshakeError
from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kurallar
import sunucu
from ajan import Ajan


class SahteMasa:
    def __init__(self): self.isler = []
    def goruntu(self, *a): return b"jpeg", 1280, 720
    def pencere(self): return "Not Defteri"
    def yaz(self, m): self.isler.append(("yaz", m))
    def tikla(self, *a): self.isler.append(("tikla", *a))


class SahteAjan(Ajan):
    async def calis(self):
        while True:
            await self.yayinla({"tip": "soz", "metin": "aldım: " + await self.sira.get()})


@pytest.fixture
async def ortam(aiohttp_client, tmp_path):
    ayar = {**sunucu.ayar_oku(), "onay_bekleme_saniye": 1}
    masa = SahteMasa()
    app = sunucu.uygulama(ayar, masa, veri=tmp_path, ajan_sinifi=SahteAjan)
    c = await aiohttp_client(app)
    return c, app, masa, tmp_path, {"Origin": f"http://{c.host}:{c.port}"}


async def esles(c, app, h):
    r = await c.post("/esles", json={"kod": app[sunucu.KAPI].kod}, headers=h)
    assert r.status == 200


async def al(ws, tip):
    while True:
        m = await asyncio.wait_for(ws.receive_json(), 3)
        if m["tip"] == tip:
            return m


async def test_eslesmeyen_giremez(ortam):
    c, *_, h = ortam
    for yol in ("/ekran.jpg", "/ben", "/ws"):
        assert (await c.get(yol, headers=h)).status == 401


async def test_kod_bes_denemede_kapanir(ortam):
    c, app, _, _, h = ortam
    dogru = app[sunucu.KAPI].kod
    for _ in range(5):
        assert app[sunucu.KAPI].esle("yanlis") is None
    assert app[sunucu.KAPI].esle(dogru) is None


async def test_yabanci_site_baglanamaz(ortam):
    c, app, _, _, h = ortam
    await esles(c, app, h)
    with pytest.raises(WSServerHandshakeError):
        await c.ws_connect("/ws", headers={"Origin": "https://kotu.example"})


async def test_komut_ve_el(ortam):
    c, app, masa, veri, h = ortam
    await esles(c, app, h)
    ws = await c.ws_connect("/ws", headers=h)
    await ws.send_json({"tip": "komut", "metin": "merhaba"})
    assert (await al(ws, "soz"))["metin"] == "aldım: merhaba"
    await ws.send_json({"tip": "el", "eylem": "yaz", "metin": "gizliParola1"})
    await asyncio.sleep(0.2)
    assert ("yaz", "gizliParola1") in masa.isler
    assert "gizliParola1" not in (veri / "kayit.jsonl").read_text()


async def test_onay_akisi(ortam):
    c, app, _, _, h = ortam
    a = app[sunucu.AJAN]
    await esles(c, app, h)
    ws = await c.ws_connect("/ws", headers=h)
    tikla = kurallar.ON_EK + "tikla"

    g = asyncio.create_task(a.izin(tikla, {"amac": "Menüyü aç"}))
    m = await al(ws, "onay")
    await ws.send_json({"tip": "cevap", "id": m["id"], "deger": True, "sesle": True})
    assert isinstance(await g, PermissionResultAllow)

    # Kritik işe sesle evet yetmez, süre dolunca reddedilir.
    g = asyncio.create_task(a.izin(tikla, {"amac": "Mesajı gönder"}))
    m = await al(ws, "onay")
    assert m["kritik"]
    await ws.send_json({"tip": "cevap", "id": m["id"], "deger": True, "sesle": True})
    assert isinstance(await g, PermissionResultDeny)


async def test_durdur_bekleyeni_reddeder(ortam):
    c, app, *_ = ortam
    a = app[sunucu.AJAN]
    await a.tam_ayarla(True)
    g = asyncio.create_task(a.izin("Bash", {"command": "x"}))
    await asyncio.sleep(0.1)
    await a.durdur()
    assert isinstance(await g, PermissionResultDeny)
    assert not a.tam_kontrol
    assert isinstance(await a.izin(kurallar.ON_EK + "ekran_goruntusu", {}), PermissionResultDeny)


async def test_dosya_yalniz_eslesene(ortam):
    c, app, _, veri, h = ortam
    (veri / "r.md").write_text("<b>rapor</b>", encoding="utf-8")
    app[sunucu.AJAN].dosyalar["abc"] = veri / "r.md"
    assert (await c.get("/dosya/abc")).status == 401
    await esles(c, app, h)
    r = await c.get("/dosya/abc")
    assert r.status == 200 and r.content_type == "text/plain"
    assert (await c.get("/dosya/yok")).status == 404
