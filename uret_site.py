# -*- coding: utf-8 -*-
"""USUL365 site ureticisi. Sayfalar ELLE YAZILMAZ.
Kaynak: icerik/urunler.json + her urunun 07_surum_gecmisi/CHANGELOG.md + VERSION.txt
Kullanim kilavuzu (Guard): 2.0 Yardim sayfasi - src/Guard/YardimSayfasi.xaml.cs (Bolumler) + Strings/tr-TR/Resources.resw; uygulamanin F1 yardimiyla tek kaynak (hukum_1712zs)
Kullanim kilavuzu (Namaz Vakti): 2.0 Yardim sayfasi - veri/yardim.json bolumler + src/NamazVakti/Strings/tr-TR/Resources.resw (Kaynakca, Hesaplama notlari, Surum) + veri/icerik.db ilmihal kaynaklari + veri/konum.db ilce sayisi; YardimSayfasi.xaml.cs Kur() sirasiyla (hukum_1812b)
Calistirma: python uret_site.py"""
import ast, json, html, re, sqlite3
from datetime import datetime
from pathlib import Path

WEB = Path(__file__).resolve().parent
MS  = WEB.parent / "01_microsoft_store"
SUR = {"guard":       MS/"01_USUL365_Guard/07_surum_gecmisi",
       "hesappro":    MS/"02_USUL365_HesapPro/07_surum_gecmisi",
       "namaz-vakti": MS/"03_USUL365_NamazVakti/07_surum_gecmisi",
       "blok-dusur":  MS/"OYUNLAR/01_USUL365_Blok/07_surum_gecmisi"}

D = json.loads((WEB/"icerik/urunler.json").read_text(encoding="utf-8"))
M, U = D["marka"], D["urunler"]
e, Z = html.escape, datetime.now().strftime("%d.%m.%Y %H:%M")

def changelog(s):
    y = SUR.get(s, Path("/yok"))/"CHANGELOG.md"
    if not y.exists(): return []
    out, cur = [], None
    for r in y.read_text(encoding="utf-8", errors="replace").splitlines():
        r = r.rstrip()
        if r.startswith("## "): cur = (r[3:].strip(), []); out.append(cur)
        elif r.startswith("- ") and cur: cur[1].append(r[2:].strip())
    return out

def surum(s, vars):
    y = SUR.get(s, Path("/yok"))/"VERSION.txt"
    if y.exists():
        m = re.search(r"\b(\d+\.\d+\.\d+(?:\.\d+)?)\b", y.read_text(encoding="utf-8", errors="replace"))
        if m: return m.group(1)
    return vars or ""

def gorseller(s):
    k = WEB/"uygulamalar"/s/"gorseller"
    return sorted(f.name for f in k.iterdir() if f.suffix.lower() in (".png",".jpg",".jpeg")) if k.exists() else []

def store(u, cid):
    return "https://apps.microsoft.com/detail/%s?hl=tr-TR&amp;gl=TR&amp;cid=%s" % (u["storeId"], cid)

BAS = ('<!DOCTYPE html>\n<html lang="tr"><head>\n<meta charset="utf-8">'
 '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
 '<link rel="icon" href="/favicon.ico" sizes="any">'
 '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<title>%s</title>'
 '<meta name="description" content="%s">\n'
 '<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">\n'
 '<link rel="stylesheet" href="/ortak.css"><link rel="stylesheet" href="/site.css">\n</head><body>')
SON = '<script src="/ortak.js"></script></body></html>'

def yaz(yol, s):
    p = WEB/yol; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8"); print("  %-42s %6d bayt" % (yol, len(s.encode())))

