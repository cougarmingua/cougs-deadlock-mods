# Rebuilds the mod source files after a mod or description changes.
# Usage: python build.py https://USERNAME.github.io [repository-name]
import hashlib
import json
import sys
from urllib.parse import quote

ORIGIN = sys.argv[1].rstrip("/")
REPO = sys.argv[2] if len(sys.argv) > 2 else "cougs-deadlock-mods"
BASE = f"{ORIGIN}/{REPO}/"
AI = " Made with help from AI tools."
MODS = [
    dict(
        id="jem", title="Jem", hero="rem", replaces="Rem", version="1.0.0",
        description="Red-haired Rem in olive pajamas and a nightcap, dragging a Rem plushie instead of the pillow. Replaces Rem's model, thrown pillow, portraits, logo and name."
        + AI + " Abrams' and Billy's name text will also read Jabrams and Jilly, even without those mods.",
    ),
    dict(
        id="jilly", title="Jilly", hero="billy", replaces="Billy", version="1.0.1",
        description="Red-haired Billy in an olive jacket and jeans. Replaces Billy's model, portraits, logo and name."
        + AI + " Abrams' and Rem's name text will also read Jabrams and Jem, even without those mods.",
    ),
    dict(
        id="jabrams", title="Jabrams", hero="abrams", replaces="Abrams", version="1.0.1",
        description="Red-haired Abrams in an olive trench coat, jeans and glasses. Replaces Abrams' model, portraits, logo and name."
        + AI + " Billy's and Rem's name text will also read Jilly and Jem, even without those mods.",
    ),
]


def write(path, text):
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(text)


def write_json(path, data):
    write(path, json.dumps(data, indent=2) + "\n")


write_json("dmm-source.json", {
    "format": "dmm-source",
    "protocolVersion": "1.0",
    "sourceId": "cougs-mods",
    "name": "Cougs' Mods",
    "description": "Deadlock hero skins by Cougs: Jem (replaces Rem), Jilly (replaces Billy) and Jabrams (replaces Abrams).",
    "gameId": "deadlock",
    "homepageUrl": BASE,
    "catalog": {"kind": "static", "indexUrl": "./catalog.json"},
    "networkOrigins": {"api": [ORIGIN], "downloads": [ORIGIN], "media": [ORIGIN]},
})

items, revisions = [], []
for m in MODS:
    path = f"files/{m['id']}.vpk"
    data = open(path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    revisions.append(digest[:8])
    listing = {
        "id": m["id"], "title": m["title"], "availability": "available", "isNsfw": False,
        "author": "Cougs", "hero": m["hero"], "contentType": "skins", "tags": [m["hero"], "skin"],
    }
    items.append({**listing, "images": [f"./images/{m['id']}.png"], "detailUrl": f"./mods/{m['id']}.json"})
    write_json(f"mods/{m['id']}.json", {
        **listing,
        "description": m["description"],
        "images": [f"../images/{m['id']}.png"],
        "homepageUrl": BASE,
        "release": {
            "id": "v" + m["version"],
            "contentRevision": digest[:16],
            "version": m["version"],
            "artifacts": [{
                "id": m["id"] + "-vpk", "filename": m["id"] + ".vpk", "format": "vpk",
                "download": {"url": "../" + path}, "size": len(data), "hashes": {"sha256": digest},
            }],
            "installation": {"mode": "manual"},
        },
    })
write_json("catalog.json", {"snapshotId": "-".join(revisions), "items": items})

SOURCE = quote(BASE + "dmm-source.json", safe="")
cards = "".join(f"""
<article>
<img src="images/{m['id']}.png" alt="{m['title']}, replaces {m['replaces']}" width="1280" height="720">
<div>
<h2>{m['title']}</h2>
<p>{m['description']}</p>
<p class="actions"><a class="main" href="files/{m['id']}.vpk" download>Download {m['title']}</a></p>
</div>
</article>""" for m in MODS)
write("index.html", f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cougs' Deadlock mods</title>
<style>
:root {{ color-scheme: dark }}
* {{ box-sizing: border-box }}
body {{ margin: 0; background: #17181d; color: #e9e6df; font: 17px/1.55 Bahnschrift, "Segoe UI", system-ui, sans-serif }}
main {{ max-width: 1080px; margin: 0 auto; padding: 48px 20px 64px }}
h1 {{ font-size: clamp(30px, 5vw, 46px); line-height: 1.1; margin: 0 0 10px }}
h2 {{ margin: 0 0 6px; font-size: 26px }}
p {{ margin: 0 0 14px; max-width: 65ch }}
a {{ color: #e2a24a }}
a:focus-visible {{ outline: 3px solid #fff; outline-offset: 2px }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 24px; margin: 32px 0 }}
article {{ background: #22242b; border-radius: 10px; overflow: hidden }}
article div {{ padding: 20px }}
img {{ display: block; width: 100%; height: auto }}
.actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin: 0 }}
.actions a {{ padding: 9px 15px; border: 1px solid #6b6455; border-radius: 7px; text-decoration: none; color: #e9e6df }}
.actions a.main {{ background: #c98a30; border-color: #c98a30; color: #17181d; font-weight: 600 }}
code {{ background: #22242b; padding: 3px 7px; border-radius: 5px; overflow-wrap: anywhere }}
.after {{ margin-top: 14px }}
small {{ color: #a9a498 }}
</style>
</head>
<body>
<main>
<h1>Cougs' Deadlock mods</h1>
<p>Three hero skins for Deadlock. Download one, then in <a href="https://deadlockmods.app/">Deadlock Mod Manager</a> open Mods Library, choose Add mods, then Add Local Mod, and pick the file.</p>
<div class="grid">{cards}
</div>
<h2>Get them in your Mods Store</h2>
<p>This needs a version of Deadlock Mod Manager newer than 2.3.0. For now that means its nightly test build.</p>
<p class="actions"><a href="deadlock-mod-manager://sources/add?url={SOURCE}">Add as a mod source</a></p>
<p class="after">Or open Settings, Mods, Mod sources, choose Add source and paste this link:</p>
<p><code>{BASE}dmm-source.json</code></p>
<p><small>Fan-made mods, not affiliated with Valve. Deadlock and its characters belong to Valve.</small></p>
</main>
</body>
</html>
""")
write("README.md", f"""# Cougs' Deadlock mods

- **Jem** replaces Rem
- **Jilly** replaces Billy
- **Jabrams** replaces Abrams

Download them from {BASE} and add them in Deadlock Mod Manager with Add mods, Add Local Mod.

With a version newer than 2.3.0 (for now, the nightly build), you can add this link under Settings, Mods, Mod sources instead:

```
{BASE}dmm-source.json
```

Made with help from AI tools. Fan-made, not affiliated with Valve. Deadlock and its characters belong to Valve.
""")
print(BASE)
