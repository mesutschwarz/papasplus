"""Papas+ logo üretici (A yönü: Rafine Tabela).

Harfler yazı tipi dosyası kullanılmadan, geometrik ızgara üzerinde çizilir.
P, a, p harfleri ve artı işareti gerçek SVG yaylarıyla (kusursuz daire),
"s" harfi yüksek çözünürlüklü dış hatla üretilir. Çıktı SVG'ler hiçbir yazı
tipine bağlı değildir; matbaaya ve tabelacıya doğrudan gidebilir.
Alt yazı (TÜRK MUTFAĞI & İÇECEKLERİ) Noto Sans harfleriyle dış hatta çevrilir.

Kullanım:  python3 logo-uret.py <çıktı-klasörü>
Gerekenler: python3, shapely, fonttools, Noto Sans CJK JP Regular (.otf)
Font yolu NOTO_FONT ortam değişkeniyle değiştirilebilir.
"""
import math, os, sys
from shapely.geometry import LineString, Point
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

CIKTI = sys.argv[1] if len(sys.argv) > 1 else "cikti"
FONT_DOSYASI = os.environ.get("NOTO_FONT", "/usr/share/fonts/noto-cjk/NotoSansCJKjp-Regular.otf")
os.makedirs(CIKTI, exist_ok=True)

# Renkler (kurumsal kimlik belgesiyle aynı)
ANTRASIT = "#2B2E33"
SICAK_BEYAZ = "#F5F0E6"
AMBER = "#E8A33D"
SIYAH = "#000000"
BEYAZ = "#FFFFFF"

# Izgara (SVG koordinatı, y aşağı doğru artar)
K = 16                      # çizgi kalınlığı
Y = K / 2
BUYUK = 30                  # büyük harf üstü
KUCUK = 58                  # küçük harf (x) yüksekliği üstü
TABAN = 130                 # taban çizgisi
INIS = 158                  # p harfinin inişi
ORTA = (KUCUK + TABAN) / 2  # küçük harf ortası (94)
R = (TABAN - KUCUK) / 2     # küçük harf dairesinin dış yarıçapı (36)
RI = R - K                  # iç yarıçap (20)
ARALIK = 10                 # harf arası


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def daire(cx, cy, r):
    """Tam daireyi iki yayla çizen alt yol."""
    return (f"M{f(cx - r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx + r)} {f(cy)}"
            f"A{f(r)} {f(r)} 0 1 0 {f(cx - r)} {f(cy)}Z")


def harf_P(x0):
    # Gövde + yarım daire karın (dış yarıçap 29, iç 13)
    c = x0 + Y + 22            # karının yay merkezi x
    cy = BUYUK + Y + 21        # 59
    ro, ri = 21 + Y, 21 - Y
    d = (f"M{f(x0)} {f(BUYUK)}H{f(c)}A{f(ro)} {f(ro)} 0 0 1 {f(c)} {f(cy + ro)}"
         f"H{f(x0 + K)}V{f(TABAN)}H{f(x0)}Z"
         # iç boşluk ters yönde çizilir (her dolgu kuralında boş kalsın)
         f"M{f(x0 + K)} {f(cy - ri)}V{f(cy + ri)}H{f(c)}A{f(ri)} {f(ri)} 0 0 0 {f(c)} {f(cy - ri)}Z")
    return d, c + ro


def harf_a(x0):
    cx = x0 + R
    sx = cx + RI                 # gövdenin sol kenarı = iç dairenin sağ teğeti
    dy = math.sqrt(R * R - RI * RI)
    d = (f"M{f(sx)} {f(KUCUK)}H{f(cx + R)}V{f(TABAN)}H{f(sx)}V{f(ORTA + dy)}"
         f"A{f(R)} {f(R)} 0 1 1 {f(sx)} {f(ORTA - dy)}Z" + daire(cx, ORTA, RI))
    return d, cx + R


def harf_p(x0):
    cx = x0 + K + RI             # gövdenin sağ kenarı = iç dairenin sol teğeti
    sx = x0 + K
    dy = math.sqrt(R * R - RI * RI)
    d = (f"M{f(x0)} {f(KUCUK)}H{f(sx)}V{f(ORTA - dy)}"
         f"A{f(R)} {f(R)} 0 1 1 {f(sx)} {f(ORTA + dy)}V{f(INIS)}H{f(x0)}Z" + daire(cx, ORTA, RI))
    return d, cx + R


