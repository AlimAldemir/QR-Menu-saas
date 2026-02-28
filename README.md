# 📱 QR Menü SaaS

Restoranlar için **QR kod tabanlı dijital menü ve sipariş yönetim sistemi**. Müşteriler masadaki QR kodu okutarak menüyü görüntüleyebilir, sepete ürün ekleyebilir ve sipariş verebilir. İşletme sahipleri ise kendi panellerinden menü, masa ve siparişlerini yönetebilir.

---

## ✨ Özellikler

### 🧑‍🍳 İşletme Paneli (Business Admin)
- **Dashboard** — Günlük/toplam sipariş istatistikleri ve genel bakış
- **Kategori Yönetimi** — Kategori oluşturma, düzenleme, silme ve görsel ekleme
- **Ürün Yönetimi** — Ürün ekleme, fiyat belirleme, görsel yükleme ve stok durumu
- **Masa Yönetimi** — Masa oluşturma ve her masa için otomatik QR kod üretimi
- **Sipariş Takibi** — Gelen siparişleri görüntüleme ve durum güncelleme (Bekliyor → Hazırlanıyor → Hazır → Teslim Edildi)

### 👤 Müşteri Tarafı
- **QR ile Menü Erişimi** — Masadaki QR kodu okutarak dijital menüyü görüntüleme
- **Kategori Bazlı Menü** — Kategorilere ayrılmış, görsel destekli menü
- **Sepet Sistemi** — Ürünleri sepete ekleme, adet güncelleme ve sipariş notu ekleme
- **Sipariş Verme** — Sepetteki ürünleri tek tıkla sipariş olarak gönderme

### 🛡️ Super Admin
- **İşletme Oluşturma** — Yeni restoran ve işletme sahibi hesabı oluşturma
- **Genel Dashboard** — Tüm restoranları ve kullanıcıları izleme

---

## 🛠️ Teknolojiler

| Teknoloji | Versiyon | Açıklama |
|-----------|----------|----------|
| **Python** | 3.x | Ana programlama dili |
| **Django** | 4.2 | Web framework |
| **SQLite** | — | Veritabanı (geliştirme ortamı) |
| **Pillow** | ≥10.0 | Görsel işleme |
| **qrcode** | ≥7.4 | QR kod oluşturma |

---

## 📁 Proje Yapısı

```
QR kod/
├── manage.py                  # Django yönetim komutu
├── requirements.txt           # Python bağımlılıkları
├── db.sqlite3                 # SQLite veritabanı
├── qr_menu_saas/              # Django proje ayarları
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── restaurants/               # Ana uygulama
│   ├── models.py              # Veritabanı modelleri
│   ├── views.py               # Müşteri tarafı görünümleri
│   ├── business_views.py      # İşletme paneli görünümleri
│   ├── urls.py                # Müşteri URL yönlendirmeleri
│   ├── business_urls.py       # İşletme paneli URL'leri
│   ├── admin.py               # Django admin yapılandırması
│   ├── decorators.py          # Yetkilendirme dekoratörleri
│   ├── signals.py             # Django sinyalleri
│   ├── utils.py               # Yardımcı fonksiyonlar (QR üretimi)
│   └── templates/
│       ├── restaurants/       # Müşteri şablonları
│       └── business/          # İşletme paneli şablonları
├── media/                     # Yüklenen dosyalar
│   ├── products/              # Ürün görselleri
│   ├── qr_codes/              # QR kod görselleri
│   └── table_qr_codes/        # Masa QR kodları
└── static/                    # Statik dosyalar (CSS, JS)
```

---

## 🗄️ Veritabanı Modelleri

```mermaid
erDiagram
    User ||--o| UserProfile : has
    User ||--o| Restaurant : owns
    Restaurant ||--o{ Category : has
    Restaurant ||--o{ Table : has
    Restaurant ||--o{ Order : receives
    Category ||--o{ Product : contains
    Table ||--o{ Order : linked
    Order ||--o{ OrderItem : contains
    Product ||--o{ OrderItem : referenced
```

| Model | Açıklama |
|-------|----------|
| `UserProfile` | Kullanıcı tipi (SuperAdmin / Business / Customer) |
| `Restaurant` | Restoran bilgileri ve slug tabanlı URL |
| `Category` | Menü kategorileri (sıralama ve görsel destekli) |
| `Product` | Ürün bilgileri, fiyat, görsel ve stok durumu |
| `Table` | Masa numaraları ve otomatik QR kodları |
| `Order` | Sipariş bilgileri ve durum takibi |
| `OrderItem` | Sipariş kalemleri (ürün, adet, birim fiyat) |

---

## 🚀 Kurulum

### 1. Depoyu Klonlayın

```bash
git clone <repo-url>
cd QR-kod
```

### 2. Virtual Environment Oluşturun

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 4. Veritabanını Oluşturun

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Super Admin Oluşturun

```bash
python manage.py createsuperuser
```

### 6. Sunucuyu Başlatın

```bash
python manage.py runserver
```

Uygulama **http://127.0.0.1:8000** adresinde çalışacaktır.

---

## 🔗 URL Yapısı

### Müşteri Tarafı
| URL | Açıklama |
|-----|----------|
| `/menu/<slug>/` | Restoran menüsü (ana sayfa) |
| `/menu/<slug>/table/<no>/` | Masa bazlı menü (QR ile erişim) |
| `/menu/<slug>/category/<slug>/` | Kategori detay sayfası |
| `/cart/` | Sepet sayfası |
| `/order/success/<no>/` | Sipariş onay sayfası |

### İşletme Paneli (`/business/`)
| URL | Açıklama |
|-----|----------|
| `/business/` | Dashboard |
| `/business/categories/` | Kategori yönetimi |
| `/business/products/` | Ürün yönetimi |
| `/business/tables/` | Masa ve QR kod yönetimi |
| `/business/orders/` | Sipariş listesi ve takibi |

### Super Admin
| URL | Açıklama |
|-----|----------|
| `/superadmin/` | Super Admin dashboard |
| `/superadmin/create-business/` | Yeni işletme oluşturma |

---

## 📋 Kullanım Akışı

```
1. Super Admin yeni bir restoran ve işletme sahibi oluşturur
2. İşletme sahibi paneline giriş yapar
3. Kategoriler ve ürünler eklenir
4. Masalar oluşturulur → her masa için QR kod otomatik üretilir
5. QR kodlar yazdırılıp masalara yerleştirilir
6. Müşteri QR kodu okutarak menüyü görüntüler
7. Ürünleri sepete ekler ve sipariş verir
8. İşletme sahibi siparişi görür ve durumunu günceller
```

---

## 📄 Lisans

Bu proje eğitim ve kişisel kullanım amaçlıdır.
