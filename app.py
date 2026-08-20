# -*- coding: utf-8 -*-
"""
Maarif Soru Bankası — Herkese Açık Öğrenci Sitesi
------------------------------------------------------
Bu SALT OKUNUR, herkese açık bir Flask sitesidir. Hiçbir soru/ders
ÜRETMEZ, hiçbir dosya YÜKLEMEZ, Gemini API anahtarı burada YOKTUR.
Yalnızca Supabase'deki "yayinlanan_sorular" ve "yayinlanan_dersler"
tablolarını, salt-okunur (anon) bir anahtarla OKUR ve gösterir.

İçerik, ayrı ve ÖZEL bir üretim aracından (maarif_agent) "🌐 Herkese Aç"
butonuyla buraya gönderilir — bu site kendi başına hiçbir yazma işlemi
yapmaz.

Çalıştırma (yerel test):
    export SUPABASE_URL="..."
    export SUPABASE_ANON_KEY="..."
    python app.py
    # -> http://localhost:5050

Üretimde (Render vb.): gunicorn app:app
"""

import os

from dotenv import load_dotenv
from flask import Flask, render_template, request

load_dotenv()

app = Flask(__name__)

SAYFA_BASINA = 12
_client = None


def get_client():
    global _client
    if _client is None:
        from supabase import create_client
        url = os.environ.get("SUPABASE_URL")
        anahtar = os.environ.get("SUPABASE_ANON_KEY")
        if not url or not anahtar:
            raise RuntimeError(
                "SUPABASE_URL ve/veya SUPABASE_ANON_KEY tanımlı değil. "
                "Bu, herkese açık sitenin OKUMA için kullandığı salt-okunur "
                "anahtardır (özel araçtaki 'service_role' anahtarıyla KARIŞTIRMAYIN)."
            )
        _client = create_client(url, anahtar)
    return _client


def _distinct_degerler(tablo: str, alan: str):
    """Basit bir DISTINCT: tüm satırların ilgili alanını çekip Python'da
    tekilleştirir (bu ölçekte performans sorunu yaratmaz)."""
    try:
        sonuc = get_client().table(tablo).select(alan).execute()
        degerler = sorted({r[alan] for r in (sonuc.data or []) if r.get(alan)})
        return degerler
    except Exception:
        return []


@app.route("/saglik")
def saglik():
    return {"durum": "ayakta"}


@app.route("/")
def anasayfa():
    q = request.args.get("q", "").strip()
    secili_ders = request.args.get("ders", "").strip()
    secili_sinif = request.args.get("sinif", "").strip()
    try:
        sayfa = max(1, int(request.args.get("sayfa", 1)))
    except ValueError:
        sayfa = 1

    sorular, devami_var = [], False
    try:
        sorgu = get_client().table("yayinlanan_sorular").select("*").order("tarih", desc=True)
        if secili_ders:
            sorgu = sorgu.eq("ders", secili_ders)
        if secili_sinif:
            sorgu = sorgu.eq("sinif", secili_sinif)
        if q:
            guvenli_q = q.replace(",", " ").replace("%", " ")
            sorgu = sorgu.or_(f"soru_koku.ilike.%{guvenli_q}%,tema.ilike.%{guvenli_q}%,senaryo.ilike.%{guvenli_q}%")

        baslangic = (sayfa - 1) * SAYFA_BASINA
        bitis = baslangic + SAYFA_BASINA  # bir fazlasını çek, "sonraki sayfa var mı" kontrolü için
        sonuc = sorgu.range(baslangic, bitis).execute()
        tum_satirlar = sonuc.data or []
        devami_var = len(tum_satirlar) > SAYFA_BASINA
        sorular = tum_satirlar[:SAYFA_BASINA]
    except Exception as e:
        sorular, devami_var = [], False
        print(f"[uyari] Supabase sorgu hatası: {e}")

    return render_template(
        "anasayfa.html",
        sorular=sorular, q=q, secili_ders=secili_ders, secili_sinif=secili_sinif,
        sayfa=sayfa, devami_var=devami_var,
        dersler=_distinct_degerler("yayinlanan_sorular", "ders"),
        siniflar=_distinct_degerler("yayinlanan_sorular", "sinif"),
    )


@app.route("/soru/<id>")
def soru_detay(id):
    try:
        sonuc = get_client().table("yayinlanan_sorular").select("*").eq("id", id).limit(1).execute()
        satirlar = sonuc.data or []
    except Exception:
        satirlar = []
    if not satirlar:
        return render_template("anasayfa.html", sorular=[], devami_var=False, sayfa=1,
                                dersler=[], siniflar=[]), 404

    soru = satirlar[0]
    secenekler = [
        ("A", soru.get("secenek_a")), ("B", soru.get("secenek_b")),
        ("C", soru.get("secenek_c")), ("D", soru.get("secenek_d")), ("E", soru.get("secenek_e")),
    ]
    return render_template("soru_detay.html", soru=soru, secenekler=secenekler)


@app.route("/dersler")
def dersler_listesi():
    q = request.args.get("q", "").strip()
    secili_ders = request.args.get("ders", "").strip()

    liste = []
    try:
        sorgu = get_client().table("yayinlanan_dersler").select(
            "id, ders, sinif, tema, sahne_sayisi"
        ).order("tarih", desc=True)
        if secili_ders:
            sorgu = sorgu.eq("ders", secili_ders)
        if q:
            guvenli_q = q.replace(",", " ").replace("%", " ")
            sorgu = sorgu.ilike("tema", f"%{guvenli_q}%")
        sonuc = sorgu.limit(60).execute()
        liste = sonuc.data or []
    except Exception as e:
        print(f"[uyari] Supabase sorgu hatası: {e}")

    return render_template(
        "dersler.html", dersler_listesi=liste, q=q, secili_ders=secili_ders,
        dersler=_distinct_degerler("yayinlanan_dersler", "ders"),
    )


@app.route("/ders/<id>")
def ders_detay(id):
    import json as _json
    try:
        sonuc = get_client().table("yayinlanan_dersler").select("*").eq("id", id).limit(1).execute()
        satirlar = sonuc.data or []
    except Exception:
        satirlar = []
    if not satirlar:
        return render_template("dersler.html", dersler_listesi=[], dersler=[]), 404

    kayit = satirlar[0]
    try:
        icerik = _json.loads(kayit.get("icerik_json") or "{}")
    except Exception:
        icerik = {}

    final_soru = icerik.get("final_pekitirici_soru") or {}
    final_secenekler = [
        ("A", final_soru.get("secenekler", {}).get("A")),
        ("B", final_soru.get("secenekler", {}).get("B")),
        ("C", final_soru.get("secenekler", {}).get("C")),
        ("D", final_soru.get("secenekler", {}).get("D")),
        ("E", final_soru.get("secenekler", {}).get("E")),
    ]

    return render_template(
        "ders_detay.html",
        ders_bilgisi=icerik.get("ders_bilgisi", {}),
        ogrenme_akisi=icerik.get("ogrenme_akisi", []),
        final_soru=final_soru if final_soru else None,
        final_secenekler=final_secenekler,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port, debug=False)
