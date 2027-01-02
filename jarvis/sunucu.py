"""Telefonun bağlandığı yerel sunucu. Yalnız 127.0.0.1 dinler, telefona Tailscale taşır."""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import hmac
import json
import secrets
import time
from pathlib import Path
from urllib.parse import urlparse

from aiohttp import WSMsgType, web

from ajan import KOK, TURLER, Ajan

CEREZ = "jarvis_anahtar"
AJAN: web.AppKey = web.AppKey("ajan", Ajan)
KAPI: web.AppKey = web.AppKey("kapi", object)
BAGLANTILAR: web.AppKey = web.AppKey("baglantilar", set)


def ozet(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


class Kapi:
    """Eşleşmiş telefonlar. Diskte anahtarın kendisi değil özeti durur."""

    def __init__(self, veri: Path, eslestir: bool) -> None:
        self.dosya = veri / "telefonlar.json"
        self.telefonlar = json.loads(self.dosya.read_text()) if self.dosya.exists() else []
        self.kod, self.bitis, self.hak = "", 0.0, 0
        if eslestir or not self.telefonlar:
            self.kod = f"{secrets.randbelow(10**8):08d}"
            self.bitis, self.hak = time.time() + 600, 5

    def tanidik(self, istek: web.Request) -> bool:
        a = istek.cookies.get(CEREZ, "")
        return bool(a) and any(hmac.compare_digest(ozet(a), t["ozet"]) for t in self.telefonlar)

    def esle(self, kod: str) -> str | None:
        if not self.kod or time.time() > self.bitis or self.hak <= 0:
            return None
        self.hak -= 1
        if not hmac.compare_digest(kod.encode(), self.kod.encode()):
            return None
        self.kod = ""
        anahtar = secrets.token_urlsafe(32)
        self.telefonlar.append({"ozet": ozet(anahtar), "gun": time.strftime("%Y-%m-%d %H:%M")})
        self.dosya.write_text(json.dumps(self.telefonlar))
        return anahtar


def ayni_site(istek: web.Request) -> bool:
    kaynak = istek.headers.get("Origin", "")
    return bool(kaynak) and urlparse(kaynak).netloc in {
        istek.host, istek.headers.get("X-Forwarded-Host", "")}


@web.middleware
async def koruma(istek: web.Request, handler):
    acik = istek.path in {"/", "/esles", "/web/uygulama.js", "/web/stil.css", "/web/manifest.json",
                          "/web/simge.svg", "/web/simge.png"}
    if not acik and not istek.app[KAPI].tanidik(istek):
        raise web.HTTPUnauthorized(text="Eşleşmemiş cihaz")
    if (istek.method != "GET" or istek.path == "/ws") and not ayni_site(istek):
        raise web.HTTPForbidden(text="Yabancı kaynak")
    cevap = await handler(istek)
    if not cevap.prepared:
        cevap.headers.update({
            "Content-Security-Policy": "default-src 'self'; img-src 'self' blob:; connect-src 'self'; "
                                       "frame-ancestors 'none'; base-uri 'none'",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store", "Permissions-Policy": "microphone=(self)"})
    return cevap


async def ana(_i: web.Request) -> web.FileResponse:
    return web.FileResponse(KOK / "web" / "index.html")


async def esles(istek: web.Request) -> web.Response:
    try:
        kod = str((await istek.json()).get("kod", ""))
    except (ValueError, AttributeError):
        raise web.HTTPBadRequest()
    await asyncio.sleep(1)
    anahtar = istek.app[KAPI].esle(kod.strip())
    if not anahtar:
        raise web.HTTPForbidden(text="Kod yanlış ya da süresi dolmuş")
    c = web.json_response({"tamam": True})
    c.set_cookie(CEREZ, anahtar, max_age=180 * 86400, httponly=True, samesite="Strict",
                 secure=istek.host.split(":")[0] not in {"127.0.0.1", "localhost"})
    return c


async def ekran(istek: web.Request) -> web.Response:
    try:
        resim, _, _ = await asyncio.to_thread(istek.app[AJAN].masa.goruntu, 1280, 55)
    except Exception:
        raise web.HTTPServiceUnavailable(text="Ekran görülemiyor, bilgisayar kilitli olabilir")
    return web.Response(body=resim, content_type="image/jpeg")


async def dosya(istek: web.Request) -> web.Response:
    yol = istek.app[AJAN].dosyalar.get(istek.match_info["id"])
    if not yol or not yol.is_file():
        raise web.HTTPNotFound(text="Dosya artık yok")
    govde = await asyncio.to_thread(yol.read_bytes)
    tur = TURLER[yol.suffix.lower()]
    return web.Response(body=govde, content_type=tur, charset="utf-8" if tur == "text/plain" else None)


async def elle(a: Ajan, m: dict) -> None:
    """Sahibinin parmağıyla yaptığı işler. Onay sorulmaz, çünkü yapan kendisidir."""
    e, masa = m.get("eylem"), a.masa
    if e == "tikla":
        is_ = (masa.tikla, float(m["x"]), float(m["y"]), "sag" if m.get("sag") else "sol",
               2 if m.get("cift") else 1)
    elif e == "kaydir":
        is_ = (masa.kaydir, float(m["x"]), float(m["y"]), int(m["miktar"]))
    elif e == "yaz":
        is_ = (masa.yaz, str(m["metin"])[:5000])
    elif e == "tus":
        is_ = (masa.tus, str(m["tus"]))
    else:
        return
    await asyncio.to_thread(*is_)
    a.kaydet("elle", {"eylem": e})  # Yazılan metin kayda girmez, şifre olabilir.


async def ws(istek: web.Request) -> web.WebSocketResponse:
    a: Ajan = istek.app[AJAN]
    s = web.WebSocketResponse(heartbeat=20, max_msg_size=100_000)
    await s.prepare(istek)
    istek.app[BAGLANTILAR].add(s)
    try:
        await s.send_json(a.durum())
        for _, soru in list(a.bekleyen.values()):
            await s.send_json(soru)
        async for ham in s:
            if ham.type != WSMsgType.TEXT:
                continue
            try:
                m = json.loads(ham.data)
                t = m.get("tip")
                if t == "komut" and str(m.get("metin", "")).strip():
                    await a.komut(str(m["metin"]).strip()[:10000])
                elif t == "cevap":
                    a.cevapla(str(m["id"]), m.get("deger"), bool(m.get("sesle")))
                elif t == "durdur":
                    await a.durdur()
                elif t == "tam":
                    await a.tam_ayarla(m.get("acik") is True)
                elif t == "el":
                    await elle(a, m)
            except (ValueError, KeyError, TypeError, AttributeError) as h:
                await s.send_json({"tip": "hata", "metin": f"Anlaşılmayan istek: {h}"[:200]})
            except Exception as h:
                await s.send_json({"tip": "hata", "metin": f"Olmadı: {h}"[:200]})
    finally:
        istek.app[BAGLANTILAR].discard(s)
    return s


def uygulama(ayar: dict, masa, veri: Path = KOK / "veri", eslestir: bool = False,
             ajan_sinifi=Ajan) -> web.Application:
    app = web.Application(middlewares=[koruma])
    app[BAGLANTILAR] = set()

    async def yayinla(m: dict) -> None:
        for s in list(app[BAGLANTILAR]):
            try:
                await s.send_json(m)
            except (ConnectionError, RuntimeError):
                app[BAGLANTILAR].discard(s)

    app[AJAN] = ajan_sinifi(ayar, masa, yayinla, veri=veri)
    app[KAPI] = Kapi(veri, eslestir)

    async def yasam(_app):
        gorev = asyncio.create_task(app[AJAN].calis())
        yield
        gorev.cancel()
        await asyncio.gather(gorev, return_exceptions=True)
        await app[AJAN].kapat()

    app.cleanup_ctx.append(yasam)
    app.add_routes([web.get("/", ana), web.post("/esles", esles), web.get("/ekran.jpg", ekran),
                    web.get("/dosya/{id}", dosya),
                    web.get("/ben", ben), web.get("/ws", ws),
                    web.static("/web", KOK / "web")])
    return app


async def ben(_i: web.Request) -> web.Response:
    return web.json_response({"tamam": True})


def ayar_oku() -> dict:
    ayar = json.loads((KOK / "ayarlar.ornek.json").read_text(encoding="utf-8"))
    ozel = KOK / "ayarlar.json"
    if ozel.exists():
        ayar.update(json.loads(ozel.read_text(encoding="utf-8")))
    return ayar


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--eslestir", action="store_true", help="yeni telefon için kod üret")
    g = p.parse_args()
    from masaustu import Masaustu
    ayar = ayar_oku()
    app = uygulama(ayar, Masaustu(), eslestir=g.eslestir)
    if app[KAPI].kod:
        print(f"\n  Telefon eşleştirme kodu: {app[KAPI].kod}  (10 dakika geçerli)\n", flush=True)
    web.run_app(app, host="127.0.0.1", port=ayar["port"])


if __name__ == "__main__":
    main()