def yay(cx, cy, rx, ry, a0, a1, n=180):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def poligon_yolu(geom):
    out = []
    for p in ([geom] if geom.geom_type == "Polygon" else list(geom.geoms)):
        for h in [p.exterior] + list(p.interiors):
            c = list(h.coords)[:-1]
            out.append("M" + " ".join(f"{f(x)} {f(y)}" for x, y in c) + "Z")
    return "".join(out)


def harf_s(x0):
    # İki eş merkezli elips çifti: üst kıvrım + alt kıvrım (merkez çizgisi rx=21, ry=14)
    rx, ry = 21, 14
    sx = x0 + Y + rx
    uy, ay = KUCUK + Y + ry, TABAN - Y - ry      # üst ve alt elips merkezleri (80, 108)
    t1, t2 = math.radians(-22), math.radians(158)  # uç kesim açıları

    def nokta(cy, ex, ey, t):
        return f"{f(sx + ex * math.cos(t))} {f(cy + ey * math.sin(t))}"

    dx, dy = rx + Y, ry + Y          # dış elips
    ix, iy = rx - Y, ry - Y          # iç elips
    d = (f"M{nokta(uy, dx, dy, t1)}"
         f"A{f(dx)} {f(dy)} 0 1 0 {f(sx)} {f(uy + dy)}"          # üst dış kıvrım → orta
         f"A{f(ix)} {f(iy)} 0 1 1 {nokta(ay, ix, iy, t2)}"        # alt iç kıvrım → alt uç
         f"L{nokta(ay, dx, dy, t2)}"
         f"A{f(dx)} {f(dy)} 0 1 0 {f(sx)} {f(ay - dy)}"          # alt dış kıvrım → orta
         f"A{f(ix)} {f(iy)} 0 1 1 {nokta(uy, ix, iy, t1)}Z")    # üst iç kıvrım → üst uç
    return d, sx + dx


def arti(x0, boy=64, cy=ORTA, k=K):
    cx = x0 + boy / 2
    a, b = boy / 2, k / 2
    d = (f"M{f(cx - b)} {f(cy - a)}H{f(cx + b)}V{f(cy - b)}H{f(cx + a)}V{f(cy + b)}H{f(cx + b)}"
         f"V{f(cy + a)}H{f(cx - b)}V{f(cy + b)}H{f(cx - a)}V{f(cy - b)}H{f(cx - b)}Z")
    return d, x0 + boy


def yazi():
    yollar, x = [], 0
    for fn in (harf_P, harf_a, harf_p, harf_a, harf_s):
        d, sag = fn(x)
        yollar.append(d)
        x = sag + ARALIK
    a, sag = arti(x + 2)
    return "".join(yollar), a, 0, sag


# ---- alt yazı ----
FONT = TTFont(FONT_DOSYASI, fontNumber=0)
GS, CMAP, HMTX = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["hmtx"]
YEDEK = {"Ğ": "G", "İ": "I"}   # fontta olmayan Türkçe harfler: gövde + elle çizilen işaret


def harf_yolu(ch, x, y, olcek):
    kalem = SVGPathPen(GS, ntos=f)
    GS[CMAP[ord(ch)]].draw(TransformPen(kalem, (olcek, 0, 0, -olcek, x, y)))
    return kalem.getCommands()


def alt_yazi(metin, genislik, x_sol, taban, buyuk_px):
    olcek = buyuk_px / 733     # Noto Sans büyük harf yüksekliği 733 birim
    ilerle = [HMTX[CMAP[ord(YEDEK.get(c, c))]][0] * olcek for c in metin]
    bosluk = (genislik - sum(ilerle)) / (len(metin) - 1)
    yollar, x = [], x_sol
    for c, a in zip(metin, ilerle):
        if c != " ":
            yollar.append(harf_yolu(YEDEK.get(c, c), x, taban, olcek))
        if c == "Ğ":
            # breve: eş merkezli iki elips yayı + yuvarlak uçlar
            gx, yy = x + a / 2, taban - buyuk_px * 1.36
            r, w = buyuk_px * 0.17, buyuk_px * 0.05
            ox, oy, ix, iy = r + w, r * 0.85 + w, r - w, r * 0.85 - w
            t0, t1 = math.radians(15), math.radians(165)

            def nk(ex, ey, t):
                return f"{f(gx + ex * math.cos(t))} {f(yy + ey * math.sin(t))}"
            yollar.append(f"M{nk(ox, oy, t0)}A{f(ox)} {f(oy)} 0 0 1 {nk(ox, oy, t1)}"
                          f"A{f(w)} {f(w)} 0 0 1 {nk(ix, iy, t1)}"
                          f"A{f(ix)} {f(iy)} 0 0 0 {nk(ix, iy, t0)}"
                          f"A{f(w)} {f(w)} 0 0 1 {nk(ox, oy, t0)}Z")
        if c == "İ":
            yollar.append(daire(x + a / 2, taban - buyuk_px * 1.27, buyuk_px * 0.08))
        x += a + bosluk
    return "".join(yollar)


