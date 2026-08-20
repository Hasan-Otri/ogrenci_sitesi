# Maarif Soru Bankası — Herkese Açık Öğrenci Sitesi

Bu, **herkese açık, salt-okunur** bir web sitesidir. Google'da bulunabilir,
üye olmadan/dosya indirmeden herkesin erişebileceği bir soru bankası ve
ders anlatımları sitesi.

**Bu proje ÜRETİM YAPMAZ.** Soru/ders üretimi, ayrı ve ÖZEL bir araçta
(`maarif_agent/`) yapılır; siz orada bir soruyu/dersi beğendiğinizde
**"🌐 Herkese Aç"** butonuna basarsınız, o zaman burada görünür. Bu site
Gemini API anahtarınızı hiç görmez, hiçbir yazma/silme/yükleme işlemi
yapmaz — sadece Supabase'deki yayınlanmış içeriği gösterir.

```
maarif_agent (özel, sizin bilgisayarınızda)
        │  "🌐 Herkese Aç" butonu
        ▼
   Supabase (ortak, ücretsiz veritabanı)
        │  salt-okunur okuma
        ▼
ogrenci_sitesi (bu proje — Render'da 7/24 yayında, herkese açık)
```

## Kurulum — Adım Adım

### 1) Supabase projesi oluşturun (veritabanı)

1. https://supabase.com adresinde ücretsiz hesap açın.
2. "New Project" ile yeni bir proje oluşturun (bir veritabanı şifresi
   belirlemeniz istenir — bir yere not edin, kurulum ~2 dakika sürer).
3. Sol menüden **"SQL Editor"**'ü açın, bu klasördeki `supabase_semasi.sql`
   dosyasının TAMAMINI kopyalayıp yapıştırın, **"Run"**'a basın. Bu, iki
   tabloyu ve "herkes okuyabilir ama yazamaz" güvenlik kuralını kurar.
4. Sol menüden **"Project Settings" → "API"**'ye gidin, şu ikisini not edin:
   - **Project URL**
   - **anon public** anahtarı (bu, herkese açık sitede kullanılacak —
     "select" dışında hiçbir şeye izni olmadığı için paylaşılması güvenlidir)
   - **service_role** anahtarını da not edin ama bunu SADECE özel
     `maarif_agent` aracının `.env` dosyasına yazacaksınız, ASLA bu
     herkese açık projeye değil.

### 2) Özel aracınızı (maarif_agent) Supabase'e bağlayın

`maarif_agent` klasöründeki `.env` dosyanıza şunları ekleyin:
```
SUPABASE_URL=<1. adımdaki Project URL>
SUPABASE_SERVICE_ROLE_KEY=<1. adımdaki service_role anahtarı>
```
`pip install -r requirements.txt` ile `supabase` kütüphanesini kurup
`baslat.bat`'ı yeniden başlatın. Artık Soru Üretici ve Geçmiş
sekmelerindeki kartlarda **"🌐 Herkese Aç"** butonu çalışır hale gelir.
Birkaç soruyu/dersi yayınlayın ki site boş görünmesin.

### 3) Bu siteyi (ogrenci_sitesi) yerel olarak deneyin (opsiyonel)

```bash
cd ogrenci_sitesi
pip install -r requirements.txt
cp .env.example .env
# .env dosyasına SUPABASE_URL ve SUPABASE_ANON_KEY (anon anahtar!) yazın
python app.py
# http://localhost:5050
```

### 4) Render'a yayınlayın (herkese açık, 7/24)

1. Bu `ogrenci_sitesi` klasörünü bir GitHub deposuna yükleyin (GitHub
   Desktop veya `git` ile — GitHub hesabınız yoksa ücretsiz açabilirsiniz).
2. https://render.com adresinde ücretsiz hesap açın (GitHub ile giriş
   yapabilirsiniz).
3. **"New +" → "Web Service"** → GitHub deponuzu seçin.
4. Ayarlar:
   - **Root Directory**: `ogrenci_sitesi` (eğer bu klasörü daha büyük bir
     repo içine koyduysanız; tek başına bir repoysa boş bırakın)
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free
5. **"Environment"** sekmesinden şu iki değişkeni ekleyin:
   ```
   SUPABASE_URL = <Project URL>
   SUPABASE_ANON_KEY = <anon public anahtarı>
   ```
6. **"Create Web Service"**'e basın. Birkaç dakika içinde
   `https://maarif-soru-bankasi-xxxx.onrender.com` gibi bir adres alırsınız
   — bu adres artık herkese açık, Google'da zamanla indekslenir, kimse
   dosya indirmeden erişebilir.

**Not (ücretsiz plan):** Render'ın ücretsiz planı, 15 dakika trafik
almazsa siteyi "uyutur"; bir sonraki ziyaretçi siteyi ilk açtığında
~30-50 saniye "uyanma" süresi olabilir. Bu, ücretsiz kalmak istiyorsanız
kabul edilebilir bir sınırlamadır; sorun olursa Render'ın ücretli
"Starter" planına geçip bu gecikmeyi kaldırabilirsiniz.

### 5) Kendi alan adınızı bağlamak isterseniz (opsiyonel)

Render'da **Settings → Custom Domain** kısmından kendi alan adınızı
(varsa) bağlayabilirsiniz. Yoksa `onrender.com` alt alan adı gayet
kullanılabilir ve ücretsizdir.

## İçerik
- `app.py` — salt-okunur Flask uygulaması (4 sayfa: anasayfa/arama,
  soru detay, ders listesi, ders detay).
- `templates/` — sayfa şablonları (Jinja2), sıcak/aydınlık, herkese açık
  bir eğitim sitesi tasarımı (özel araçtaki koyu "tahta" temasından
  bilinçli olarak farklı — bu halka açık bir yüz).
- `supabase_semasi.sql` — bir kez çalıştırılacak tablo/güvenlik kurulumu.
- `render.yaml` — Render "Blueprint" ile otomatik kurulum isteyenler için
  (opsiyonel, manuel kurulum da tamamen geçerlidir).

## Güvenlik notu
Bu proje sadece `anon` (public, salt-okunur) Supabase anahtarını kullanır.
Row Level Security politikaları sayesinde bu anahtarla veri EKLENEMEZ,
SİLİNEMEZ, DEĞİŞTİRİLEMEZ — yalnızca `select` (okuma) izni vardır. Yani
anahtar tarayıcı/sunucu loglarında görünse bile veritabanınız güvendedir.
Yazma yetkisi olan `service_role` anahtarı yalnızca sizin bilgisayarınızdaki
özel `maarif_agent` aracının `.env` dosyasında bulunur ve hiçbir zaman bu
herkese açık projeye eklenmemelidir.
