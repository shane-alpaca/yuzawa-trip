"""Draw one day's route map: python3 map.py spec.json out_dir

Writes <name>.webp (1500 px wide, for the site) and <name>.png (for the whiteboard).
The spec format is in tools/example-map.json. Borders are real; stop positions are only as good as the lat/lon given.
"""
import json, math, os, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyArrowPatch, Rectangle, Polygon as MPoly
from matplotlib.collections import PatchCollection
import matplotlib.patheffects as pe

CACHE = os.path.expanduser(os.environ.get("TRIP_MAP_CACHE", "~/.cache/trip-map"))
RAW = "https://raw.githubusercontent.com/"


def fetch(path):
    out = os.path.join(CACHE, path.split("/")[-1])
    if not os.path.exists(out):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["curl", "-sSfL", "-o", out + ".part", RAW + path], check=True)
        os.replace(out + ".part", out)
    return out


for lang in ("TC", "KR"):  # TC covers Chinese and kana, KR is the fallback for Hangul
    for wt in ("Regular", "Bold"):
        fm.fontManager.addfont(fetch(f"notofonts/noto-cjk/main/Sans/SubsetOTF/{lang}/NotoSans{lang}-{wt}.otf"))
plt.rcParams["font.family"] = ["Noto Sans TC", "Noto Sans KR"]

COL = {"hotel": "#6B46C1", "station": "#2D3748", "spot": "#E53E3E", "food": "#DD6B20", "ski": "#2B6CB0"}
LAND = "#F4F2EA"; SEA = "#D6E6F2"
W, H = 22.5, 12.3
HDR_H = 1.05; LEFT_W = 6.45

_pref, _muni = [], {}


def load_base(country, munis):
    """country: jp or kr. munis: Japanese prefecture codes (13 = Tokyo); for kr any value loads every 시군구."""
    global _pref
    if country == "jp":
        _pref = json.load(open(fetch("dataofjapan/land/master/japan.geojson")))["features"]
        for p in munis:
            _muni[p] = json.load(open(fetch(f"smartnews-smri/japan-topography/main/data/municipality/geojson/s0010/N03-21_{int(p):02d}_210101.json")))["features"]
    else:
        base = "southkorea/southkorea-maps/master/kostat/2018/json/"
        _pref = json.load(open(fetch(base + "skorea-provinces-2018-geo.json")))["features"]
        for p in munis:
            _muni[p] = json.load(open(fetch(base + "skorea-municipalities-2018-geo.json")))["features"]


WHITE_HALO = [pe.withStroke(linewidth=4, foreground="white")]
LAND_HALO = [pe.withStroke(linewidth=4, foreground=LAND)]


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]


class Proj:
    def __init__(self, lat0):
        self.k = math.cos(math.radians(lat0))

    def __call__(self, lat, lon):
        return lon * self.k, lat


def fit_bbox(center, span_lon, aspect, proj):
    """center=(lat,lon); returns xlim,ylim with given aspect (w/h)."""
    cx, cy = proj(*center)
    w = span_lon * proj.k
    h = w / aspect
    return (cx - w / 2, cx + w / 2), (cy - h / 2, cy + h / 2)