def kart(u, tarayici=False):
    # Kartta surum GOSTERILMEZ (Yusuf, 19.08): ziyaretciye bir sey soylemiyor,
    # urunun bakimda oldugunu sayfa altindaki surum gecmisi zaten tarihleriyle anlatiyor.
    vt = ""
    if tarayici:
        bag = '<a class="tumkart" href="%s">Oyna &#8594;</a>' % u["oyunBag"]
    else:
        bag = '<a class="tumkart" href="%s">%s &#8594;</a>' % (u["sayfa"], "Ürünü tanıyın")
        if u.get("storeId"):
            bag += ('<a class="ikincil" id="lnk-%s" href="%s" target="_blank" rel="noopener">Microsoft Store</a>'
                    % (u["slug"], store(u, "site_anasayfa")))
    return ('<div class="urun"><div class="ubas"><div class="uikon"><img src="/ikonlar/%s" alt=""></div>'
      '<div><span class="uad">%s</span><span class="uetiket">%s%s</span></div></div>'
      '<p class="uaciklama">%s</p><div class="ubaglar">%s</div>'
      '<span class="sayac" id="stat-%s"></span></div>'
      % (u["ikon"], e(u["ad"]), e(u["etiket"]), vt, e(u["kisa"]), bag, u["slug"]))

def bolum(bid, baslik, aciklama, kartlar):
    return ('<section class="bolum" id="%s"><h2>%s</h2><p class="aciklama">%s</p>'
            '<div class="izgara">%s</div></section>' % (bid, baslik, aciklama, kartlar))

# --- ANA SAYFA ---
uyg   = [u for u in U if u["tur"] == "uygulama"]
oyunS = [u for u in U if u["tur"] == "oyun" and u.get("storeId")]
oyunT = [u for u in U if u["tur"] == "oyun" and u.get("oyunBag")]
ilke = "".join('<div class="ilke"><h3>%s</h3><p>%s</p></div>' % (e(i["b"]), e(i["a"])) for i in M["ilkeler"])
yaz("index.html", BAS % (e(M["ad"])+" — "+e(M["baslik"]), e(M["girisMetni"][:150])) +
 '<div class="en"><section class="hero"><div class="kucuk">%s</div><h1>%s</h1><p>%s</p></section>'
 '<section class="ilkeler">%s</section>%s%s%s</div>'
 % (e(M["ustetiket"]), e(M["baslik"]), e(M["girisMetni"]), ilke,
    bolum("uygulamalar", "Uygulamalar", "Microsoft Store üzerinden dağıtılan masaüstü uygulamaları.",
          "".join(kart(u) for u in uyg)),
    bolum("oyunlar", "Oyunlar &mdash; Microsoft Store", "Windows için indirilebilir oyunlar.",
          "".join(kart(u) for u in oyunS)),
    bolum("playables", "Google Playables", "Tarayıcıda doğrudan oynanan sürümler; Google Playables için hazırlanıyor.",
          "".join(kart(u, True) for u in oyunT))) + SON)

# --- KULLANIM KILAVUZU (12.10 site bakimi 2; gorev #314 #319, hukum Yusuf 12.10 14:10 H16 a) ---
# Kilavuz ELLE YAZILMAZ: bolum listesi urunun 2.0 Yardim (F1) sayfasindan (src/Guard/YardimSayfasi.xaml.cs Bolumler, regex ile
# okunur - kod kosturulmaz), metinler urunun Strings/tr-TR/Resources.resw'sinden (hukum_1712zs; 1.0 ui/help_dialog.py + metin.db yerine).
# Eksik anahtar sessiz dusmez: uretim durur. Urun sayfasindaki 'Kullanim kilavuzu' dugmesi bu dosyaya bakar - URUN SAYFALARI'ndan once uretilir.
KILAVUZ = {"guard": MS/"01_USUL365_Guard"}
KLSTIL = ('<style>.klv{max-width:880px;margin:0 auto;padding:0 20px 8px}.klv .hero{padding:46px 0 30px}'
 '.kkonu{background:var(--kart);border:1px solid var(--cizgi);border-radius:14px;padding:14px 20px 12px;'
 'margin:26px 0 6px;columns:2;column-gap:32px}'
 '.kkonu b{display:block;font-family:"Space Mono",monospace;font-size:10.5px;letter-spacing:1.6px;'
 'text-transform:uppercase;color:var(--soluk);margin:8px 0 2px;break-after:avoid}'
 '.kkonu a{display:block;font-size:14.5px;padding:2px 0}.kkonu a:hover{color:var(--altin)}'
 '.kgrup{font-family:"Space Mono",monospace;font-size:11px;letter-spacing:2px;text-transform:uppercase;'
 'color:var(--altin);margin:30px 0 0}'
 '.kb{background:var(--kart);border:1px solid var(--cizgi);border-radius:14px;padding:4px 22px 14px;'
 'margin-top:12px;scroll-margin-top:76px}'
 '.kb h2{font-size:19px;margin:16px 0 6px;padding-left:12px;border-left:3px solid var(--altin)}'
 '.kb p{margin:8px 0;font-size:15px;line-height:1.7}'
 '@media(max-width:820px){.kkonu{columns:1}}</style>')

