#!/usr/bin/env python3
"""Scarica i GLB scelti (vedi SKETCHFAB.md) da Sketchfab; il proxy inietta l'autenticazione.
Uso: python3 sketchfab_dl.py CARTELLA_DESTINAZIONE  (non tracciata)"""
import json, os, sys, time, urllib.request

MODELS = {
    "cathedral_micalet_vmiguel": "3b1e73347fd04215860fd7aafe87fa2b",
    "palau_arts_wipek": "9cbcaf206bb2428fbdd0fc3b0d9d69de",
    "agora_assut_wipek": "11f7274e85a245d3b1091a4e7c89de0e",
    "umbracle_yasser": "09b506ffcd7548bc8ab9a656068b99c4",
}


def get(url):
    for n in range(4):
        try:
            return urllib.request.urlopen(url, timeout=300).read()
        except Exception as e:  # 429: aspettare e riprovare
            if n == 3:
                raise
            print(e)
            time.sleep(30)


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for name, uid in MODELS.items():
    path = os.path.join(out, name + ".glb")
    if os.path.exists(path):
        continue
    links = json.loads(get(f"https://api.sketchfab.com/v3/models/{uid}/download"))
    data = get(links["glb"]["url"])
    with open(path, "wb") as f:
        f.write(data)
    print(name, len(data) // 1000, "KB")
