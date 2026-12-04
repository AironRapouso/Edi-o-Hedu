# Baixa a cópia de trabalho dos simuladores PhET (pt_BR) para _fonte/sims_html. Só é necessária para regravar os
# vídeos de demonstração ou tirar fotos de conferência. Essas cópias NÃO devem ser redistribuídas (licença CC BY-NC 4.0).
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum

dest = os.path.join(comum.FONTE, "sims_html")
os.makedirs(dest, exist_ok=True)
slugs = sorted({a["sim"] for l in comum.matriz()["labs"] for a in l["aulas"]})
for s in slugs:
    p = os.path.join(dest, s + ".html")
    if os.path.exists(p) and os.path.getsize(p) > 500000:
        continue
    url = f"https://phet.colorado.edu/sims/html/{s}/latest/{s}_pt_BR.html"
    print("baixando", s, flush=True)
    urllib.request.urlretrieve(url, p)
print(len(slugs), "simuladores em", dest)