def yardim_listesi(kok):
    # 2.0 Yardim sayfasinin bolum listesi (C#; regex ile okunur, kod kosturulmaz). Grup satiri ('__grup__', [grup anahtari]).
    cs = (kok/"src"/"Guard"/"YardimSayfasi.xaml.cs").read_text(encoding="utf-8-sig")
    blok = cs.split("Bolumler =", 1)[1].split("];", 1)[0]
    bol = [("__grup__" if b == "Grup" else b.strip('"'), re.findall(r'"([^"]+)"', g))
           for b, g in re.findall(r'\((Grup|"[^"]+"), \[([^\]]*)\]\)', blok)]
    if not bol: raise SystemExit("KILAVUZ: YardimSayfasi.xaml.cs Bolumler okunamadi")
    return bol

def yardim_metni(kok, proje="Guard"):
    # resw tr-TR: 'Sayfa.Content' adlari uygulamadaki gibi 'Sayfa/Content' anahtariyla.
    import xml.etree.ElementTree as ET
    T = {}
    for d in ET.parse(kok/"src"/proje/"Strings"/"tr-TR"/"Resources.resw").getroot().iter("data"):
        v = d.find("value")
        T[d.get("name").replace(".", "/")] = (v.text or "") if v is not None else ""
    return T

# Yer tutuculu govde: YardimSayfasi.Metin ile ayni (yrd_guncelleme; surum paket surumu)
KYER = {"yrd_guncelleme": {"menu": "SayfaGuncellemeler/Content", "dugme": "pgu_store", "denetle": "pgu_denetle",
                           "kendim": "pgu_kendim", "yukselt": "pgu_yukselt", "geri": "pgu_geri_kopyala"}}

def kilavuz(u, kok):
    v = surum(u["slug"], u.get("surum"))
    bol, T = yardim_listesi(kok), yardim_metni(kok)
    konu, gov = [], []
    for b, g in bol:
        if b == "__grup__":
            konu.append("<b>%s</b>" % e(T[g[0]])); gov.append('<div class="kgrup">%s</div>' % e(T[g[0]])); continue
        ps = [T[x].format(surum=v, **{a: T[y] for a, y in KYER[x].items()}) if x in KYER else T[x] for x in g]
        bid = re.sub(r"^(sayfa|yrd_|baslik_)", "", b.split("/")[0].lower())
        konu.append('<a href="#%s">%s</a>' % (bid, e(T[b])))
        gov.append('<section class="kb" id="%s"><h2>%s</h2>%s</section>' % (bid, e(T[b]), "".join("<p>%s</p>" % e(p) for p in ps)))
    ozet = "%s kullanım kılavuzu: bölümler menüdeki sırasıyla, uygulamanın yardım metinlerinden." % u["ad"]
    yaz("uygulamalar/%s/yardim.html" % u["slug"], BAS % ("Kullanım kılavuzu — " + e(u["ad"]), e(ozet[:150])) + KLSTIL +
      '<div class="en"><div class="klv"><section class="hero"><div class="kucuk">%s &middot; v%s</div>'
      '<h1>Kullanım kılavuzu</h1><p>Bölümler uygulamanın menüsüyle aynı sıradadır. Uygulamada yardım, menüdeki %s ile '
      'açılır.</p><div class="dbtnler"><a class="dbtn ikinci" href="%s">&#8592; Ürün sayfası</a></div></section>'
      '<nav class="kkonu">%s</nav>%s<div class="uretim">Uygulamanın yardım metinlerinden üretildi &middot; Son üretim: %s</div>'
      '</div></div>' % (e(u["ad"]), e(v), e(T["SayfaYardim/Content"]), u["sayfa"], "".join(konu), "".join(gov), Z) + SON)

