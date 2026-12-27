# Benzer asistanlar: ikinci araştırma turu

Okuma günü: 27 Aralık 2026. Bu projelerin hiçbiri kurulmadı ve çalıştırılmadı. Bilgiler kendi sayfalarında yazanlardır.

## Kapsam ve eksikler
- **Tam okunan:** altı Jarvis projesinin README'si, Mark-X.1 ve EricTechPro/jarvis README'leri, Claude'un Aralık değişiklik listesi ve ses yardım sayfası.
- **Yalnız açıklaması ve bölüm başlıkları okunan:** dört YouTube videosu. Konuşmalar DİNLENMEDİ. YouTube otomatik erişimi "robot değilim" doğrulamasıyla durdurdu, engel aşılmadı.
- **Yalnız arama özeti görülen:** haber siteleri ve bloglar. Birincil kaynaktan doğrulanmadı.
- **Okunamayan:** Hacker News, Technopat, The New Stack ve kişisel rehber siteleri oturumun ağına kapalı. Reddit, Instagram, TikTok ve X gönderilerinden doğrudan okunan yok.

## Resmî tarafta yeni
- 15 Aralık: Claude Code'da karşılıklı sesli konuşma, web ve masaüstünde beta. Yerel ve bulut oturumlarında çalışıyor. https://claude.com/changelog/voice-conversations-in-claude-code
- Yardım sayfasına göre telefonda da var: bulut oturumunu açıp ses simgesine basılıyor. İzin soruları yine ekranda. https://support.claude.com/en/articles/11101966-use-voice-mode
- 17 Aralık: masaüstünde "quick write". Windows'ta sağ Ctrl basılı tutulup her uygulamaya konuşarak yazılıyor. https://claude.com/changelog/dictate-with-quick-write
- Türkçe genel ses modunun listesinde, beta. Claude Code konuşmasının dil listesi yazılmamış, denenecek.
- Aralık değişiklik listesinde uyandırma sözcüğü yok.

Sonuç: videolarda haftalarca kurulan ses katmanının büyük bölümü artık hazır geliyor. Kendi ses kodumuz ilk sürümde gerekmiyor.

## Projeler ve alınan fikirler
Karar hepsi için aynı: kurma, fikrini al, yeniden yaz.
- **ethanplusai/jarvis** (macOS, kişisel kullanım lisansı): başlattığı işlerde izinleri varsayılan olarak atlıyor. *Fikir:* web ya da ekran okunan turda işlem yapan araçlar kapanıyor. Hafıza: her bilgi ayrı düz metin dosyası, bir dizin. https://github.com/ethanplusai/jarvis
- **ehteshambuildagents/jarvis** (Windows desteği, MIT): Agent SDK, var olan Claude girişi. *Fikir:* yazma yetkisi kodda varsayılan kapalı. Windows başlatıcısı ise yazmayı açık başlatıyor. https://github.com/ehteshambuildagents/jarvis
- **EliseyRotar/jarvis-ai** (Windows 11, MIT): *Fikir:* en doğrudan yol önce: komut, sonra tarayıcı, en son ekran kontrolü. Uyandırma sözcüğü konuşmayı da kesiyor. https://github.com/EliseyRotar/jarvis-ai
- **Kloom89/harvis** (Windows 11, ticari kullanıma kapalı): *Fikir:* uyandırma sözcüğü kullanıcının kendi altı kaydıyla her dilde öğreniliyor. Araç, işini yaptıktan sonra sonucu denetliyor. https://github.com/Kloom89/harvis
- **samukbg/Jarvis-Live** (MIT, avatar bölümü ticari kullanıma kapalı): *Fikir:* aynı iş 90 saniye içinde ikinci kez başlatılmıyor. https://github.com/samukbg/Jarvis-Live
- **EricTechPro/jarvis** (AGPL-3.0): *Fikir:* hafıza bir not klasörü, ham kaynaklar salt okunur, işlem yetkisi başlangıçta kapalı. https://github.com/EricTechPro/jarvis
- **Julian-Ivanov/jarvis-voice-assistant** (Windows, MIT): ücretli API anahtarı istiyor. *Fikir:* tek hareketle bütün çalışma alanını açma. https://github.com/Julian-Ivanov/jarvis-voice-assistant
- **FatihMakes/Mark-X.1** (Python, ticari kullanım yasak): uygulama açma, WhatsApp, hava durumu, kısa ve uzun hafıza. https://github.com/FatihMakes/Mark-X.1

İlk altı projenin sayfasında Türkçe desteği yazmıyor.

## Ders çıkarılan olay
Basına göre Şubat 2026'da bir OpenClaw ajanı, "önce onay al" denmesine rağmen sahibinin yüzlerce e-postasını sildi. Bir kaynak nedeni, uzun konuşma özetlenirken yönergenin kaybolmasına bağlıyor (tek kaynak). https://oecd.ai/en/incidents/2026-02-23-d55b

## Tasarıma eklenen kurallar
1. Onay kuralı konuşmada değil, izin ayarında durur. Konuşma özetlense de kaybolmaz.
2. Dışarıdan içerik okunan işte gönderme ve silme kendiliğinden çalışmaz.
3. Hafıza düz metin dosyalarıdır. Kullanıcı okuyup düzeltebilir. Vektör veritabanı ilk sürümde yok.
4. İş yolu sırası: bağlantı, komut, tarayıcı, en son ekran kontrolü.
5. Her zamanlanmış iş önce yalnız okuyarak denenir, sonra yetki alır.
6. Her iş bitince sonucu denetlenir, sonra "bitti" denir.
7. İlk işler: sabah özeti ve e-posta yanıt taslağı. Okunan rehberlerin en sık önerdiği başlangıç bu.
