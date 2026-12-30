# Occupation du sol réelle (parcs, champs, campus, zones industrielles) -> sols.npz, même grille que eau.npz. Overture Maps / © contributeurs OpenStreetMap (ODbL). Usage : python sols.py <dossier des .parquet>
import sys, os, numpy as np, pyarrow.parquet as pq, shapely
from PIL import Image, ImageDraw
B = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); K, LO, LA, KY = 6252.336848626471, 1.2091722529292885, 6.194609072886606, 1.0056; X0, Y0, X1, Y1 = -300, -420, 1560, 1075; P_ = 1.5
def gps(P):
    P = np.asarray(P, float); x, y = (P[..., 0] - LO) * K + 478, -(P[..., 1] - LA) * K * KY + 414
    return np.stack([np.where(x < 425, 231 + (x - 425) * 1.4, np.where(x <= 927, 597 + 2 * (x - 608), 1235 + (x - 927) * 1.4)), np.where(y < 525, 252 + (y - 525) * 1.4, 582 + 2 * (y - 690))], -1)
G = {"herbe": "grass farmland village_green park orchard allotments nature_reserve recreation_ground cemetery grave_yard garden aquaculture greenfield zoo pitch university meadow forest wood wetland golf_course".split(), "usine": "industrial commercial landfill works quarry port".split(), "aero": "airport airfield runway taxiway apron aerodrome".split()}
W, H = int((X1 - X0) / P_), int((Y1 - Y0) / P_); out = {}
L = [x for f in ("usage", "infra") for x in pq.read_table(os.path.join(B, f + ".parquet")).to_pylist()]
for n, cl in G.items():
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); k = 0
    for x in L:
        if x.get("class") not in cl: continue
        g = shapely.from_wkb(x["geometry"])
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon": d.polygon([tuple(p) for p in (gps(np.array(q.exterior.coords)[:, :2]) - (X0, Y0)) / P_], fill=255); k += 1
            elif q.geom_type == "LineString" and x["class"] in ("runway",): print("piste", gps(np.array(q.coords)[:, :2]).round(0).tolist())
    out[n] = np.array(im) > 0; print(n, k, round(out[n].mean(), 4))
np.savez_compressed(os.path.join(ICI, "sols.npz"), **out)