for u in U:
    if u["slug"] in KILAVUZ: kilavuz(u, KILAVUZ[u["slug"]])

# Namaz Vakti 2.0 Yardim (hukum_1812b): YardimSayfasi.xaml.cs Kur() sirasi - yardim.json 'bolumler' (Turkce), Kaynakca (_sag_kaynakca: ilmihal
# kaynaklari icerik.db temel_bilgiler, serhli satir haric; bloklar resw), Hesaplama notlari (NotGovde + ilce cumlesi konum.db'den, sayi koda
# gomulmez), Surum (YardimSurumMetni, VERSION.txt). Uygulamaya ozgu canli satirlar (veri durumu, servis durumu) sitede yoktur. Eksik anahtar uretimi durdurur.
KILAVUZ_NV = {"namaz-vakti": MS/"03_USUL365_NamazVakti"}
NV_SERH = ("DOGRULANMADI", "DOĞRULANMADI", "TASLAK", "TEYIT EDILECEK", "TEYİT EDİLECEK", "DEGISTIRILECEK", "DEĞİŞTİRİLECEK",
           "SILINECEK", "SİLİNECEK", "SECILECEK", "SEÇİLECEK")   # NamazVakti.Cekirdek Icerik.Serh ile ayni

def nv_ro(yol):
    return sqlite3.connect("file:" + str(yol).replace("\\", "/") + "?mode=ro", uri=True)

def nv_ilmihal(kok):
    c = nv_ro(kok/"veri"/"icerik.db"); out = []
    for bas, ic, kay in c.execute("SELECT alt_baslik, icerik, kaynak FROM temel_bilgiler WHERE dil = 'tr' ORDER BY bolum, sira"):
        bas, ic, kay = (bas or "").strip(), (ic or "").strip(), (kay or "").strip()
        if not bas or not ic: continue
        if any(s in (bas + " " + ic + " " + kay).replace("i", "İ").upper() for s in NV_SERH): continue
        if kay and kay not in out: out.append(kay)
    c.close(); return out

def nv_ilce(T, kok):
    c = nv_ro(kok/"veri"/"konum.db")
    say = [n for _, n in c.execute("SELECT il.ad_tr, count(DISTINCT ilce.ad_tr) FROM ilce JOIN il ON il.id = ilce.il_id JOIN ulke u ON u.id = il.ulke_id "
                                   "WHERE ilce.gosterilebilir = 1 AND u.iso2 = 'TR' GROUP BY il.ad_tr")]
    c.close()
    ilceli = sum(1 for n in say if n > 1)
    return T["NotIlceTamam"].format(len(say), sum(say)) if ilceli == len(say) else T["NotIlceKismi"].format(len(say), ilceli, sum(say))

