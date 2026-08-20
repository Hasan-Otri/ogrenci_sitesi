-- Maarif Soru Bankası — Supabase Tablo Kurulumu
-- ------------------------------------------------
-- Bu script'i Supabase projenizde "SQL Editor" sekmesinden ÇALIŞTIRIN
-- (tek seferlik kurulum). Kopyala-yapıştır yeterlidir.

create table if not exists public.yayinlanan_sorular (
  id text primary key,
  tarih timestamptz default now(),
  ders text, sinif text, tema text, zorluk text,
  senaryo text,
  gorsel_tipi text, gorsel_kodu text,
  soru_koku text,
  secenek_a text, secenek_b text, secenek_c text, secenek_d text, secenek_e text,
  dogru_cevap text, cozum_analizi text,
  olculen_beceri text, icsellestirilen_deger text
);

create table if not exists public.yayinlanan_dersler (
  id text primary key,
  tarih timestamptz default now(),
  ders text, sinif text, tema text, sahne_sayisi integer,
  icerik_json text
);

-- Satır Düzeyi Güvenlik (RLS): herkes OKUYABİLİR, hiç kimse (anon anahtarla)
-- YAZAMAZ/SİLEMEZ. Yazma işlemleri yalnızca özel araçtaki "service_role"
-- anahtarıyla yapılır — o anahtar RLS'yi otomatik atlar.
alter table public.yayinlanan_sorular enable row level security;
alter table public.yayinlanan_dersler enable row level security;

create policy "Herkese acik okuma - sorular"
  on public.yayinlanan_sorular for select
  using (true);

create policy "Herkese acik okuma - dersler"
  on public.yayinlanan_dersler for select
  using (true);

-- Aramayı hızlandırmak için basit indeksler (opsiyonel ama önerilir)
create index if not exists idx_sorular_ders_sinif on public.yayinlanan_sorular (ders, sinif);
create index if not exists idx_dersler_ders_sinif on public.yayinlanan_dersler (ders, sinif);
