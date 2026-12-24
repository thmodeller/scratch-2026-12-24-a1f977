# hasancanturunc.com

- Kişisel bilgiler, bölümler ve bağlantılar: `ayarlar.toml`
- Hakkımda (About) sayfası: `icerik/hakkimda.md`
- Yazılar: `icerik/yazilar/`

## Yeni yazı

`icerik/yazilar/` içinde `2027-01-15-post-title.md` gibi bir dosya açın:

    ---
    baslik: Post title
    kategori: energy
    tarih: 2027-01-15
    ozet: One sentence shown under the title.
    taslak: hayir
    ---

    Text goes here.

`kategori` şunlardan biri olmalı: `energy`, `politics`, `culture`.
`taslak: evet` olan sayfalar sitede çıkmaz ama herkese açık GitHub deposunda okunabilir.
Görselleri `statik/gorseller/` klasörüne koyup `![Description](/gorseller/file.jpg)` diye çağırın.

## Bilgisayarda çalıştırma

    pip install -r gereksinimler.txt              # yalnızca ilk sefer
    python3 blog.py yeni energy "Post title"      # yeni taslak
    python3 blog.py onizle                        # http://localhost:4321
    python3 blog.py derle                         # yayın sürümü: cikti/

## Yayın

`main` dalına giden her değişiklik GitHub Actions ile kendiliğinden yayınlanır.
