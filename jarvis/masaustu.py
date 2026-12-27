"""Ekranı görme, fare ve klavye. Koordinatlar 0-1 arası orandır."""
from __future__ import annotations

import io
import os
import subprocess
import sys
import time

WINDOWS = sys.platform == "win32"
if WINDOWS:
    import ctypes
    try:  # Ölçekli ekranda tıklamanın kaymaması için, pynput'tan önce.
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        ctypes.windll.user32.SetProcessDPIAware()


class Masaustu:
    def __init__(self) -> None:
        from pynput import keyboard, mouse
        self._k, self._m = keyboard, mouse
        self.klavye, self.fare = keyboard.Controller(), mouse.Controller()

    @staticmethod
    def _ekran():
        import mss
        with mss.mss() as s:
            return dict(s.monitors[1])

    def goruntu(self, genislik: int = 1280, kalite: int = 70) -> tuple[bytes, int, int]:
        import mss
        from PIL import Image
        with mss.mss() as s:
            ham = s.grab(s.monitors[1])
        r = Image.frombytes("RGB", ham.size, ham.bgra, "raw", "BGRX")
        if r.width > genislik:
            r = r.resize((genislik, round(r.height * genislik / r.width)))
        b = io.BytesIO()
        r.save(b, "JPEG", quality=kalite)
        return b.getvalue(), r.width, r.height

    def _git(self, x: float, y: float) -> None:
        if not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError("Koordinat ekranın dışında")
        e = self._ekran()
        self.fare.position = (e["left"] + min(int(x * e["width"]), e["width"] - 1),
                              e["top"] + min(int(y * e["height"]), e["height"] - 1))
        time.sleep(0.05)

    def tikla(self, x: float, y: float, dugme: str = "sol", kac: int = 1) -> None:
        self._git(x, y)
        self.fare.click(self._m.Button.right if dugme == "sag" else self._m.Button.left, kac)

    def kaydir(self, x: float, y: float, miktar: int) -> None:
        self._git(x, y)
        self.fare.scroll(0, max(-30, min(30, miktar)))

    def yaz(self, metin: str) -> None:
        # Pano kullanılmaz: pano geçmişinde şifre kalmasın.
        for c in metin:
            if c == "\n":
                self.tus("enter")
            elif WINDOWS:
                self._harf_windows(c)
            else:
                self.klavye.type(c)
            time.sleep(0.008)

    @staticmethod
    def _harf_windows(c: str) -> None:
        """Harfi tuş olarak değil doğrudan karakter olarak yollar. Caps Lock ve dil düzeni etkilemez."""
        from pynput._util.win32 import INPUT, INPUT_union, KEYBDINPUT, SendInput
        ham = c.encode("utf-16-le")
        for kod in (int.from_bytes(ham[i:i + 2], "little") for i in range(0, len(ham), 2)):
            for birak in (0, KEYBDINPUT.KEYUP):
                girdi = INPUT(type=INPUT.KEYBOARD, value=INPUT_union(
                    ki=KEYBDINPUT(dwFlags=KEYBDINPUT.UNICODE | birak, wVk=0, wScan=kod)))
                SendInput(1, ctypes.byref(girdi), ctypes.sizeof(INPUT))

    def tus(self, birlesim: str) -> None:
        K = self._k.Key
        ad = {"win": K.cmd, "ctrl": K.ctrl, "alt": K.alt, "shift": K.shift, "enter": K.enter,
              "esc": K.esc, "tab": K.tab, "space": K.space, "bosluk": K.space, "geri": K.backspace,
              "backspace": K.backspace, "delete": K.delete, "yukari": K.up, "up": K.up,
              "asagi": K.down, "down": K.down, "sol": K.left, "left": K.left, "sag": K.right,
              "right": K.right, "home": K.home, "end": K.end, "pageup": K.page_up,
              "pagedown": K.page_down, **{f"f{i}": getattr(K, f"f{i}") for i in range(1, 13)}}
        tuslar = []
        for p in birlesim.lower().replace(" ", "").split("+"):
            if p not in ad and len(p) != 1:
                raise ValueError(f"Bilinmeyen tuş: {p}")
            tuslar.append(ad.get(p, p))
        basili = []
        try:
            for t in tuslar:
                self.klavye.press(t)
                basili.append(t)
        finally:
            for t in reversed(basili):
                self.klavye.release(t)

    def ac(self, hedef: str) -> None:
        """Adres, dosya, klasör ya da Başlat menüsündeki uygulama adı."""
        if hedef.startswith(("http://", "https://")):
            import webbrowser
            webbrowser.open(hedef)
        elif os.path.exists(hedef):
            if WINDOWS:
                os.startfile(hedef)  # noqa: S606
            else:
                subprocess.Popen(["xdg-open", hedef])
        elif WINDOWS:
            self.tus("win")
            time.sleep(0.8)
            self.yaz(hedef)
            time.sleep(1.2)
            self.tus("enter")
        else:
            raise ValueError("Uygulama adıyla açma yalnız Windows'ta var")

    def pencere(self) -> str:
        """Öndeki pencerenin başlığı."""
        if WINDOWS:
            u = ctypes.windll.user32
            u.GetForegroundWindow.restype = ctypes.c_void_p
            h = ctypes.c_void_p(u.GetForegroundWindow())
            t = ctypes.create_unicode_buffer(512)
            u.GetWindowTextW(h, t, 512)
            return t.value
        try:
            return subprocess.run(["xdotool", "getactivewindow", "getwindowname"], text=True,
                                  capture_output=True, timeout=2).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return ""
