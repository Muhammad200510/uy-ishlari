# GX05 Apex-X: logotip va realizm ishi holati

Holat: Blender modeli va GTA XML fayllari tayyor. **O'yinga o'rnatilmagan va o'yinda sinalmagan.**

## Logotip
- Yagona manba: `../girot-logo.svg`. Shakl undan matematik kesib olinadi (`../blender/brand.py`), qo'lda chizilmagan.
- 12 joyda: kapot, orqa, 2 old qanot, 4 g'ildirak, rul, 2 o'rindiq, dvigatel qopqog'i. Solishtirish: `solishtirish/logotip_solishtirish.jpg`.
- Orqadagi belgi qanot ostida ko'milib turgan edi. Shu o'qda ochiq joyga, orqa tokchaga chiqarildi, balandligi 124 mm dan 98 mm ga tushdi.
- O'rindiqdagi belgi kichraygan suyanchiqqa sig'ishi uchun 84 mm dan 66 mm ga tushdi. G'ildirak markazidagi belgi yangi, oldin yo'q edi.
- Eski o'ylab topilgan belgi `../blender/prim.py` ichidagi `badge()`: GX05 da ishlatilmaydi, o'chirilmagan. **GX1 Street va GX1 Aero-Thrust hali ham shu eski belgi bilan turibdi.**

## Raqamlar (uchburchak)
| Daraja | Kuzov: oldin | Kuzov: hozir | Bitta g'ildirak: oldin | Bitta g'ildirak: hozir |
|---|---|---|---|---|
| VERYHIGH | 219 700 | 256 627 | 10 760 | 16 410 |
| HIGH | 82 414 | 126 628 | 4 082 | 9 400 |
| MEDIUM | 25 046 | 32 108 | 1 449 | 2 655 |
| LOW | 6 002 | 8 016 | 1 005 | 1 866 |
| VERYLOW | 1 776 | 2 306 | 1 005 | 1 866 |

Umumiy o'lcham o'zgarmadi: 4,859 x 2,184 x 1,183 m. Suyaklar 54 ta, nomlari o'sha. Handling va meta fayllarga tegilmadi.

## O'yinda tekshirilishi shart
- `.yft.xml` dan binar `.yft` yasash (Windows, CodeWalker yoki Sollumz) va mashinaning umuman yuklanishi.
- Haydovchi o'tirishi: yostiqdan shiftgacha 0,63 m. Bosh shiftga tegishi mumkin.
- Chiroqlarning alohida yonishi. Raqamlari berilgan, lekin yonib-o'chishi ko'rilmagan.
- O'ng g'ildiraklar: o'yin ularni chapdan nusxalaydi, ot yo'nalishini o'yinda ko'rish kerak.
- FPS, shikastlanish, teri va bo'yoqning o'yindagi ko'rinishi.

## Qolgan kamchiliklar
- Asboblar paneli va markaziy ekran qo'zg'almas rasm, jonli emas (oldin ham shunday edi).
- Old bo'lma, eshik va kapot ichi soddaroq; qopqoqlarni ko'taruvchi amortizatorlar yo'q.
- Tekstura va iflos/eskirgan holat qatlamlari oddiy.
- Mashina ikki o'rindiqli: orqa o'rindiq yo'q. Yukxona o'rnida old bo'lma va dvigatel bo'limi.

## Qayta yasash
```
cd girot/blender
python3 gx05_views.py <papka> all 20 1600      # kadrlar
python3 logo_check.py <papka>                  # logotip tekshiruvi
python3 gta.py gx05_apex <papka>               # GTA XML
python3 save_model.py gx05_apex <papka> gx05_apex_x_studiya
```
Zaxira: `zaxira_logotipdan_oldin/`.
