'use strict';
const $ = i => document.getElementById(i);
let ws, soru = null, kuyruk = [], dokunus = 'tek', ekranAcik = false, kalan = 0, eldeSes = false;

// --- bağlantı ---
async function basla() {
  const r = await fetch('/ben').catch(() => null);
  if (r && r.status === 401) { $('esles').hidden = false; $('uygulama').hidden = true; return; }
  $('esles').hidden = true; $('uygulama').hidden = false; baglan();
}
function baglan() {
  ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');
  ws.onmessage = e => al(JSON.parse(e.data));
  ws.onclose = () => { $('durum').textContent = 'Bilgisayara ulaşılamıyor'; kuyruk = []; kapatSoru(); setTimeout(basla, 2500); };
}
function yolla(m) {
  if (ws && ws.readyState === 1) { ws.send(JSON.stringify(m)); return true; }
  ekle('hata', 'Gönderilemedi, bilgisayara bağlantı yok.'); return false;
}
// Telefon kilitlenince bağlantı sessizce kopabiliyor. Dönünce tazele.
document.addEventListener('visibilitychange', () => { if (!document.hidden && ws && ws.readyState === 1) ws.close(); });
$('eslesForm').onsubmit = async e => {
  e.preventDefault(); $('eslesHata').textContent = '';
  const r = await fetch('/esles', { method: 'POST', body: JSON.stringify({ kod: $('kod').value }) });
  if (r.ok) basla(); else $('eslesHata').textContent = await r.text();
};

function al(m) {
  if (m.tip === 'durum') {
    $('ad').textContent = m.ad; $('durum').textContent = m.mesgul ? 'Çalışıyor' : 'Hazır';
    $('tam').checked = m.tam; kalan = m.kalan; tamYaz();
  } else if (m.tip === 'soz') { ekle('o', m.metin); oku(m.metin); }
  else if (m.tip === 'dosya') dosyaGoster(m);
  else if (m.tip === 'hata') { ekle('hata', m.metin); oku(m.metin); }
  else if (m.tip === 'onay' || m.tip === 'gizli_iste') { kuyruk.push(m); siradaki(); }
  else if (m.tip === 'kapandi') { kuyruk = kuyruk.filter(x => x.id !== m.id); if (soru && soru.id === m.id) kapatSoru(); siradaki(); }
}
function ekle(tur, metin) {
  const bos = document.querySelector('.bos'); if (bos) bos.remove();
  const p = document.createElement('p'); p.className = tur; p.textContent = metin;
  $('mesajlar').append(p); $('sohbet').scrollTop = $('sohbet').scrollHeight;
}

function dosyaGoster(m) {
  const k = document.createElement('figure'), b = document.createElement('figcaption'), yol = '/dosya/' + m.id;
  b.textContent = m.baslik; k.append(b);
  if (m.gorsel) {
    const i = document.createElement('img'); i.src = yol; i.alt = m.baslik;
    i.onload = () => { $('sohbet').scrollTop = $('sohbet').scrollHeight; }; k.append(i);
  } else {
    const d = document.createElement('button'); d.textContent = 'Raporu oku';
    d.onclick = async () => {
      const r = await fetch(yol).catch(() => null);
      $('raporBaslik').textContent = m.baslik; $('raporMetin').textContent = r ? await r.text() : 'Bilgisayara ulaşılamıyor';
      $('rapor').showModal(); $('rapor').scrollTop = 0;
    };
    k.append(d);
  }
  const bos = document.querySelector('.bos'); if (bos) bos.remove();
  $('mesajlar').append(k); $('sohbet').scrollTop = $('sohbet').scrollHeight;
}
$('raporKapat').onclick = () => $('rapor').close();

