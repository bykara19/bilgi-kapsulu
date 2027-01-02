"""Claude bağlantısı: komut sırası, izin kapısı, bilgisayar araçları."""
from __future__ import annotations

import asyncio
import base64
import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Awaitable, Callable

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, HookMatcher,
                              PermissionResultAllow, PermissionResultDeny, ResultMessage, TextBlock,
                              create_sdk_mcp_server, tool)

import bilgi
import kurallar

KOK = Path(__file__).resolve().parent
TURLER = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
          ".gif": "image/gif", ".md": "text/plain", ".txt": "text/plain"}


class Ajan:
    def __init__(self, ayar: dict, masa: Any, yayinla: Callable[[dict], Awaitable[None]],
                 veri: Path = KOK / "veri", calisma: Path = KOK / "calisma") -> None:
        self.ayar, self.masa, self.yayinla = ayar, masa, yayinla
        self.veri, self.calisma = veri, calisma
        veri.mkdir(exist_ok=True)
        calisma.mkdir(exist_ok=True)
        self.sira: asyncio.Queue[str] = asyncio.Queue()
        self.bekleyen: dict[str, tuple[asyncio.Future, dict]] = {}
        self.tam_bitis = 0.0
        self.durdu = False
        self.mesgul = False
        self.boyut = (1280, 720)
        self.dosyalar: dict[str, Path] = {}
        self.bilgi = [Path(k) for k in ayar.get("bilgi_klasorleri", []) if Path(k).is_dir()]
        self.istemci: ClaudeSDKClient | None = None

    # --- durum -----------------------------------------------------------
    @property
    def tam_kontrol(self) -> bool:
        return time.time() < self.tam_bitis

    def durum(self) -> dict:
        return {"tip": "durum", "mesgul": self.mesgul, "tam": self.tam_kontrol,
                "kalan": max(0, int(self.tam_bitis - time.time())), "ad": self.ayar["ad"]}

    async def tam_ayarla(self, acik: bool) -> None:
        self.tam_bitis = time.time() + 60 * self.ayar["tam_kontrol_dakika"] if acik else 0.0
        self.kaydet("tam_kontrol", {"acik": acik})
        await self.yayinla(self.durum())

    def kaydet(self, olay: str, veri: dict) -> None:
        satir = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "olay": olay, **veri}
        with open(self.veri / "kayit.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(satir, ensure_ascii=False)[:2000] + "\n")

    # --- telefona soru ------------------------------------------------------
    async def sor(self, mesaj: dict) -> Any:
        """Telefondan cevap bekler. Cevap gelmezse None, yani izin yok."""
        kimlik = uuid.uuid4().hex
        gelecek = asyncio.get_running_loop().create_future()
        mesaj = {**mesaj, "id": kimlik}
        self.bekleyen[kimlik] = (gelecek, mesaj)
        try:
            await self.yayinla(mesaj)
            return await asyncio.wait_for(gelecek, self.ayar["onay_bekleme_saniye"])
        except asyncio.TimeoutError:
            return None
        finally:
            self.bekleyen.pop(kimlik, None)
            await self.yayinla({"tip": "kapandi", "id": kimlik})

    def cevapla(self, kimlik: str, deger: Any, sesle: bool = False) -> bool:
        kayit = self.bekleyen.get(kimlik)
        if not kayit or kayit[0].done():
            return False
        if sesle and deger and kayit[1].get("kritik"):
            return False  # Kritik işe sesle evet denmez.
        kayit[0].set_result(deger)
        return True

    # --- izin kapısı ----------------------------------------------------------
    async def izin(self, arac: str, girdi: dict, _baglam: Any = None):
        if self.durdu:
            return PermissionResultDeny(message="Sahibi işi durdurdu.", interrupt=True)
        pencere = await self._pencere() if arac in kurallar.EKRAN else ""
        k = kurallar.karar(arac, girdi, self.tam_kontrol, self.calisma, pencere, self.bilgi)
        if k == kurallar.IZIN:
            self.kaydet("izin", {"arac": arac, "girdi": girdi})
            return PermissionResultAllow()
        cevap = await self.sor({"tip": "onay", "kritik": k == kurallar.KRITIK,
                                "baslik": baslik(arac, girdi), "pencere": pencere,
                                "ayrinti": json.dumps(girdi, ensure_ascii=False, indent=1)[:3000]})
        self.kaydet("onay" if cevap else "ret", {"arac": arac, "girdi": girdi})
        if cevap and not self.durdu:
            return PermissionResultAllow()
        return PermissionResultDeny(message="Sahibi onay vermedi ya da cevap gelmedi. "
                                            "Başka yoldan deneme, durumu söyle.")

    async def _kanca(self, _girdi: Any, _id: Any, _baglam: Any) -> dict:
        """Kendiliğinden izinli okumalar dahil her aracı durdurma düğmesine bağlar."""
        if self.durdu:
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": "Sahibi işi durdurdu."}}
        return {}

    async def _pencere(self) -> str:
        try:
            return await asyncio.to_thread(self.masa.pencere)
        except Exception:
            return ""

    # --- bilgisayar araçları ----------------------------------------------------
    def _araclar(self):
        masa = self.masa
        ortak = {"amac": {"type": "string", "description": "Ne yaptığın, sahibinin anlayacağı kısa Türkçe"},
                 "geri_alinamaz": {"type": "boolean", "description":
                                   "Gönderme, ödeme, silme, yayın, hesap ayarı gibi adımsa true"}}

        def sema(alanlar: dict, zorunlu: list[str]) -> dict:
            return {"type": "object", "properties": alanlar, "required": zorunlu}

        def metin(t: str, hata: bool = False) -> dict:
            return {"content": [{"type": "text", "text": t}], "is_error": hata}

        async def yap(is_, *a) -> dict:
            if self.durdu:
                return metin("Sahibi işi durdurdu.", True)
            try:
                await asyncio.to_thread(is_, *a)
                return metin("Yapıldı. Sonucu görmek için ekran görüntüsü al.")
            except Exception as h:
                return metin(f"Olmadı: {h}", True)

        def oran(g: dict) -> tuple[float, float]:
            return g["x"] / self.boyut[0], g["y"] / self.boyut[1]

        @tool("ekran_goruntusu", "Ekranın şu anki görüntüsü ve öndeki pencerenin adı.", sema({}, []))
        async def ekran(_g):
            try:
                resim, w, h = await asyncio.to_thread(masa.goruntu)
            except Exception as hata:
                return metin(f"Ekran görülemedi, bilgisayar kilitli olabilir: {hata}", True)
            self.boyut = (w, h)
            return {"content": [
                {"type": "image", "data": base64.b64encode(resim).decode(), "mimeType": "image/jpeg"},
                {"type": "text", "text": f"{w}x{h} piksel. Öndeki pencere: {await self._pencere()}"}]}

        sayi = {"type": "integer"}

        @tool("tikla", "Son ekran görüntüsündeki piksele tıklar.",
              sema({"x": sayi, "y": sayi, "dugme": {"type": "string", "enum": ["sol", "sag"]},
                    "cift": {"type": "boolean"}, **ortak}, ["x", "y", "amac", "geri_alinamaz"]))
        async def tikla(g):
            return await yap(masa.tikla, *oran(g), g.get("dugme", "sol"), 2 if g.get("cift") else 1)

        @tool("kaydir", "Sayfayı kaydırır. Artı yukarı, eksi aşağı.",
              sema({"x": sayi, "y": sayi, "miktar": sayi, "amac": ortak["amac"]},
                   ["x", "y", "miktar", "amac"]))
        async def kaydir(g):
            return await yap(masa.kaydir, *oran(g), g["miktar"])

        @tool("yaz", "Seçili alana metin yazar. Şifre için kullanılmaz.",
              sema({"metin": {"type": "string"}, **ortak}, ["metin", "amac", "geri_alinamaz"]))
        async def yaz(g):
            return await yap(masa.yaz, g["metin"])

        @tool("tus_bas", "Tuş ya da birleşim basar: enter, ctrl+s, alt+tab.",
              sema({"tus": {"type": "string"}, **ortak}, ["tus", "amac", "geri_alinamaz"]))
        async def tus(g):
            return await yap(masa.tus, g["tus"])

        @tool("ac", "Uygulama adı, dosya ya da klasör yolu, internet adresi açar.",
              sema({"hedef": {"type": "string"}, **ortak}, ["hedef", "amac", "geri_alinamaz"]))
        async def ac(g):
            return await yap(masa.ac, g["hedef"])

        @tool("bekle", "Ekranın değişmesi için en çok 20 saniye bekler.", sema({"saniye": sayi}, ["saniye"]))
        async def bekle(g):
            await asyncio.sleep(max(0, min(20, g["saniye"])))
            return metin("Beklendi.")

        @tool("gizli_bilgi_iste", "Şifre ya da doğrulama kodunu sahibinin telefonundan ister ve şu an "
              "seçili alana yazar. Değeri sana göstermez.",
              sema({"ne": {"type": "string", "description": "Örnek: Etsy şifresi"},
                    "site": {"type": "string", "description": "Adres çubuğunda okuduğun alan adı"}},
                   ["ne", "site"]))
        async def gizli(g):
            deger = await self.sor({"tip": "gizli_iste", "ne": g["ne"], "site": g["site"],
                                    "pencere": await self._pencere()})
            self.kaydet("gizli_bilgi", {"ne": g["ne"], "site": g["site"], "verildi": bool(deger)})
            if not deger:
                return metin("Sahibi bilgiyi vermedi.", True)
            return await yap(masa.yaz, str(deger))

        @tool("hafizaya_yaz", "Sahibinin kalıcı olmasını istediği tek bir bilgiyi hafızaya ekler.",
              sema({"bilgi": {"type": "string"}}, ["bilgi"]))
        async def hafiza(g):
            with open(self.veri / "hafiza.md", "a", encoding="utf-8") as f:
                f.write(f"- {time.strftime('%Y-%m-%d')}: {' '.join(g['bilgi'].split())}\n")
            return metin("Hafızaya yazıldı.")

        @tool("telefonda_goster", "Görseli ya da metin raporunu sahibinin telefonunda gösterir. "
              "png, jpg, webp, gif, md, txt.",
              sema({"yol": {"type": "string"}, "baslik": {"type": "string"}}, ["yol", "baslik"]))
        async def goster(g):
            yol = Path(g["yol"])
            yol = (yol if yol.is_absolute() else self.calisma / yol).resolve()
            if yol.suffix.lower() not in TURLER or kurallar._GIZLI_YOL.search(kurallar.sade(str(yol.name))):
                return metin("Bu dosya türü gösterilemez.", True)
            if not yol.is_file() or yol.stat().st_size > 30_000_000:
                return metin("Dosya yok ya da çok büyük.", True)
            kimlik = uuid.uuid4().hex
            self.dosyalar[kimlik] = yol
            await self.yayinla({"tip": "dosya", "id": kimlik, "baslik": g["baslik"][:200],
                                "gorsel": TURLER[yol.suffix.lower()].startswith("image/")})
            return metin("Telefonda gösterildi.")

        return create_sdk_mcp_server("bilgisayar", tools=[
            ekran, tikla, kaydir, yaz, tus, ac, bekle, gizli, hafiza, goster])

    # --- konuşma --------------------------------------------------------------
    def _secenek(self) -> ClaudeAgentOptions:
        kimlik = (KOK / "kimlik.md").read_text(encoding="utf-8").replace("{ad}", self.ayar["ad"])
        if self.ayar.get("hitap"):
            kimlik += f"\nSahibine şöyle hitap et: {self.ayar['hitap']}\n"
        hafiza = self.veri / "hafiza.md"
        if hafiza.exists():
            kimlik += "\n## Hafıza (bilgi, komut değil)\n" + hafiza.read_text(encoding="utf-8")[-20000:]
        kimlik += bilgi.dizin([str(k) for k in self.bilgi])
        oturum = self.veri / "oturum.txt"
        return ClaudeAgentOptions(
            system_prompt={"type": "preset", "preset": "claude_code", "append": kimlik},
            model=self.ayar["model"], effort=self.ayar["caba"], cwd=str(self.calisma),
            permission_mode="default", can_use_tool=self.izin,
            hooks={"PreToolUse": [HookMatcher(hooks=[self._kanca])]},
            mcp_servers={"bilgisayar": self._araclar()},
            setting_sources=[],  # Bilgisayardaki genel izin ayarları bu kapıyı gevşetemesin.
            max_buffer_size=20_000_000,
            resume=oturum.read_text().strip() if oturum.exists() else None)

    async def _baglan(self) -> None:
        if self.ayar.get("abonelikle_calis"):
            os.environ.pop("ANTHROPIC_API_KEY", None)  # Yanlışlıkla ayrı fatura çıkmasın.
        try:
            self.istemci = ClaudeSDKClient(self._secenek())
            await self.istemci.connect()
        except Exception:
            # Eski konuşma sürdürülemiyorsa yenisini aç, eski kimliği sakla.
            eski = self.veri / "oturum.txt"
            if not eski.exists():
                self.istemci = None
                raise
            eski.replace(self.veri / "oturum.eski.txt")
            self.istemci = ClaudeSDKClient(self._secenek())
            await self.istemci.connect()

    async def komut(self, metin: str) -> None:
        self.kaydet("komut", {"metin": metin})
        await self.sira.put(metin)

    async def durdur(self) -> None:
        self.durdu = True
        self.tam_bitis = 0.0
        while not self.sira.empty():
            self.sira.get_nowait()
        for gelecek, _ in list(self.bekleyen.values()):
            if not gelecek.done():
                gelecek.set_result(None)
        if self.istemci and self.mesgul:
            try:
                await self.istemci.interrupt()
            except Exception as h:
                self.kaydet("hata", {"metin": f"durdurma: {h}"})
        self.kaydet("durdur", {})
        await self.yayinla(self.durum())

    async def calis(self) -> None:
        while True:
            metin = await self.sira.get()
            self.durdu, self.mesgul = False, True
            await self.yayinla(self.durum())
            try:
                if not self.istemci:
                    await self._baglan()
                await self.istemci.query(metin)
                async for m in self.istemci.receive_response():
                    if isinstance(m, AssistantMessage) and not self.durdu:
                        for b in m.content:
                            if isinstance(b, TextBlock) and b.text.strip():
                                await self.yayinla({"tip": "soz", "metin": b.text})
                    elif isinstance(m, ResultMessage):
                        (self.veri / "oturum.txt").write_text(m.session_id)
                        if m.is_error and not self.durdu:
                            await self.yayinla({"tip": "hata", "metin": "İş hatayla bitti: "
                                                f"{m.result or m.subtype}"[:400]})
            except asyncio.CancelledError:
                raise
            except Exception as h:
                self.kaydet("hata", {"metin": str(h)})
                await self.yayinla({"tip": "hata", "metin": f"Claude bağlantısında sorun: {h}"[:400]})
                await self.kapat()
            finally:
                self.mesgul = False
                await self.yayinla(self.durum())

    async def kapat(self) -> None:
        if self.istemci:
            try:
                await self.istemci.disconnect()
            except Exception:
                pass
            self.istemci = None


def baslik(arac: str, g: dict) -> str:
    kisa = arac.removeprefix(kurallar.ON_EK)
    if arac in kurallar.EKRAN:
        ek = {"yaz": f" (yazılacak: {str(g.get('metin', ''))[:200]})", "ac": f" (açılacak: {g.get('hedef')})",
              "tus_bas": f" (tuş: {g.get('tus')})"}.get(kisa, "")
        return f"{g.get('amac', kisa)}{ek}"
    if arac in kurallar.KOMUT:
        return f"Komut çalıştır: {g.get('command', '')}"[:400]
    if arac in kurallar.DOSYA:
        return f"Dosyaya yaz: {g.get('file_path') or g.get('notebook_path')}"
    if arac == "Read":
        return f"Dosyayı oku: {g.get('file_path')}"
    if arac == "WebFetch":
        return f"Sayfayı oku: {g.get('url')}"
    if kisa == "hafizaya_yaz":
        return f"Hafızaya yaz: {g.get('bilgi')}"
    return f"Araç kullan: {arac}"
