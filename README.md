# Dashboard Keputusan Investasi & Swing Trading (Gradio)

Proyek UAS **Lab Teknologi Keuangan** — Departemen Manajemen, FEB Universitas Diponegoro, 2026
**Zaki Muhammad Rizkie** · NIM 12010223140016

Dashboard keuangan interaktif berbasis **Gradio** untuk 26 aset (saham IDX, indeks & komoditas, kripto, saham AS, forex):
model risiko volatilitas (Logistic Regression, KNN, Random Forest), sinyal swing LONG/SHORT, rencana trade berbasis ATR,
backtest, skor gabungan + sentimen berita, kondisi makro, dan analisis portofolio — dalam 10 tab.

> ⚠️ Proyek akademik, bukan saran investasi.

## Demo
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Jekimerrr/dashboard-keuangan-gradio/blob/main/Dashboard_Investment_Price_Tracker.ipynb)

Buka notebook di Colab → **Runtime → Run all** (±5 menit). Tautan publik `*.gradio.live` muncul di sel terakhir.

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
python app.py          # http://127.0.0.1:7860
```
`app.py` menjalankan sel kode dari notebook, jadi hanya ada satu sumber kode. Untuk **Hugging Face Spaces**, buat Space (SDK Gradio) lalu unggah `app.py`, `requirements.txt`, dan notebook.

Data diunduh otomatis dari Yahoo Finance (yfinance) dan Google News RSS, sehingga butuh koneksi internet.

## Validasi perhitungan
```bash
python ekstrak_fungsi_notebook.py Dashboard_Investment_Price_Tracker.ipynb fungsi_nb.py
python validasi_perhitungan.py
```
Fungsi asli notebook (RSI, sentimen, simulasi backtest, statistik, rencana trade, skor gabungan, portofolio) dijalankan pada data contoh
dan dibandingkan dengan perhitungan manual; hasilnya identik.

## Hasil utama (eksekusi 11 Desember 2026)
| Model | Akurasi rata-rata | F1 rata-rata |
|---|---|---|
| Logistic Regression | 0,73 | 0,37 |
| KNN | 0,79 | 0,19 |
| Random Forest | 0,76 | 0,38 |

Fitur makro menaikkan F1 Random Forest pada 8 dari 26 aset (terutama forex).

## Struktur
```
├── Dashboard_Investment_Price_Tracker.ipynb   # notebook utama
├── app.py                                     # versi skrip (lokal / HF Spaces)
├── requirements.txt
├── validasi_perhitungan.py                    # uji fungsi vs hitungan manual
└── ekstrak_fungsi_notebook.py
```
