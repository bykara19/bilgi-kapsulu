# Jarvis kurulumu

Durum: taslak. Linux'ta sanal ekranla uçtan uca denendi, **Windows'ta henüz denenmedi**.

## Ne yapar
Telefondaki sayfadan sesle ya da yazıyla komut verirsin. Claude bilgisayarının ekranını görür, fareyi ve klavyeyi kullanır, uygulama ve site açar, dosyalarla çalışır. İstersen Ekran sekmesinden bilgisayarı parmağınla kendin yönetirsin.

## Bilgisayarda (Windows)
1. PowerShell'de sırayla kur: `winget install Python.Python.3.13`, `winget install Git.Git`, `winget install Anthropic.ClaudeCode`, `winget install Tailscale.Tailscale`. Sonra PowerShell'i kapatıp aç.
2. `claude auth login` yaz, kendi Claude hesabınla gir.
3. Tailscale'i aç, hesap oluştur ve gir. Hesapta iki adımlı doğrulama açık olsun.
4. Projeyi indir:
   `git clone -b claude/upbeat-curie-843k1f https://github.com/bykara19/bilgi-kapsulu.git`
   sonra `cd bilgi-kapsulu\jarvis`
5. `powershell -ExecutionPolicy Bypass -File .\kur.ps1` (yalnız bu komut için geçerlidir, genel ayarı değiştirmez)
6. `powershell -ExecutionPolicy Bypass -File .\baslat.ps1` Ekranda 8 haneli kod çıkar. Pencere açık kalsın.
7. İkinci bir PowerShell'de `tailscale serve --bg 8765`. HTTPS'i açman istenirse verdiği bağlantıdan aç. Telefonda kullanacağın `https://...ts.net` adresini yazar. Bu adın herkese açık sertifika kaydına girdiğini bil, bilgisayar adında kişisel bilgi olmasın.
   **`tailscale funnel` kullanma:** o, sayfayı bütün internete açar.

## Telefonda
1. Tailscale uygulamasını kur, aynı hesapla gir.
2. Adresi Chrome'da (iPhone'da Safari) aç, 8 haneli kodu gir.
3. Konuş düğmesine bas, mikrofona izin ver. İstersen sayfayı ana ekrana ekle.

## İlk sınama sırası
1. Ekran sekmesinde görüntü geliyor mu, dokunduğun yere tıklıyor mu.
2. Not Defteri'ni aç, "Bilgisayara yaz" ile `Çok-Gizli_9 şĞüİı@#€|` yaz. Birebir aynı çıkmalı. Caps Lock açıkken bir kez daha dene. Çıkmıyorsa şifre girişini kullanma.
3. Sesle: "Not Defteri'ni aç ve merhaba yaz."
4. İş sürerken Durdur'a bas.
5. Wi-Fi'yi kapatıp mobil internetle yeniden dene.

## İzinler
- **Normal:** her tıklama ve yazma için sorar. Sesle "evet" diyebilirsin.
- **Tam kontrol:** telefondan açılır, 30 dakika sürer. Ekran işleri sormadan yürür.
- **Her zaman, dokunarak onay:** gönderme, ödeme, silme, yayın, komut satırı, program çalıştırma, tanınmayan araçlar.
- **Şifre ve kodlar:** telefondaki gizli alana yazarsın, bilgisayardaki alana girer. Claude'a gitmez, kayda yazılmaz.
- **Durdur:** işi keser, bekleyen onayları reddeder, tam kontrolü kapatır.

## Sınırlar
- Bilgisayar açık, uyanık ve kilidi açık olmalı. Kilit ekranını ve Windows'un yönetici onayı penceresini yönetemez.
- Yalnız ana ekranı görür.
- Tıklamanın önemli olup olmadığı Claude'un yazdığı açıklamaya ve işaretine bakılarak anlaşılır. Claude yanlış açıklarsa tam kontrolde önemli bir tıklama sorulmadan geçebilir. Banka ve ödeme işlerinde tam kontrolü kapalı tut.
- Şifre alana girdikten sonra "göster" düğmesine basılırsa ekran görüntüsünde görünür.
- Ekran görüntüleri işlenmek için Anthropic'e gider. Ses, telefonun tarayıcısının kendi hizmetinde (Google ya da Apple) yazıya çevrilebilir.
- "Robot değilim" doğrulamasını Claude çözmez, Ekran sekmesinden sen yaparsın.
- iPhone'da ana ekrana eklenen sürümde mikrofon çalışmayabilir. Olmazsa Safari'den aç ya da klavyenin mikrofonunu kullan.
- Kullanım Claude aboneliğinin sınırlarından düşer. Ekranla yapılan işler daha çok harcar.

## Telefon kaybolursa
Tailscale hesabından o telefonu kaldır. Bilgisayarda `veri\telefonlar.json` dosyasını silip Jarvis'i yeniden başlat.

## Dosyalar
`kurallar.py` izin kuralları, `ajan.py` Claude bağlantısı, `masaustu.py` ekran ve klavye, `sunucu.py` telefon bağlantısı, `web/` telefon ekranı, `kimlik.md` kişilik ve kurallar. Kişisel veriler `veri/` ve `ayarlar.json` içinde kalır, depoya girmez.

Denemeler: `python -m pytest` (`pytest pytest-aiohttp` gerekir).
