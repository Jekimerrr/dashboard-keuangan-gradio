"""Validasi perhitungan dashboard: fungsi asli notebook vs perhitungan manual.
Jalankan dulu: python ekstrak_fungsi_notebook.py Dashboard_Investment_Price_Tracker.ipynb fungsi_nb.py
"""
import sys, json, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import fungsi_nb as f

hasil = {}

# ---------- V1 RSI ----------
harga = pd.Series([100,102,101,104,106,105,107,110,108,109,111,113,112,115,117,116,114,118,120,119,121,123,122,125,124], dtype=float)
rsi_code = f.hitung_rsi(harga).iloc[-1]
ag = al = None
for i in range(1, len(harga)):
    d = harga[i]-harga[i-1]; g = max(d,0); l = max(-d,0)
    if ag is None: ag, al = g, l
    else: ag = ag*(13/14)+g/14; al = al*(13/14)+l/14
rsi_man = 100-100/(1+ag/al)
hasil['rsi'] = dict(code=rsi_code, manual=rsi_man, n=len(harga), last=harga.iloc[-1])

# ---------- V2 sentimen ----------
judul = "IHSG menguat, saham bank melonjak meski rupiah melemah"
hasil['sentimen'] = dict(judul=judul, code=f.skor_sentimen(judul), manual=(2-1)/3)

# ---------- V3 simulasi backtest ----------
idx = pd.date_range('2026-01-05', periods=6, freq='B')
df = pd.DataFrame({'Open':[100,101,103,104,106,103], 'Close':[100,102,101,105,104,102]}, index=idx, dtype=float)
pos = pd.Series([1,1,0,-1,-1,0], index=idx)
biaya = 0.0015
r, p1, p2 = f.simulasi(pos, df, biaya)
O, C = df.Open.values, df.Close.values
man = [0.0,
       C[1]/O[1]-1 - biaya,                 # hari 2: masuk long di open
       C[2]/C[1]-1,                         # hari 3: tetap long (close-to-close)
       (O[3]/C[2]) - 1 - biaya,             # hari 4: long dipegang sampai open lalu tunai
       -(C[4]/O[4]-1) - biaya,              # hari 5: masuk short di open
       -(C[5]/C[4]-1)]                      # hari 6: tetap short
hasil['sim'] = dict(tanggal=[d.strftime('%d-%m') for d in idx], open=list(O), close=list(C), pos=list(pos),
                    code=list(r.values), manual=man)
st, eq, dd = f.statistik(r, p1, p2, 252)
eq_man = np.cumprod(1+np.array(man))
hasil['stat'] = dict(code_ret=st['Return total (%)'], man_ret=(eq_man[-1]-1)*100,
                     code_dd=st['Max drawdown (%)'], man_dd=((eq_man/np.maximum.accumulate(eq_man))-1).min()*100,
                     code_trade=st['Jumlah transaksi'], man_trade=2,
                     code_long=st['Transaksi long'], code_short=st['Transaksi short'])

# ---------- data tiruan untuk fungsi yang butuh model ----------
class Dummy:
    def __init__(s, p): s.p = p
    def predict_proba(s, X): return np.array([[1-s.p, s.p]]*len(X))

def daftar(nama, ticker, close, atr, p, sma20, sma50, macd, sig, rsi):
    i = close.index
    mentah = pd.DataFrame({'Open':close,'High':close,'Low':close,'Close':close,'Volume':1.0}, index=i)
    tek = pd.DataFrame({'sma20':sma20,'sma50':sma50,'macd':macd,'macd_sig':sig,'rsi':rsi,'atr':atr}, index=i)
    f.HASIL[nama] = {'ticker':ticker,'jenis':f.jenis_aset(ticker),'mentah':mentah,'teknikal':tek,
                     'terbaru':pd.DataFrame({'vol_20h':[0.01]}, index=i[[-1]]),
                     'models':{m:Dummy(p) for m in f.NAMA_MODEL}}
f.HASIL = {}
i = pd.date_range('2024-01-01', periods=120, freq='B')
daftar('BBCA (contoh)', 'BBCA.JK', pd.Series(9000.0, index=i), 150.0, 0.30, 8800, 8600, 12, 8, 58)

# ---------- V4 rencana trade ----------
teks, tabel, fig = f.rencana_trade('BBCA (contoh)', 100_000_000, 1, 2, 2, 0.60, 0.75, 'Otomatis (ikuti sinyal)')
hasil['trade'] = dict(tabel=tabel.astype(str).values.tolist(), sinyal=teks.split('\n')[0])

# ---------- V5 skor gabungan ----------
f.ambil_berita = lambda nama, maks=12: []   # berita dibuat netral agar hasil deterministik
teks, tab, fig, berita = f.skor_gabungan('BBCA (contoh)', 30, 30, 25, 15)
# manual: risiko=(1-0.30)*100=70; tren long 100; makro 50 (tanpa data); sentimen 50
man_l = 0.30*70 + 0.30*100 + 0.25*50 + 0.15*50
hasil['skor'] = dict(teks=teks.split('\n')[0], tabel=tab.drop(columns=['Keterangan']).astype(str).values.tolist(),
                     man_long=man_l, kolom=list(tab.drop(columns=['Keterangan']).columns))

# ---------- V6 portofolio ----------
rng = np.random.default_rng(7)
j = pd.date_range('2024-01-01', periods=300, freq='B')
ra = rng.normal(0.0004, 0.012, len(j)); rb = 0.5*ra + rng.normal(0.0002, 0.015, len(j))
f.HASIL = {}
for nm, rr_ in [('Aset A', ra), ('Aset B', rb)]:
    cl = pd.Series(1000*np.cumprod(1+rr_), index=j)
    daftar(nm, 'AAA' if nm=='Aset A' else 'BBB', cl, 10, 0.2, 1, 1, 0, 0, 50)
teks, tab_p, _, _ = f.analisis_portofolio(pd.DataFrame({'Aset':['Aset A','Aset B'],'Porsi (%)':[60,40]}))
rets = pd.DataFrame({k: f.HASIL[k]['mentah']['Close'] for k in ['Aset A','Aset B']}).pct_change().dropna()
s1, s2 = rets.std()*np.sqrt(252); rho = rets.corr().iloc[0,1]
vol_man = math.sqrt(0.6**2*s1**2 + 0.4**2*s2**2 + 2*0.6*0.4*rho*s1*s2)
import re
vol_code = float(re.search(r'portofolio: \*\*([\d.,]+)%', teks).group(1))
hasil['porto'] = dict(s1=s1, s2=s2, rho=rho, vol_man=vol_man*100, vol_code=vol_code,
                      var95_man=-np.percentile(rets.values@np.array([0.6,0.4]),5)*100,
                      var95_code=float(re.search(r'VaR historis 95% \(1 hari\): \*\*([\d.,]+)%', teks).group(1)),
                      n=len(rets))
json.dump(hasil, open('hasil_validasi.json','w'), indent=1, default=float)
print(json.dumps(hasil, indent=1, default=float))