def kilavuz_nv(u, kok):
    v = surum(u["slug"], u.get("surum"))
    T = yardim_metni(kok, "NamazVakti")
    yj = json.loads((kok/"veri"/"yardim.json").read_text(encoding="utf-8"))
    bol = [(b["baslik"], [p.strip() for p in b["metin"].split("\n\n") if p.strip()]) for b in yj["bolumler"]]
    kay = [T["KaynakcaGiris"]]
    ilm = nv_ilmihal(kok)
    for a, sat in ([("Ilmihal", ilm)] if ilm else []) + [(a, T["Kaynak%sSatirlar" % a].split("|")) for a in ("Vakit", "Sehir", "Takvim", "Gunun", "Tarihte")]:
        kay += ["<b>" + e(T["Kaynak%sBaslik" % a]) + "</b>", T["Kaynak%sAciklama" % a]] + ["•  " + s for s in sat]
    kay += ["<b>" + e(T["KaynakcaDerleyen"]) + "</b>", T["KaynakcaSite"], T["KaynakcaTelif"]]
    bol += [(T["YardimKaynakca"], kay), (T["YardimNotlar"], [(T["NotGovde"] + " " + nv_ilce(T, kok)).strip()]),
            (T["YardimSurum"], T["YardimSurumMetni"].format(v).split("\n"))]
    konu, gov = [], []
    for i, (b, ps) in enumerate(bol):
        bid = "k%d" % (i + 1)
        konu.append('<a href="#%s">%s</a>' % (bid, e(b)))
        gov.append('<section class="kb" id="%s"><h2>%s</h2>%s</section>' % (bid, e(b), "".join("<p>%s</p>" % (p if p.startswith("<b>") else e(p)) for p in ps)))
    ozet = "%s kullanım kılavuzu: bölümler uygulamanın Yardım sayfasıyla aynı sırada, uygulamanın yardım metinlerinden." % u["ad"]
    yaz("uygulamalar/%s/yardim.html" % u["slug"], BAS % ("Kullanım kılavuzu — " + e(u["ad"]), e(ozet[:150])) + KLSTIL +
      '<div class="en"><div class="klv"><section class="hero"><div class="kucuk">%s &middot; v%s</div>'
      '<h1>Kullanım kılavuzu</h1><p>Konular uygulamanın %s sayfasıyla aynı sıradadır.</p>'
      '<div class="dbtnler"><a class="dbtn ikinci" href="%s">&#8592; Ürün sayfası</a></div></section>'
      '<nav class="kkonu">%s</nav>%s<div class="uretim">Uygulamanın yardım metinlerinden üretildi &middot; Son üretim: %s</div>'
      '</div></div>' % (e(u["ad"]), e(v), e(T["SayfaYardim/Content"]), u["sayfa"], "".join(konu), "".join(gov), Z) + SON)

for u in U:
    if u["slug"] in KILAVUZ_NV: kilavuz_nv(u, KILAVUZ_NV[u["slug"]])

# --- URUN SAYFALARI ---
for u in U:
    if not u["ozellikler"]: continue
    v = surum(u["slug"], u.get("surum"))
    oz = "".join('<div class="oz"><b>%s</b>%s</div>' % (e(o["b"]), ("<span>%s</span>" % e(o["a"])) if o.get("a") else "") for o in u["ozellikler"])
    _ac = {x["d"]: x["a"] for x in u.get("gorseller", [])}
    gor = "".join('<figure><img src="gorseller/%s" alt="%s"><figcaption>%s</figcaption></figure>'
                  % (g, e(u["ad"]), e(_ac.get(g, ""))) for g in [])
    cl = changelog(u["slug"])
    sur = "".join('<div class="surum"><div class="sbas">%s</div><ul>%s</ul></div>'
                  % (e(b), "".join("<li>%s</li>" % e(x) for x in ml)) for b, ml in cl)
    btn = []
    if u.get("storeId"):
        btn.append('<a class="dbtn" href="%s" target="_blank" rel="noopener">Microsoft Store&#39;da %s</a>'
                   % (store(u, "site_"+u["slug"]), "edinin" if u["fiyat"] != "Ücretsiz" else "ücretsiz indirin"))
    if u.get("oyunBag"):
        btn.append('<a class="dbtn ikinci" href="%s">Tarayıcıda oyna</a>' % u["oyunBag"])
    if (WEB/"uygulamalar"/u["slug"]/"yardim.html").exists():
        btn.append('<a class="dbtn ikinci" href="yardim.html">Kullanım kılavuzu</a>')
    yaz("uygulamalar/%s/index.html" % u["slug"], BAS % (e(u["ad"])+" — USUL365", e(u["kisa"][:150])) +
      '<div class="en"><section class="hero"><div class="kucuk">%s%s</div><h1>%s</h1><p>%s</p>'
      '<div class="dbtnler">%s</div></section>'
      '<section class="bolum"><h2>Ne sunuyor</h2><div class="izgara3">%s</div></section>%s%s</div>'
      % (e(u["etiket"]), (" &middot; v"+e(v)) if v else "", e(u["ad"]), e(u["kisa"]), "".join(btn), oz,
         ('<section class="bolum"><h2>Ekran görüntüleri</h2>%s</section>' % gor) if gor else "",
         ('<section class="bolum"><h2>Sürüm geçmişi</h2>%s<p class="aciklama" style="margin-top:14px">'
          '<a href="/guncellemeler.html">Tüm sürüm geçmişi &#8594;</a></p></section>' % sur) if sur else "")
      + SON)

