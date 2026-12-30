# G'IROT – 3 ta mashina, 3D va GTA V

| Papka | Mashina | Vazifasi | O'yindagi nomi |
|---|---|---|---|
| [`gx1_street/`](gx1_street/README.md) | GX1 Street | Real hayot, reaktiv tizimsiz | `gx1street` |
| [`gx1_aero_thrust/`](gx1_aero_thrust/README.md) | GX1 Aero-Thrust | GTA V, 85 kN | `gx1aero` |
| [`gx05_apex_x/`](gx05_apex_x/README.md) | GX05 Apex-X | GTA V flagmani, 120 kN | `gx05apex` |

Eski **G'irot B01** bu to'plamga kirmagan.

## Holati

Tayyor: 3D modellar, renderlar, `.yft.xml` eksport (54 suyak, 5 LOD, to'qnashuv shakllari), handling/vehicles/carvariations va Lua skript.

**Tayyor emas: binar `.yft`.** Uni faqat Windows'dagi dastur yasaydi, shuning uchun quyidagi 1-qadamni o'zingiz bajarasiz. Mashinalar o'yin ichida hali sinalmagan; handling va kuchni birinchi sinovdan keyin sozlash kerak bo'lishi mumkin.

## GTA V'ga (FiveM) o'rnatish

**1. `.yft` yasash (Windows).** Ikki yo'ldan biri:

- **Sollumz:** Blender'ga [Sollumz](https://github.com/Sollumz/Sollumz) ni o'rnating → `<mashina>/blender/*_sollumz.blend` ni oching → eng yuqoridagi obyektni tanlang → Sollumz → Export, formatda binar (Native) → `gx1street.yft` va `gx1street_hi.yft` chiqadi.
- **CodeWalker:** `gta_xml/*.zip` ni oching → RPF Explorer'da Edit mode → `mods` ichidagi biror `.rpf` ga *Import XML* bilan ikkala `.yft.xml` ni kiriting (teksturalar papkasi XML yonida tursin) → chiqqan `.yft` larni *Extract Raw* bilan oling.

**2.** Ikkala `.yft` ni `<mashina>/fivem/stream/` ga qo'ying.

**3.** `fivem` papkasini serverning `resources/` ichiga ko'chirib, nomini mashina nomiga almashtiring (masalan `gx1aero`), `server.cfg` ga `ensure gx1aero` qo'shing.

**4.** O'yinda `gx1aero` nomi bilan chaqiring (vMenu yoki `/car` buyrug'i).

Yakka o'yinda (FiveM'siz) `thrust.lua` ishlamaydi, u FiveM skripti. Data fayllar uchun alohida DLC `.rpf` yasash kerak.

Olov effekti faqat orqa soplolarda chiqadi. Vertikal soplolar kuch beradi, lekin effektsiz.

## Blender'da ko'rish

`*_studiya.blend` ni oching, **1-kadr** hammasi yopiq, **60-kadr** eshik, kapot va dvigatel qopqog'i ochiq. Alohida ochish uchun `HINGE_...` obyektini o'z Z o'qida buring. Ostki mexanizmni ko'rish uchun `OST_PANEL` kolleksiyasini yashiring.

## Asl fayllarda nima tuzatildi

Suhbatdagi `handling.meta`, `vehicles.meta` va Lua kodi o'yinda ishlamasdi: `fBoostForce` kabi maydonlar GTA'da yo'q, FiveM funksiyalari ScriptHookV deb berilgan edi. Ular qayta yozildi.

## Qayta yasash

```bash
pip install bpy pillow scipy numpy
python3 blender/render.py gx1_aero chiqish all 64 1600     # renderlar
python3 blender/save_model.py gx1_aero chiqish nom         # .blend + .glb
python3 blender/gta.py gx1_aero chiqish                    # GTA eksport (Sollumz kerak)
python3 make_meta.py                                       # data fayllar
```
Variantlar: `gx1_street`, `gx1_aero`, `gx05_apex`. O'lcham va shakllar `blender/shape.py` va `blender/car.py` da.
