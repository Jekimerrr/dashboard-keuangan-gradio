"""Versi skrip dashboard untuk dijalankan lokal atau di Hugging Face Spaces.

Kode tidak diduplikasi: skrip ini membaca sel kode dari notebook
Dashboard_Investment_Price_Tracker.ipynb lalu menjalankannya.
Jalankan: pip install -r requirements.txt && python app.py
"""
import json
import pathlib

NB = pathlib.Path(__file__).with_name("Dashboard_Investment_Price_Tracker.ipynb")
nb = json.loads(NB.read_text(encoding="utf-8"))
sel = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
kode = "\n\n".join(s for s in sel if not s.lstrip().startswith("!"))
kode = kode.replace("demo.launch(share=True, debug=True)", "")
exec(compile(kode, str(NB), "exec"), globals())

if __name__ == "__main__":
    demo.launch()  # noqa: F821 (demo dibuat oleh kode notebook)