// --- onay ---
function siradaki() {
  if (soru || !kuyruk.length) return;
  soru = kuyruk.shift(); const g = soru.tip === 'gizli_iste';
  $('onay').className = soru.kritik || g ? 'kritik' : '';
  $('onayTur').textContent = g ? 'Gizli bilgi isteniyor' : soru.kritik ? 'Önemli işlem' : 'İzin gerekiyor';
  $('onayBaslik').textContent = g ? `${soru.ne}. Jarvis'in okuduğu site: ${soru.site}. Yazmadan önce aşağıdaki görüntüde adres çubuğuna bak.` : soru.baslik;
  $('onayPencere').textContent = soru.pencere ? 'Öndeki pencere: ' + soru.pencere : '';
  $('onayAyrinti').textContent = soru.ayrinti || ''; $('onay').querySelector('details').hidden = g;
  $('gizliDeger').hidden = !g; $('gizliDeger').value = ''; $('evet').textContent = g ? 'Bilgisayara yaz' : 'İzin ver';
  $('sesleCevap').hidden = !Tanima || g || !!soru.kritik;
  $('onay').showModal();
  if (g || soru.kritik) onayGoster(soru.id);
  if (navigator.vibrate) navigator.vibrate(200);
  oku(g ? soru.ne + ' gerekiyor. Telefona yaz.' : soru.kritik ? 'Önemli işlem. ' + soru.baslik + '. Onay için ekrana dokun.' : soru.baslik + '. Yapayım mı?',
    () => { if (eldeSes && soru && !g && !soru.kritik) dinle(true); });
}
async function onayGoster(id) {
  const r = await fetch('/ekran.jpg').catch(() => null);
  if (!r || !r.ok || !soru || soru.id !== id) return;
  const b = await r.blob(); if (!soru || soru.id !== id) return;
  $('onayEkran').src = URL.createObjectURL(b); $('onayEkran').hidden = false;
}
$('onayEkran').onclick = () => $('onayEkran').classList.toggle('buyuk');
function kapatSoru() { soru = null; if ($('onayEkran').src) URL.revokeObjectURL($('onayEkran').src); $('onayEkran').removeAttribute('src'); $('onayEkran').hidden = true; $('onayEkran').className = ''; $('gizliDeger').value = ''; if ($('onay').open) $('onay').close(); }
function cevap(d, sesle) { if (!soru) return; yolla({ tip: 'cevap', id: soru.id, deger: d, sesle: !!sesle }); kapatSoru(); siradaki(); }
$('evet').onclick = () => cevap(soru && soru.tip === 'gizli_iste' ? $('gizliDeger').value : true);
$('hayir').onclick = () => cevap(false);
$('onay').oncancel = e => { e.preventDefault(); cevap(false); };

