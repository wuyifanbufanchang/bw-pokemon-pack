import json
import sys
import zipfile

src, out = sys.argv[1], sys.argv[2]

used = {
    1001, 1003, 1004, 2014, 1005, 1006, 1011, 1013, 1020, 1021, 1022,
    1023, 1024, 1025, 1026, 1027, 1029, 1030, 1032, 1033, 1035, 1036,
    1037, 1040, 1041, 1042, 2741, 3093, 3096, 3470, 3475, 3480, 3790,
    3794, 3802, 2750, 3101, 3484,
}

z = zipfile.ZipFile(src)
paper = json.loads(z.read("assets/minecraft/models/item/paper.json"))
sel = [o for o in paper["overrides"] if o["predicate"]["custom_model_data"] in used]
want = set()
models = []
textures = set()


def add_model(mid):
    if mid in want:
        return
    want.add(mid)
    base = mid.split(":")[-1]
    if base.startswith("item/"):
        base = base[5:]
    path = f"assets/pokemonmenu/models/item/{base}.json"
    if path not in z.namelist():
        print("missing", path)
        return
    data = json.loads(z.read(path))
    models.append((path, data))
    for texture in (data.get("textures") or {}).values():
        if isinstance(texture, str) and texture.startswith("pokemonmenu:"):
            tex = texture.split(":")[-1]
            if tex.startswith("item/"):
                tex = tex[5:]
            textures.add(f"assets/pokemonmenu/textures/item/{tex}.png")
    parent = data.get("parent")
    if isinstance(parent, str) and parent.startswith("pokemonmenu:"):
        add_model(parent)


for override in sel:
    add_model(override["model"])

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as pack:
    pack.writestr("pack.mcmeta", z.read("pack.mcmeta"))
    pack.writestr(
        "assets/minecraft/models/item/paper.json",
        json.dumps(
            {
                "parent": "item/generated",
                "textures": {"layer0": "minecraft:item/paper"},
                "overrides": sel,
            },
            ensure_ascii=False,
            indent=2,
        ),
    )
    written = set()
    for path, data in models:
        if path not in written:
            pack.writestr(path, json.dumps(data, ensure_ascii=False, indent=2))
            written.add(path)
    for tex in sorted(textures):
        if tex not in written and tex in z.namelist():
            pack.writestr(tex, z.read(tex))
            written.add(tex)

print(f"wrote {out}: {len(sel)} icons, {len(models)} models, {len(textures)} textures")
