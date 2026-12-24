#!/usr/bin/env python3
"""Küçük blog üreticisi.

  python3 blog.py yeni "Yazının başlığı"   yeni taslak yazı açar
  python3 blog.py onizle                   http://localhost:4321 (taslaklar dahil)
  python3 blog.py derle                    yayın sürümünü cikti/ klasörüne yazar
"""
import re
import shutil
import sys
import tomllib
from datetime import date, datetime, timezone
from email.utils import format_datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader

KOK = Path(__file__).resolve().parent
YAZILAR = KOK / "icerik" / "yazilar"
CIKTI = KOK / "cikti"
PORT = 4321
AYLAR = ("Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık").split()


def slug_yap(metin):
    metin = metin.replace("I", "ı").replace("İ", "i").lower()
    metin = metin.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    return re.sub(r"[^a-z0-9]+", "-", metin).strip("-")


def tarih_yaz(t, yil=True):
    return f"{t.day} {AYLAR[t.month - 1]}" + (f" {t.year}" if yil else "")


def oku(dosya):
    """Dosyanın başındaki --- arasındaki bilgileri ve Markdown gövdesini ayırır."""
    parcalar = re.match(r"---\s*\n(.*?)\n---\s*\n?(.*)", dosya.read_text("utf-8"), re.S)
    if not parcalar:
        sys.exit(f"HATA: {dosya.name} '---' ile başlayan bilgi bölümü içermiyor.")
    bilgi = {}
    for satir in parcalar[1].splitlines():
        if ":" in satir:
            anahtar, deger = satir.split(":", 1)
            bilgi[anahtar.strip()] = deger.strip().strip('"')
    if not bilgi.get("baslik"):
        sys.exit(f"HATA: {dosya.name} içinde 'baslik' yok.")
    govde = parcalar[2]
    bilgi["taslak"] = bilgi.get("taslak", "hayir").lower() in ("evet", "true")
    bilgi["html"] = markdown.markdown(govde, extensions=["extra", "sane_lists", "smarty"])
    bilgi["html"] = bilgi["html"].replace("<table>", '<div class="tablo"><table>').replace("</table>", "</table></div>")
    bilgi["dakika"] = max(1, round(len(govde.split()) / 200))
    return bilgi


def yazilari_oku(taslaklar):
    yazilar = []
    for dosya in YAZILAR.glob("*.md"):
        y = oku(dosya)
        if y["taslak"] and not taslaklar:
            continue
        try:
            y["tarih"] = date.fromisoformat(y.get("tarih", ""))
        except ValueError:
            sys.exit(f"HATA: {dosya.name} tarihi YYYY-AA-GG biçiminde olmalı.")
        y["slug"] = slug_yap(re.sub(r"^\d{4}-\d\d-\d\d-", "", dosya.stem))
        y["yol"] = f"/yazilar/{y['slug']}/"
        yazilar.append(y)
    return sorted(yazilar, key=lambda y: (y["tarih"], y["slug"]), reverse=True)


def derle(taslaklar=False):
    ayar = tomllib.loads((KOK / "ayarlar.toml").read_text("utf-8"))
    ayar["adres"] = ayar["adres"].rstrip("/")
    if not taslaklar:
        for b in ayar["baglantilar"]:
            if not b["url"]:
                print(f"UYARI: {b['ad']} adresi boş, sitede görünmeyecek (ayarlar.toml).")
        ayar["baglantilar"] = [b for b in ayar["baglantilar"] if b["url"]]

    yazilar = yazilari_oku(taslaklar)
    hakkimda = oku(KOK / "icerik" / "hakkimda.md")
    if hakkimda["taslak"] and not taslaklar:
        print("UYARI: Hakkımda sayfası taslak, yayınlanmayacak.")
        hakkimda = None

    ortam = Environment(loader=FileSystemLoader(KOK / "sablonlar"), autoescape=True,
                        trim_blocks=True, lstrip_blocks=True)
    ortam.filters["tarih"] = tarih_yaz
    ortam.filters["rss_tarih"] = lambda t: format_datetime(
        datetime(t.year, t.month, t.day, tzinfo=timezone.utc))
    ortam.globals.update(site=ayar, hakkimda=hakkimda, yazilar=yazilar, yil=date.today().year)

    shutil.rmtree(CIKTI, ignore_errors=True)
    shutil.copytree(KOK / "statik", CIKTI)

    def sayfa(sablon, yol, **veri):
        hedef = CIKTI / yol.lstrip("/")
        if yol.endswith("/"):
            hedef /= "index.html"
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(ortam.get_template(sablon).render(yol=yol, **veri), "utf-8")

    sayfa("ana.html", "/")
    sayfa("yazilar.html", "/yazilar/", baslik="Yazılar")
    sayfa("404.html", "/404.html", baslik="Sayfa bulunamadı")
    if hakkimda:
        sayfa("hakkimda.html", "/hakkimda/", baslik=hakkimda["baslik"])
    for i, y in enumerate(yazilar):
        sayfa("yazi.html", y["yol"], baslik=y["baslik"], yazi=y,
              yeni=yazilar[i - 1] if i else None,
              eski=yazilar[i + 1] if i + 1 < len(yazilar) else None)
    sayfa("rss.xml", "/rss.xml")
    sayfa("sitemap.xml", "/sitemap.xml")
    (CIKTI / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ayar['adres']}/sitemap.xml\n")
    return len(yazilar)


class Onizleme(SimpleHTTPRequestHandler):
    def do_GET(self):
        yol = self.path.split("?")[0]
        if yol.endswith("/"):  # her sayfa açılışında yeniden derle
            try:
                derle(taslaklar=True)
            except SystemExit as hata:
                self.send_response(500)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(str(hata).encode())
                return
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def yeni(baslik):
    bugun = date.today().isoformat()
    dosya = YAZILAR / f"{bugun}-{slug_yap(baslik)}.md"
    if dosya.exists():
        sys.exit(f"Bu yazı zaten var: {dosya}")
    dosya.write_text(f"---\nbaslik: {baslik}\ntarih: {bugun}\nozet: \ntaslak: evet\n---\n\n", "utf-8")
    print(f"Oluşturuldu: {dosya.relative_to(KOK)}")


if __name__ == "__main__":
    komut = sys.argv[1:]
    if komut == ["derle"]:
        print(f"Tamam: {derle()} yazı cikti/ klasörüne derlendi.")
    elif komut == ["onizle"]:
        derle(taslaklar=True)
        print(f"Önizleme: http://localhost:{PORT}  (durdurmak için Ctrl+C)", flush=True)
        ThreadingHTTPServer(("127.0.0.1", PORT), partial(Onizleme, directory=str(CIKTI))).serve_forever()
    elif len(komut) == 2 and komut[0] == "yeni":
        yeni(komut[1])
    else:
        sys.exit(__doc__)
