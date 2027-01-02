# Jarvis kurulumu

Durum: 2 Ocak 2027'de Windows'a kuruldu. Görüntü, tıklama, sesli komut, yazı, Durdur ve ev dışından bağlantı iPhone ile denendi, kodda değişiklik gerekmedi.

## Ne yapar
Telefondaki sayfadan sesle ya da yazıyla komut verirsin. Claude bilgisayarının ekranını görür, fareyi ve klavyeyi kullanır, uygulama ve site açar, dosyalarla çalışır. İstersen Ekran sekmesinden bilgisayarı parmağınla kendin yönetirsin.

## Bilgisayarda (Windows)
1. (Claude Code ayrıca şart değil, Jarvis'in paketiyle gelir: `.venv\Lib\site-packages\claude_agent_sdk\_bundled\claude.exe`.) PowerShell'de sırayla kur: `winget install Python.Python.3.13`, `winget install Git.Git`, `winget install Anthropic.ClaudeCode`, `winget install Tailscale.Tailscale`. Sonra PowerShell'i kapatıp aç.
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
2. iPhone Ayarları'nda Siri ve Dikte'nin açık olduğuna bak. Kapalıysa Safari sesi yazıya çevirmez.
3. Adresi **Safari'de** aç, 8 haneli kodu gir. (Android'de Chrome.)
4. Konuş düğmesine bas, mikrofona ve konuşma tanımaya izin ver. Susunca komut kendiliğinden gider.
5. Ana ekrana eklerken "Web Uygulaması Olarak Aç" seçeneğini **kapat**. Açık kalırsa mikrofon çalışmaz.
6. Sesli cevap duyulmuyorsa telefonun sessiz düğmesine ve sesine bak.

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

## Hafıza ve yetenekler
- `ayarlar.json` içindeki `bilgi_klasorleri` listesine not ve yöntem klasörlerinin tam yolu yazılır. Örnek: `"bilgi_klasorleri": ["C:\\Notlar", "C:\\Yontemler"]`. Değişiklik Jarvis yeniden başlayınca geçerli olur.
- Jarvis o klasörlerdeki `SKILL.md` ve `.md` dosyalarının listesini bilir, işe göre açıp okur. Dosyalar yerinde kalır, Jarvis onlara kendiliğinden yazmaz. Okuduğu metin işlenmek için Anthropic'e gider.
- Adında şifre, parola, .env, credential geçen dosyalar her zaman dokunarak onay ister. Başka adla şifre tutulan klasörü listeye ekleme.
- Kısa ve herkese açık https sayfalarını sormadan okur. Uzun adresleri ve ev ağındaki adresleri sorar.
- Raporlar ve görseller telefonda konuşma içinde açılır. Dosyalar `calisma/` klasöründedir.
- Görseli sahibinin tarayıcısındaki araçla (Gemini, Flow) üretir, yalnız ücretsiz günlük hakkı kullanır.

## Güncelleme
Jarvis penceresini kapat, `git pull` yap, `kur.ps1` ve `baslat.ps1` çalıştır. Eşleşen telefon ve hafıza korunur.

## Sınırlar
- Bilgisayar açık, uyanık ve kilidi açık olmalı. Kilit ekranını ve Windows'un yönetici onayı penceresini yönetemez.
- Yalnız ana ekranı görür.
- Tıklamanın önemli olup olmadığı Claude'un yazdığı açıklamaya ve işaretine bakılarak anlaşılır. Claude yanlış açıklarsa tam kontrolde önemli bir tıklama sorulmadan geçebilir. Banka ve ödeme işlerinde tam kontrolü kapalı tut.
- Şifre alana girdikten sonra "göster" düğmesine basılırsa ekran görüntüsünde görünür.
- Ekran görüntüleri işlenmek için Anthropic'e gider. Ses, telefonun tarayıcısının kendi hizmetinde (Google ya da Apple) yazıya çevrilebilir.
- "Robot değilim" doğrulamasını Claude çözmez, Ekran sekmesinden sen yaparsın.
- iPhone'da mikrofon yalnız Safari sayfasında çalışır, ana ekrana web uygulaması olarak eklenen sürümde çalışmaz (WebKit hata kaydı 225298). Yedek yol klavyenin mikrofonudur.
- iPhone ekranı kilitliyken ya da başka uygulamadayken Jarvis dinlemez ve onay isteği görünmez. Onay 2 dakika içinde gelmezse iş reddedilir.
- Kullanım Claude aboneliğinin sınırlarından düşer. Ekranla yapılan işler daha çok harcar.

## Telefon kaybolursa
Tailscale hesabından o telefonu kaldır. Bilgisayarda `veri\telefonlar.json` dosyasını silip Jarvis'i yeniden başlat.

## Dosyalar
`kurallar.py` izin kuralları, `ajan.py` Claude bağlantısı, `masaustu.py` ekran ve klavye, `bilgi.py` not ve yöntem dizini, `sunucu.py` telefon bağlantısı, `web/` telefon ekranı, `kimlik.md` kişilik ve kurallar. Kişisel veriler `veri/` ve `ayarlar.json` içinde kalır, depoya girmez.

Denemeler: `python -m pytest` (`pytest pytest-aiohttp` gerekir).
