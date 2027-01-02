# Kişisel asistan: hazırlık notu

Okuma günü: 27 Aralık 2026. Jarvis 2 Ocak 2027'de kullanıcının bilgisayarına kuruldu ve denendi. Uygulama taslağı: `jarvis/`, kurulum: `jarvis/KURULUM.md`. İkinci araştırma turu: `asistan/BENZERLERI.md`.

## Karar
Beyin Claude, gövde kullanıcının bilgisayarındaki Claude Code, komut yolu telefon ve ses.

- Ana model: Claude Opus 5.6. Günlük işlerin hepsi.
- Çok zor işler: Claude Fable 5.2. Daha güçlü, daha pahalı.
- Hızlı ve basit işler: Claude Haiku 5.5.

Bağımsız sıralamalar tek bir birinci göstermiyor, listeye göre Claude ve GPT modelleri yer değiştiriyor. Claude'un seçilme nedeni sıralama değil: dosya, komut, tarayıcı, ekran, hafıza, skill ve izin sistemi aynı üründe hazır.

## Resmî belgelerden doğrulananlar
- **Telefondan yönetme:** Uzaktan kontrol Pro, Max, Ultra, Team ve Enterprise'da var. Bilgisayar açık kalmalı. https://code.claude.com/docs/en/remote-control
- **Sesli arama:** Masaüstünün Code sekmesinde beta, Claude sesli cevap veriyor. İzin soruları ekrandan yanıtlanıyor. https://code.claude.com/docs/en/desktop
- **Türkçe:** Genel ses modunda beta olarak destekleniyor. Code sekmesindeki sesli arama için belgede dil listesi yok, denenecek. https://support.claude.com/en/articles/11101966-use-voice-mode
- **Ekran kontrolü:** Windows'ta yalnız masaüstü uygulamasından çalışıyor, terminalden çalışmıyor. Tarayıcıya yalnız bakabiliyor, tarayıcı işi Chrome eklentisiyle yapılıyor. https://code.claude.com/docs/en/computer-use
- **Telegram:** Resmî eklenti var, araştırma önizlemesi. Yalnız oturum açıkken mesaj alıyor. https://code.claude.com/docs/en/channels
- **Zamanlanmış yerel iş:** Uygulama açık ve bilgisayar uyanıkken çalışıyor. https://code.claude.com/docs/en/desktop-scheduled-tasks
- **Maliyet:** Abonelikle giriş yapılınca Agent SDK kullanımı abonelik sınırlarından düşüyor. https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- **Bulut oturumunun bilgisayara bağlanması:** x64 Windows'ta Claude Desktop v19.28495.0 veya üstü gerekiyor ve kademeli açılıyor. https://code.claude.com/docs/en/claude-code-on-the-web

## Eksik kalan parça
İncelenen resmî sayfalarda uyandırma sözcüğü ("Hey Jarvis") yok. İstenirse kendimiz yazarız.

## Ses parçaları (yalnız özel katman gerekirse)
Lisanslar 27 Aralık 2026'da resmî model kartından ya da deposundan okundu. Hiçbiri indirilmedi.
- whisper-large-v3-turbo: kart MIT, Türkçe var. SERBEST. https://huggingface.co/openai/whisper-large-v3-turbo
- faster-whisper: kod MIT. SERBEST. https://github.com/SYSTRAN/faster-whisper
- freya-tts-small: kart Apache-2.0, Türkçe, tek ses. SERBEST. Üretici RTX 4090'da ilk sesi yaklaşık 0,5 saniye veriyor. https://huggingface.co/freyavoice/freya-tts-small
- Chatterbox: kart etiketi MIT, Türkçe var. SERBEST. https://huggingface.co/ResembleAI/chatterbox
- silero-vad: kod MIT. SERBEST. https://github.com/snakers4/silero-vad
- openWakeWord: kod Apache-2.0, hazır modeller CC BY-NC-SA 4.0 ve yalnız İngilizce. KOŞULLU: kişisel kullanım olur, ticari kullanım YASAK. https://github.com/dscripka/openWakeWord

## Hazır Jarvis projeleri
OpenClaw ve benzerleri kurulmayacak. Güvenlik incelemeleri çok sayıda açık ve aşırı yetki sorunu bildiriyor. https://www.kaspersky.com/blog/openclaw-vulnerabilities-exposed/55263/

## Denenen
`claude-agent-sdk` 0.2.205 ayrı bir ortama kuruldu ve yüklendi. İzin kapısı, hafıza, oturum sürdürme, skill ve harcama sınırı seçenekleri mevcut. Uçtan uca çalışma denenmedi.

## Verilen kararlar
- 27 Aralık 2026: Komut yolu hem ses hem telefondan yazı. Yazı için Claude uygulaması (uzaktan kontrol), ses için masaüstündeki sesli arama. Uzaktayken ses için telefondaki Claude Code sesli araması, yalnız bulut oturumunda belgelenmiş. İkisi aynı oturuma bağlanacak, aynı hafızayı kullanacak. Bu birlikte çalışma kurulumda sınanacak.

- 27 Aralık 2026: Hedef, telefondan sesle bilgisayarın tamamını yönetmek (uygulamalar, masaüstü, site girişleri). Hazır özellikler bunu tek başına karşılamadığı için kendi uygulamamız yazıldı. Önceki "ses için hazır sesli arama" kararı yedek yol oldu.
- Telefon iPhone. Mikrofon yalnız Safari sayfasında çalışır, bu yüzden ana ekrana web uygulaması olarak eklenmez.
- Taslak Linux'ta sanal ekran ve gerçek Claude ile denendi: eşleşme, elle dokunma, komut, onay, telefondan şifre girişi, durdurma. Mikrofon, sesli okuma, Tailscale ve Windows denenmedi.

## Başlamadan önce netleşecekler
- Bilgisayar sürekli açık kalacak mı.
- Hangi işler onaysız yapılabilir.
- Ekran kartı (yalnız yerel ses için).
- Asistan dosyaları için ayrı ve gizli bir depo. Bu depo herkese açık.