# --- KURUMSAL ---
kutu = "".join('<div class="oz"><b>%s</b><span>%s</span></div>' % (e(i["b"]), e(i["a"])) for i in M["ilkeler"])
yaz("kurumsal.html", BAS % ("Kurumsal — USUL365", "USUL365 hakkında: yaklaşım, ilkeler, dağıtım ve destek.") +
 '<div class="en"><section class="hero"><div class="kucuk">Kurumsal</div>'
 '<h1>USUL365 hakkında</h1><p>%s</p></section>'
 '<section class="bolum"><h2>Ne yapıyoruz</h2>'
 '<p class="aciklama">Günlük kullanımda gerçekten ihtiyaç duyulan, tek bir işi düzgün yapan '
 'yazılımlar geliştiriyoruz. Az sayıda özelliğin eksiksiz çalışmasını, çok sayıda özelliğin '
 'yarım kalmasına tercih ediyoruz. Ürünler yayımlandıktan sonra bırakılmaz; tespit edilen '
 'kusurlar ve gelen geri bildirimler sonraki sürümlere girer.</p>'
 '<p class="aciklama">Doğruluk gerektiren veriler resmî kaynaklarıyla karşılaştırılarak doğrulanır. '
 'Örneğin hicrî takvim, Diyanet İşleri Başkanlığının yayımladığı resmî takvimden alınır; namaz '
 'vakitleri cihazda hesaplanır ve aynı kurumun yayımladığı vakitlerle karşılaştırılarak sınanır.</p>'
 '<p class="aciklama">Geliştirme hattımız yapay zekâ destekli çalışır: içerik üretimi, kaynak '
 'karşılaştırması ve denetim adımları bu hat üzerinde yürür. Bugün Windows üzerindeyiz; '
 'sırada Google Play ve Apple platformları var.</p></section>'
 '<section class="bolum"><h2>İlkelerimiz</h2><div class="izgara3">%s</div></section>'
 '<section class="bolum"><h2>Dağıtım ve destek</h2>'
 '<p class="aciklama">Masaüstü ürünleri Microsoft Store üzerinden dağıtılır; paketler Microsoft '
 'tarafından imzalanır ve sertifikasyondan geçer. Soru, hata bildirimi ve öneriler için '
 '<a href="mailto:%s">%s</a> adresine yazabilirsiniz.</p></section></div>'
 % (e(M["girisMetni"]), kutu, M["eposta"], M["eposta"]) + SON)

# --- GUNCELLEMELER ---
blok = []
for u in U:
    cl = changelog(u["slug"])
    if not cl: continue
    sur = "".join('<div class="surum"><div class="sbas">%s</div><ul>%s</ul></div>'
                  % (e(b), "".join("<li>%s</li>" % e(x) for x in ml)) for b, ml in cl)
    blok.append('<section class="bolum"><div class="ubas"><div class="uikon">'
                '<img src="/ikonlar/%s" alt=""></div><div><span class="uad">%s</span>'
                '<a class="ubag" href="%s">Ürün sayfası &#8594;</a></div></div>%s</section>'
                % (u["ikon"], e(u["ad"]), u["sayfa"], sur))