// --- ses ---
const Tanima = window.SpeechRecognition || window.webkitSpeechRecognition;
const iphone = /iPhone|iPad|iPod/.test(navigator.userAgent);
let tanima = null, dinlemeyiBitir = null;
// iPhone'da konuşmanın bittiği her zaman bildirilmiyor. Sessizliği kendimiz ölçüyoruz.
function dinle(kendiliginden) {
  if (tanima) return;
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  const t = tanima = new Tanima(); t.lang = 'tr-TR'; t.interimResults = true; t.continuous = false;
  let son = '', sayac = 0, bitti = false;
  const kapat = () => {
    if (bitti) return; bitti = true; clearTimeout(sayac); tanima = null; dinlemeyiBitir = null;
    $('mik').classList.remove('dinliyor'); $('mik').textContent = 'Konuş'; $('sesleCevap').textContent = 'Sesle cevapla';
    if (son.trim()) soylendi(son.trim());
  };
  const bitir = dinlemeyiBitir = () => {
    clearTimeout(sayac); try { t.stop(); } catch { /* zaten durmuş */ }
    sayac = setTimeout(() => { kapat(); try { t.abort(); } catch { /* zaten durmuş */ } }, 1200);
  };
  t.onresult = e => {
    if (bitti) return;
    son = [...e.results].map(r => r[0].transcript).join(' '); if (!soru) $('komut').value = son;
    clearTimeout(sayac); sayac = setTimeout(bitir, 1800);
  };
  t.onerror = e => { if (!bitti && !['no-speech', 'aborted'].includes(e.error)) sesHatasi(e.error, kendiliginden); };
  t.onend = kapat;
  try { t.start(); } catch { sesHatasi('not-allowed', kendiliginden); return kapat(); }
  $('mik').classList.add('dinliyor'); $('mik').textContent = 'Dinliyor'; $('sesleCevap').textContent = 'Dinliyor';
  sayac = setTimeout(bitir, 10000);
}
function sesHatasi(kod, kendiliginden) {
  if (kendiliginden) return; // Dokunmadan açılamadı. Düğmeler zaten ekranda.
  ekle('hata', kod === 'service-not-allowed' && iphone ? (navigator.standalone
      ? 'Ana ekrandan açılan sürümde mikrofon çalışmıyor. Sayfayı Safari\'den aç.'
      : 'Ses hizmeti kapalı. iPhone Ayarları\'nda Siri ve Dikte açık olmalı.')
    : kod === 'not-allowed' ? (iphone ? 'Mikrofon izni kapalı. Safari\'nin sayfa ayarlarından Mikrofon için izin ver.' : 'Mikrofon izni kapalı. Tarayıcı ayarından aç.')
    : 'Ses alınamadı: ' + kod);
}
// iPhone ilk sesli okumaya ancak bir dokunuşta izin veriyor.
document.addEventListener('click', () => {
  if (!('speechSynthesis' in window)) return;
  const u = new SpeechSynthesisUtterance(' '); u.volume = 0; speechSynthesis.speak(u);
}, { once: true });
function soylendi(s) {
  const k = s.toLocaleLowerCase('tr').replace(/[.!?,]/g, '').trim();
  if (/^(dur|durdur|jarvis dur|hemen dur)$/.test(k)) { $('komut').value = ''; return $('dur').click(); }
  if (soru) {
    if (/^(hayır|yapma|reddet|vazgeç|iptal)$/.test(k)) return cevap(false);
    if (/^(evet|yap|tamam|onaylıyorum|izin ver)$/.test(k) && soru.tip === 'onay' && !soru.kritik) return cevap(true, true);
    return;
  }
  $('komut').value = ''; komut(s);
}
$('mik').onclick = () => {
  if (!Tanima) { ekle('hata', 'Bu tarayıcı sesi yazıya çevirmiyor. Klavyendeki mikrofonu kullan.'); $('komut').focus(); return; }
  eldeSes = true; if (tanima) dinlemeyiBitir(); else dinle();
};
$('sesleCevap').onclick = () => { if (tanima) dinlemeyiBitir(); else dinle(); };
function oku(metin, bitince) {
  if (!$('sesli').checked || !('speechSynthesis' in window)) { if (bitince) bitince(); return; }
  const u = new SpeechSynthesisUtterance(metin.replace(/https?:\/\/\S+/g, 'bağlantı').replace(/[*_#`|]/g, ''));
  u.lang = 'tr-TR'; const ses = speechSynthesis.getVoices().find(v => v.lang.replace('_', '-') === 'tr-TR'); if (ses) u.voice = ses;
  if (bitince) u.onend = bitince; speechSynthesis.speak(u);
}
$('sesli').onchange = () => { if (!$('sesli').checked) speechSynthesis.cancel(); };

// --- komut ---
function komut(s) { if (yolla({ tip: 'komut', metin: s })) ekle('ben', s); }
$('komutForm').onsubmit = e => { e.preventDefault(); const s = $('komut').value.trim(); if (s) { eldeSes = false; $('komut').value = ''; komut(s); } };
$('dur').onclick = () => { speechSynthesis.cancel(); kuyruk = []; if (yolla({ tip: 'durdur' })) ekle('o', 'Durduruldu.'); };
$('tam').onchange = () => { yolla({ tip: 'tam', acik: $('tam').checked }); };
function tamYaz() { $('tamYazi').textContent = kalan > 0 ? `Tam kontrol ${Math.ceil(kalan / 60)} dk` : 'Tam kontrol kapalı'; }
setInterval(() => { if (kalan > 0) { kalan--; if (!kalan) $('tam').checked = false; tamYaz(); } }, 1000);

// --- ekran ---
function sekme(e) {
  ekranAcik = e; $('ekranBolum').hidden = !e; $('sohbet').hidden = e;
  $('sekmeEkran').setAttribute('aria-selected', e); $('sekmeSohbet').setAttribute('aria-selected', !e);
  if (e) cek();
}
$('sekmeEkran').onclick = () => sekme(true); $('sekmeSohbet').onclick = () => sekme(false);
let cekiliyor = false;
async function cek() {
  if (cekiliyor) return; cekiliyor = true;
  while (ekranAcik) {
    if (!document.hidden) {
      const r = await fetch('/ekran.jpg').catch(() => null);
      if (r && r.ok) { const eski = $('ekran').src; $('ekran').src = URL.createObjectURL(await r.blob()); if (eski) URL.revokeObjectURL(eski); $('ekranNot').textContent = ''; }
      else $('ekranNot').textContent = r ? await r.text() : 'Bilgisayara ulaşılamıyor';
    }
    await new Promise(t => setTimeout(t, 700));
  }
  cekiliyor = false;
}
$('ekran').onclick = e => {
  const k = $('ekran').getBoundingClientRect();
  yolla({ tip: 'el', eylem: 'tikla', x: (e.clientX - k.left) / k.width, y: (e.clientY - k.top) / k.height, cift: dokunus === 'cift', sag: dokunus === 'sag' });
};
$('dokunma').querySelectorAll('[data-m]').forEach(b => b.onclick = () => { dokunus = b.dataset.m; $('dokunma').querySelectorAll('[data-m]').forEach(x => x.setAttribute('aria-pressed', x === b)); });
$('buyut').onclick = () => $('buyut').setAttribute('aria-pressed', $('ekran').classList.toggle('buyuk'));
document.querySelectorAll('[data-k]').forEach(b => b.onclick = () => yolla({ tip: 'el', eylem: 'kaydir', x: .5, y: .5, miktar: +b.dataset.k }));
document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => yolla({ tip: 'el', eylem: 'tus', tus: b.dataset.t }));
$('gizle').onclick = () => { const g = $('elMetin').type !== 'password'; $('elMetin').type = g ? 'password' : 'text'; $('gizle').setAttribute('aria-pressed', g); };
$('elForm').onsubmit = e => { e.preventDefault(); if ($('elMetin').value && yolla({ tip: 'el', eylem: 'yaz', metin: $('elMetin').value })) $('elMetin').value = ''; };
basla();