def svg(w, h, govde, vb):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:.0f}" height="{h:.0f}" '
            f'role="img" aria-label="Papas+"><title>Papas+</title>{govde}</svg>\n')


def uret():
    h_yol, a_yol, sol, sag = yazi()
    gen = sag - sol
    alt_taban = INIS + 30
    ay_yol = alt_yazi("TÜRK MUTFAĞI & İÇECEKLERİ", gen, sol, alt_taban, 14)

    dosyalar, pay = {}, 24
    W = gen + 2 * pay
    # 1) Ana logo (alt yazılı)
    ust, alt = BUYUK - pay, alt_taban + pay
    vb = f"{f(sol - pay)} {f(ust)} {f(W)} {f(alt - ust)}"
    for ad, on, ar in [("papasplus-logo", ANTRASIT, AMBER), ("papasplus-logo-negatif", SICAK_BEYAZ, AMBER),
                       ("papasplus-logo-siyah", SIYAH, SIYAH), ("papasplus-logo-beyaz", BEYAZ, BEYAZ)]:
        dosyalar[ad] = svg(W, alt - ust, f'<path fill-rule="evenodd" fill="{on}" d="{h_yol}{ay_yol}"/>'
                                         f'<path fill="{ar}" d="{a_yol}"/>', vb)
    # 2) Yalnız yazı (alt yazısız)
    ust2, alt2 = BUYUK - pay, INIS + pay
    vb2 = f"{f(sol - pay)} {f(ust2)} {f(W)} {f(alt2 - ust2)}"
    for ad, on in [("papasplus-yazi", ANTRASIT), ("papasplus-yazi-negatif", SICAK_BEYAZ)]:
        dosyalar[ad] = svg(W, alt2 - ust2, f'<path fill-rule="evenodd" fill="{on}" d="{h_yol}"/>'
                                           f'<path fill="{AMBER}" d="{a_yol}"/>', vb2)
    # 3) İkon: P+
    p_yol, p_sag = harf_P(0)
    pa_yol, pa_sag = arti(p_sag + 6, boy=52)
    x0, x1, y0, y1 = 0, pa_sag, BUYUK, TABAN
    kenar = max(x1 - x0, y1 - y0) * 1.6
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vb3 = f"{f(cx - kenar / 2)} {f(cy - kenar / 2)} {f(kenar)} {f(kenar)}"
    for ad, zemin, on, sekil in [("papasplus-ikon", ANTRASIT, SICAK_BEYAZ, "daire"),
                                 ("papasplus-ikon-kare", ANTRASIT, SICAK_BEYAZ, "kare"),
                                 ("papasplus-ikon-acik", SICAK_BEYAZ, ANTRASIT, "daire")]:
        z = (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(kenar / 2)}" fill="{zemin}"/>' if sekil == "daire" else
             f'<rect x="{f(cx - kenar / 2)}" y="{f(cy - kenar / 2)}" width="{f(kenar)}" height="{f(kenar)}" fill="{zemin}"/>')
        dosyalar[ad] = svg(512, 512, f'{z}<path fill-rule="evenodd" fill="{on}" d="{p_yol}"/>'
                                     f'<path fill="{AMBER}" d="{pa_yol}"/>', vb3)

    for ad, icerik in dosyalar.items():
        with open(os.path.join(CIKTI, ad + ".svg"), "w", encoding="utf-8") as fh:
            fh.write(icerik)


if __name__ == "__main__":
    uret()
    for ad in sorted(os.listdir(CIKTI)):
        print(ad, os.path.getsize(os.path.join(CIKTI, ad)))