yaz("guncellemeler.html", BAS % ("Güncellemeler — USUL365", "USUL365 ürünlerinin sürüm geçmişi.") +
 '<div class="en"><section class="hero"><div class="kucuk">Güncellemeler</div>'
 '<h1>Her sürümde ne değişti</h1><p>Ürünler yayımlandıktan sonra geliştirilmeye devam eder. '
 'Bu sayfa ürünlerin kendi sürüm kayıtlarından otomatik üretilir.</p></section>%s'
 '<div class="uretim">Son üretim: %s</div></div>'
 % ("".join(blok) or "<p>Henüz sürüm kaydı yok.</p>", Z) + SON)

# --- YOL HARITASI ---
YH  = json.loads((WEB/"icerik/yol_haritasi.json").read_text(encoding="utf-8-sig"))
RNK = {d["kod"]: (d["etiket"], d["renk"]) for d in YH["durumlar"]}

def rozet(kod):
    et, rn = RNK.get(kod, (kod, "#8A8A8A"))
    return ('<span style="display:inline-block;margin-left:10px;padding:2px 10px;border-radius:999px;'
            'font-size:11px;font-weight:700;letter-spacing:.06em;color:#fff;vertical-align:2px;'
            'background:%s">%s</span>' % (rn, e(et.upper())))

def yhblok(x):
    ml = list(x.get("maddeler", []))
    if x.get("ilerleme"): ml.append("İlerleme: " + x["ilerleme"])
    return ('<div class="surum"><div class="sbas">%s%s</div>'
            '<ul><li><b>%s</b></li>%s</ul></div>'
            % (e(x["ad"]), rozet(x["durum"]), e(x["ozet"]),
               "".join("<li>%s</li>" % e(m) for m in ml)))

_o    = YH["ozet"].split(".", 1)
_yh1  = YH.get("h1") or _o[0]
_yhp  = ((_o[1].strip() + " ") if len(_o) > 1 else "") + YH.get("not", "")

yaz("yol-haritasi.html", BAS % ("Yol Haritası — USUL365", e(YH["ozet"][:150])) +
 '<div class="en"><section class="hero"><div class="kucuk">%s</div><h1>%s</h1><p>%s</p></section>'
 '<section class="bolum"><h2>Platformlar</h2>%s</section>'
 '<section class="bolum"><h2>Yolda olan ürünler</h2>%s</section>'
 '<div class="uretim">Son üretim: %s</div></div>'
 % (e(YH["baslik"]), e(_yh1), e(_yhp),
    "".join(yhblok(p) for p in YH["platformlar"]),
    "".join(yhblok(u) for u in YH["urunler"]), Z) + SON)

# --- KANAL YERLESIMI ---
KN = json.loads((WEB/"icerik/kanallar.json").read_text(encoding="utf-8-sig"))

KSTIL = ('<style>#kv{display:grid;grid-template-columns:250px minmax(0,1fr);align-items:stretch;width:100%}'
 '#ksol{flex:none;background:#fff;border-right:1px solid #EAE4D8;padding:18px 0;min-height:540px}'
 '#ksol .kb{font-size:11px;letter-spacing:.14em;color:#8A8A8A;padding:0 18px 10px}'
 '#ksol a{display:flex;align-items:center;gap:10px;padding:9px 18px;font-size:14px;color:#5f5f5a;'
 'text-decoration:none;border-left:3px solid transparent}'
 '#ksol a:hover{background:#FAF8F3}'
 '#ksol a.et{background:#09141E;color:#fff;border-left-color:#C9A227}'
 '#ksol .nk{width:7px;height:7px;border-radius:50%;margin-left:auto;flex:none}'
 '#ksol a .mi{width:16px;height:16px;flex:none;background:currentColor;-webkit-mask:var(--u) center/contain no-repeat;mask:var(--u) center/contain no-repeat;opacity:.85}'
 '#ksol a.et .mi{opacity:1}'
 '#ksag{padding:0 40px;flex:1;min-width:0;padding:22px 26px}'
 '#ksag .kliste{margin:10px 0 0;padding-left:18px;line-height:1.9;color:#5f5f5a;font-size:14px}'
 '@media(max-width:820px){#kv{display:block}#ksol{width:auto;min-height:0;border-right:0;'
 'border-bottom:1px solid #EAE4D8}#ksol a{border-left:0}}</style>')

