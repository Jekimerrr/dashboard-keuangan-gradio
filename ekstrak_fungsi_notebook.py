"""Ekstrak fungsi & konstanta dari notebook ke modul Python agar bisa diuji tanpa mengunduh data.
Pemakaian: python ekstrak_fungsi_notebook.py Dashboard_Investment_Price_Tracker.ipynb fungsi_nb.py
"""
import json, ast, sys
nb=json.load(open(sys.argv[1]))
out=[]
for c in nb['cells']:
    if c['cell_type']!='code': continue
    src=''.join(c['source'])
    if src.startswith('!'): continue
    try: tree=ast.parse(src)
    except SyntaxError: continue
    for node in tree.body:
        if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef)):
            out.append(ast.get_source_segment(src,node))
        elif isinstance(node,ast.Assign) and all(isinstance(t,ast.Name) and t.id.isupper() for t in node.targets):
            seg=ast.get_source_segment(src,node)
            if any(k in seg for k in ['HASIL','MAKRO_DF','DAFTAR','FITUR_MAKRO','FITUR =']): continue
            out.append(seg)
open(sys.argv[2],'w').write('\n\n'.join(out)+'\nMAKRO_DF=None\nKURS_USDIDR=16000.0\nFITUR_MAKRO=[]\nFITUR=FITUR_TEKNIKAL\n')