def draw_base(ax, proj, xlim, ylim, muni_prefs, muni_labels, pref_labels, lw_muni=0.8, label_size=13, auto_muni=(), auto_skip=()):
    ax.set_facecolor(SEA)
    patches = []
    for f in _pref:
        for r in rings(f["geometry"]):
            pts = [proj(lat, lon) for lon, lat in r]
            patches.append(MPoly(pts, closed=True))
    ax.add_collection(PatchCollection(patches, facecolor=LAND, edgecolor="none", zorder=0))
    for p in muni_prefs:
        mp = []
        for f in _muni[p]:
            for r in rings(f["geometry"]):
                mp.append(MPoly([proj(lat, lon) for lon, lat in r], closed=True))
        ax.add_collection(PatchCollection(mp, facecolor="none", edgecolor="#CFCBBE", lw=lw_muni, zorder=1))
    pb = []
    for f in _pref:
        for r in rings(f["geometry"]):
            pb.append(MPoly([proj(lat, lon) for lon, lat in r], closed=True))
    ax.add_collection(PatchCollection(pb, facecolor="none", edgecolor="#9C9686", lw=2.2, linestyle=(0, (6, 3)), zorder=1))
    if auto_muni:
        from shapely.geometry import shape
        tr = str.maketrans({"区": "區", "渋": "澀", "豊": "豐", "黒": "黑", "戸": "戶", "沢": "澤", "広": "廣", "駅": "站", "桜": "櫻", "狭": "狹", "緑": "綠", "蔵": "藏", "浜": "濱", "県": "縣"})
        x0, x1 = xlim; y0, y1 = ylim
        for p in auto_muni:
            seen = {}
            for f in _muni[p]:
                nm = f["properties"].get("N03_004") or f["properties"].get("name") or ""
                g = shape(f["geometry"])
                if nm not in seen or g.area > seen[nm].area:
                    seen[nm] = g
            for nm, g in seen.items():
                if g.area < 1e-4:
                    continue
                rp = g.representative_point()
                x, y = proj(rp.y, rp.x)
                if x0 < x < x1 and y0 < y < y1 and nm not in auto_skip:
                    ax.text(x, y, nm.translate(tr), fontsize=label_size, color="#8A8475", ha="center", va="center",
                            zorder=2, path_effects=LAND_HALO, clip_on=True)
    for name, lat, lon in muni_labels:
        x, y = proj(lat, lon)
        ax.text(x, y, name, fontsize=label_size, color="#8A8475", ha="center", va="center", zorder=2, path_effects=LAND_HALO, clip_on=True)
    for name, lat, lon in pref_labels:
        x, y = proj(lat, lon)
        ax.text(x, y, name, fontsize=24, color="#A39D8C", fontweight="bold", ha="center", va="center", zorder=2,
                path_effects=LAND_HALO, alpha=0.95, clip_on=True)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])


def draw_lines(ax, proj, lines):
    for ln in lines:
        pts = [proj(lat, lon) for lat, lon in ln["pts"]]
        xs, ys = zip(*pts)
        if ln.get("style") == "shinkansen":
            ax.plot(xs, ys, color="#8E8E8E", lw=5, zorder=2, solid_capstyle="round")
            ax.plot(xs, ys, color="white", lw=1.6, zorder=2, linestyle=(0, (6, 6)))
        elif ln.get("style") == "road":
            ax.plot(xs, ys, color="#C9B78E", lw=3, zorder=2, linestyle=(0, (5, 3)))
        elif ln.get("style") == "loop":
            ax.plot(xs, ys, color=ln.get("color", "#8DBF5A"), lw=4, zorder=2, alpha=0.9)
        else:
            ax.plot(xs, ys, color=ln.get("color", "#A0A0A0"), lw=3, zorder=2)
        if ln.get("label"):
            lat, lon = ln["label_at"]
            x, y = proj(lat, lon)
            ax.text(x, y, ln["label"], fontsize=13, color=ln.get("label_color", "#6B6B6B"), ha="center", va="center",
                    rotation=ln.get("rot", 0), zorder=3, path_effects=LAND_HALO)


def draw_context(ax, proj, ctx, size=13):
    for c in ctx:
        name, lat, lon = c[:3]
        side = c[3] if len(c) > 3 else "r"
        x, y = proj(lat, lon)
        icon = c[4] if len(c) > 4 else "sq"
        if icon == "sq":
            ax.scatter(x, y, s=70, marker="s", color="white", edgecolors="#555", linewidths=1.6, zorder=4)
        elif icon == "tri":
            ax.scatter(x, y, s=110, marker="^", color="#7A7A7A", zorder=4)
        else:
            ax.scatter(x, y, s=70, marker="o", color="#7A7A7A", zorder=4)
        off = {"r": (8, 0, "left", "center"), "l": (-8, 0, "right", "center"),
               "t": (0, 9, "center", "bottom"), "b": (0, -9, "center", "top")}[side]
        ax.annotate(name, (x, y), xytext=off[:2], textcoords="offset points", ha=off[2], va=off[3],
                    fontsize=size, color="#4A4A4A", zorder=4, path_effects=WHITE_HALO, clip_on=True)


