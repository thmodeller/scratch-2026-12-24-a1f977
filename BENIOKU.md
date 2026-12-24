# hasancanturunc.com

- Kişisel bilgiler ve profil bağlantıları: `ayarlar.toml`
- Hakkımda yazısı: `icerik/hakkimda.md`
- Yazılar: `icerik/yazilar/`

## Komutlar

    pip install -r gereksinimler.txt         # yalnızca ilk sefer
    python3 blog.py yeni "Yazının başlığı"   # yeni taslak
    python3 blog.py onizle                   # http://localhost:4321
    python3 blog.py derle                    # yayın sürümü: cikti/

`taslak: evet` olan sayfalar yalnızca önizlemede görünür. Yayınlamak için `taslak: hayir` yapın.

## Yayına alma (GitHub Pages)

1. hasancanturunc.com alan adını bir kayıt firmasından alın.
2. Bu klasörü GitHub'da `thmodeller.github.io` adlı herkese açık bir depoya, `main` dalına gönderin.
3. Depoda Settings > Pages > Source: **GitHub Actions** seçin.
4. Aynı sayfada Custom domain alanına `hasancanturunc.com` yazın ve GitHub'ın gösterdiği DNS kayıtlarını alan adı firmanızda girin.

Sonrasında `main` dalına giden her değişiklik kendiliğinden yayınlanır.