def knokta(d):
    return ('<span class="nk" style="background:%s"></span>' % RNK[d][1]) if d in RNK else ""

def kikon(k):
    return ('<i class="mi" style="--u:url(/ikonlar/marka/%s)"></i>' % k["ikon"]) if k.get("ikon") else ""

def ksol(aktif):
    return ('<nav id="ksol"><div class="kb">KANALLAR</div>%s</nav>'
        % "".join('<a href="%s"%s>%s%s%s</a>' % (k["yol"], ' class="et"' if k["id"]==aktif else "",
                  kikon(k), e(k["ad"]), knokta(k.get("durum"))) for k in KN["kanallar"]))

PARILTI = "#2D80CE"
ZEMIN = "#09141E"
UST = {"ev": ('<div id="kbant" style="background:%s"><div style="max-width:none;'
  'margin:0 auto;padding:24px 40px;display:flex;align-items:center;gap:26px;flex-wrap:nowrap">'
  '<div style="flex:1 1 auto;min-width:0">'
    '<div style="font-size:29px;line-height:1.3;color:' + PARILTI + '">%s</div></div>'
  '<img src="/gorseller/usul365_mark_parlak.png" alt="USUL365" '
  'style="width:320px;max-width:100%%;height:auto;display:block;flex:0 0 auto">'
  '</div></div>') % (ZEMIN, e(M["slogan"]))}

def ksar(aktif, ic, bas):
    return BAS % (bas, e(M["girisMetni"][:150])) + KSTIL + \
           (UST.get(aktif, "") + '<div id="kv">%s<div id="ksag">%s</div></div>' % (ksol(aktif), ic)) + SON

def ksayfa(k):
    t  = k.get("urunTur")
    ur = ("".join(kart(u) for u in uyg + oyunS) if t == "hepsi" else
          "".join(kart(u, True) for u in oyunT) if t == "tarayici" else "")
    ic = ('<section class="hero"><div class="kucuk">%s%s</div><h1>%s</h1><p>%s</p></section>'
          % (e(k["ad"]), (" " + rozet(k["durum"])) if k.get("durum") else "",
             e(k["baslik"]), e(k["giris"])))
    if k.get("maddeler"):
        ic += ('<section class="bolum"><h2>Durum</h2><ul class="kliste">%s</ul></section>'
               % "".join("<li>%s</li>" % e(x) for x in k["maddeler"]))
    if ur:
        ic += bolum("urunler", "Ürünler", "", ur)
    if k.get("bag"):
        ic += ('<section class="bolum"><a class="dbtn" href="%s" target="_blank" rel="noopener">%s</a></section>'
               % (k["bag"], e(k["bagMetni"])))
    return ic

for k in KN["kanallar"]:
    if k["id"] == "ev": continue
    yaz("kanallar/%s.html" % k["id"], ksar(k["id"], ksayfa(k), e(k["ad"]) + " — USUL365"))

_ev = ('<section class="hero"><div class="kucuk">%s</div><h1>%s</h1><p>%s</p></section>'
       '<section class="ilkeler">%s</section>%s'
       % (e(M["ustetiket"]), e(M["baslik"]), e(M["girisMetni"]), ilke,
          bolum("uygulamalar", "Ürünler",
                "Microsoft Store üzerinden dağıtılan uygulamalar ve oyunlar.",
                "".join(kart(u) for u in uyg + oyunS))))
yaz("index.html", ksar("ev", _ev, e(M["ad"]) + " — " + e(M["baslik"])))

print("\nTAMAM -", Z)