def draw_stops(ax, proj, stops, legs, route_color, size=1500, fsz=17, lsz=19):
    P = {}
    for s in stops:
        P[s["id"]] = proj(s["lat"], s["lon"])
    for lg in legs:
        a, b = P[lg["a"]], P[lg["b"]]
        arr = FancyArrowPatch(a, b, arrowstyle="-|>,head_length=11,head_width=6.5", color=lg.get("color", route_color),
                              lw=lg.get("lw", 3.8), linestyle=lg.get("ls", "-"),
                              connectionstyle=f"arc3,rad={lg.get('rad', 0)}", shrinkA=lg.get("sa", 20), shrinkB=lg.get("sb", 20), zorder=5)
        ax.add_patch(arr)
        if lg.get("label"):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = lg.get("loff", (0, 0))
            ax.annotate(lg["label"], (mx, my), xytext=(dx, dy), textcoords="offset points", fontsize=14, color="#1F3B5A",
                        ha="center", va="center", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#B7C9DD", lw=1))
    for s in stops:
        x, y = P[s["id"]]
        ax.scatter(x, y, s=size, color=COL[s["kind"]], edgecolors="white", linewidths=2.6, zorder=9)
        ax.text(x, y, s.get("num", ""), color="white", fontsize=fsz, fontweight="bold", ha="center", va="center", zorder=10)
        if s.get("label"):
            side = s.get("side", "r")
            off = {"r": (20, 0, "left", "center"), "l": (-20, 0, "right", "center"),
                   "t": (0, 22, "center", "bottom"), "b": (0, -22, "center", "top")}[side]
            ox, oy = s.get("off", (0, 0))
            ax.annotate(s["label"], (x, y), xytext=(off[0] + ox, off[1] + oy), textcoords="offset points",
                        ha=off[2], va=off[3], fontsize=lsz, fontweight="bold", color="#1A202C", zorder=10,
                        path_effects=WHITE_HALO)


def scale_bar(ax, proj, xlim, ylim, km, pos=(0.04, 0.05)):
    # 1 deg lat = 111 km; x units are lon*k which also ~111km/unit
    L = km / 111.0
    x0 = xlim[0] + (xlim[1] - xlim[0]) * pos[0]
    y0 = ylim[0] + (ylim[1] - ylim[0]) * pos[1]
    ax.plot([x0, x0 + L], [y0, y0], color="#2D3748", lw=4, zorder=11, solid_capstyle="butt")
    ax.text(x0, y0 + (ylim[1] - ylim[0]) * 0.018, f"{km:g} km", fontsize=14, color="#2D3748", zorder=11, path_effects=WHITE_HALO)


def north(ax):
    ax.annotate("", xy=(0.965, 0.95), xytext=(0.965, 0.88), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>,head_width=0.5,head_length=1.0", color="#2D3748", lw=2.5), zorder=12)
    ax.text(0.965, 0.965, "N", transform=ax.transAxes, fontsize=18, ha="center", color="#2D3748", zorder=12)


def render(spec, out):
    fig = plt.figure(figsize=(W, H), dpi=100)
    hd = fig.add_axes([0, 1 - HDR_H / H, 1, HDR_H / H]); hd.axis("off")
    hd.add_patch(Rectangle((0, 0), 1, 1, color=spec.get("header", "#2F6FB0"), transform=hd.transAxes))
    hd.text(0.02, 0.5, spec["title"], color="white", fontsize=32, fontweight="bold", va="center")
    if spec.get("subtitle"):
        hd.text(0.98, 0.5, spec["subtitle"], color="white", fontsize=17, va="center", ha="right", alpha=0.9)

    lp = fig.add_axes([0, 0, LEFT_W / W, 1 - HDR_H / H]); lp.axis("off")
    lp.set_xlim(0, LEFT_W); lp.set_ylim(0, H - HDR_H)
    n = len(spec["items"])
    step = min(1.05, (H - HDR_H - 1.6) / max(n, 1))
    y = H - HDR_H - 0.6
    for num, kind, name, sub in spec["items"]:
        lp.scatter(0.62, y - 0.03, s=1500, color=COL[kind], zorder=3, edgecolors="white", linewidths=2)
        lp.text(0.62, y - 0.03, str(num), color="white", fontsize=16, fontweight="bold", ha="center", va="center", zorder=4)
        lp.text(1.08, y + 0.1, name, fontsize=18.5, fontweight="bold", color="#1A202C", va="center")
        lp.text(1.08, y - 0.3, sub, fontsize=13.5, color="#4A5568", va="center")
        y -= step
    lx = 0.3
    kinds = spec.get("legend", [("hotel", "住宿"), ("station", "車站"), ("spot", "景點"), ("food", "餐廳")])
    for k, lab in kinds:
        lp.scatter(lx, 0.75, s=260, color=COL[k]); lp.text(lx + 0.2, 0.75, lab, fontsize=14, va="center")
        lx += 1.2
    lp.scatter(0.3, 0.3, s=70, marker="s", color="white", edgecolors="#555", linewidths=1.6)
    lp.text(0.5, 0.3, "其他車站／地標（認路用）", fontsize=13, va="center", color="#4A4A4A")

    mx0 = LEFT_W / W; mw = 1 - mx0; mh = 1 - HDR_H / H
    ax = fig.add_axes([mx0, 0, mw, mh])
    aspect = (W - LEFT_W) / (H - HDR_H)
    m = spec["main"]
    proj = Proj(m["center"][0])
    xlim, ylim = fit_bbox(m["center"], m["span"], aspect, proj)
    draw_base(ax, proj, xlim, ylim, m.get("muni", []), m.get("muni_labels", []), m.get("pref_labels", []),
              label_size=m.get("muni_size", 13), auto_muni=m.get("auto_muni", ()), auto_skip=m.get("auto_skip", ()))
    draw_lines(ax, proj, m.get("lines", []))
    draw_context(ax, proj, m.get("ctx", []))
    draw_stops(ax, proj, m["stops"], m["legs"], spec.get("route", "#2B6CB0"))
    scale_bar(ax, proj, xlim, ylim, m["scale"])
    north(ax)
    ax.text(0.985, 0.015, spec.get("note", "底圖：縣市／區界為實際位置；景點位置為示意"), transform=ax.transAxes,
            fontsize=12.5, color="#5A5A5A", ha="right", va="bottom", zorder=12,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.85))

    ins = spec.get("inset")
    if ins:
        # mark area on main map
        ip = Proj(ins["center"][0])
        ia = ins["box"][2] * mw * W / (ins["box"][3] * mh * (H))
        ixl, iyl = fit_bbox(ins["center"], ins["span"], ia, proj)
        ax.add_patch(Rectangle((ixl[0], iyl[0]), ixl[1] - ixl[0], iyl[1] - iyl[0], fill=False, ec="#2D3748",
                               lw=2, ls="--", zorder=11))
        bx, by, bw, bh = ins["box"]
        iax = fig.add_axes([mx0 + bx * mw, by * mh, bw * mw, bh * mh])
        draw_base(iax, proj, ixl, iyl, ins.get("muni", []), ins.get("muni_labels", []), [], lw_muni=1.5,
                  label_size=12)
        draw_lines(iax, proj, ins.get("lines", []))
        draw_context(iax, proj, ins.get("ctx", []), size=12)
        draw_stops(iax, proj, ins["stops"], ins["legs"], spec.get("route", "#2B6CB0"), size=900, fsz=13, lsz=14.5)
        scale_bar(iax, proj, ixl, iyl, ins["scale"], pos=(0.05, 0.06))
        for s in iax.spines.values():
            s.set_edgecolor("#2D3748"); s.set_linewidth(2.5)
        iax.text(0.02, 0.97, ins["title"], transform=iax.transAxes, fontsize=15, fontweight="bold", va="top",
                 color="white", zorder=12, bbox=dict(boxstyle="round,pad=0.3", fc="#2D3748", ec="none"))
    fig.savefig(out, dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    from PIL import Image
    spec, out = json.load(open(sys.argv[1])), sys.argv[2]
    need = set(spec["main"].get("muni", [])) | set(spec["main"].get("auto_muni", [])) | set((spec.get("inset") or {}).get("muni", []))
    load_base(spec["country"], need)
    os.makedirs(out, exist_ok=True)
    png = os.path.join(out, spec["name"] + ".png")
    render(spec, png)
    im = Image.open(png).convert("RGB")
    im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS).save(os.path.join(out, spec["name"] + ".webp"), quality=82)
    print(png)
