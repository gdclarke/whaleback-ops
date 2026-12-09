"""Chairlift rider-count smoke test.
Usage: python run_test.py <images_dir> <out_dir>
Truth comes from filenames: 01_two_adults, 02_one_adult, 03_adult_and_child, 04_two_children, 05_one_child, 06_empty_chair.
"""
import sys, csv, glob, os, collections
import cv2, numpy as np
from ultralytics import YOLO

TRUTH = {"two_adults": (2,2,0), "one_adult": (1,1,0), "adult_and_child": (2,1,1),
         "two_children": (2,0,2), "one_child": (1,0,1), "empty_chair": (0,0,0)}
# Seat zone, as fractions of image width/height (chair frame + where riders' bodies hang).
ZONE = (0.29, 0.42, 0.73, 0.90)   # x1, y1, x2, y2
MIN_OVERLAP = 0.5                  # share of person box that must sit inside the zone
CONF = 0.35
MIN_HEIGHT = 0.15                  # rider box must be at least 15% of frame height (drops far-off skiers seen through the chair)

def degrade(img, kind, rng):
    h, w = img.shape[:2]
    if kind == "original": return img
    if kind == "dark":      # dusk / poorly lit night skiing
        out = np.clip(255 * (img / 255.0) ** 2.2 * 0.6, 0, 255).astype(np.uint8)
        return np.clip(out + rng.normal(0, 6, out.shape), 0, 255).astype(np.uint8)
    if kind == "motion_blur":
        k = np.zeros((25, 25)); k[12, :] = 1 / 25
        return cv2.filter2D(img, -1, k)
    if kind == "jpeg_q15":
        return cv2.imdecode(cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 15])[1], 1)
    if kind == "small_25pct":   # rider much further from camera / wide lens
        return cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    if kind == "snow":
        out = img.astype(np.float32) * 0.75 + 255 * 0.25          # haze
        flakes = np.zeros((h, w), np.uint8)
        for _ in range(2500):
            cv2.circle(flakes, (int(rng.integers(w)), int(rng.integers(h))), int(rng.integers(1, 5)), 255, -1)
        flakes = cv2.GaussianBlur(flakes, (5, 5), 0)[..., None] / 255.0
        return np.clip(out * (1 - flakes) + 255 * flakes, 0, 255).astype(np.uint8)
    if kind == "small_dark_blur":
        return degrade(degrade(degrade(img, "motion_blur", rng), "dark", rng), "small_25pct", rng)
    raise ValueError(kind)

KINDS = ["original", "dark", "motion_blur", "jpeg_q15", "small_25pct", "snow", "small_dark_blur"]

def main(src, out, model_name):
    model = YOLO(model_name)
    files = sorted(glob.glob(os.path.join(src, "Set_*", "*.png")))
    os.makedirs(os.path.join(out, "annotated"), exist_ok=True)
    with open(os.path.join(out, "truth.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["image", "riders", "adults", "children"])
        for p in files:
            key = os.path.basename(p)[3:-4]; wr.writerow([os.path.relpath(p, src), *TRUTH[key]])
    rows = []
    rng = np.random.default_rng(0)
    for p in files:
        key = os.path.basename(p)[3:-4]; truth = TRUTH[key][0]
        base = cv2.imread(p)
        for kind in KINDS:
            img = degrade(base, kind, rng)
            h, w = img.shape[:2]
            r = model.predict(img, classes=[0], conf=CONF, verbose=False)[0]
            zx1, zy1, zx2, zy2 = ZONE[0]*w, ZONE[1]*h, ZONE[2]*w, ZONE[3]*h
            whole, seat, confs = 0, 0, []
            vis = img.copy()
            cv2.rectangle(vis, (int(zx1), int(zy1)), (int(zx2), int(zy2)), (255, 200, 0), 2)
            for b, c in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist()):
                x1, y1, x2, y2 = b; whole += 1
                ix = max(0, min(x2, zx2) - max(x1, zx1)); iy = max(0, min(y2, zy2) - max(y1, zy1))
                inside = ix * iy / max(1e-6, (x2 - x1) * (y2 - y1)) >= MIN_OVERLAP and (y2 - y1) >= MIN_HEIGHT * h
                seat += inside
                if inside: confs.append(round(c, 2))
                cv2.rectangle(vis, (int(x1), int(y1)), (int(x2), int(y2)), (0, 200, 0) if inside else (0, 0, 255), 2)
            seat_c = min(seat, 2)  # a double chair can't hold more than 2
            rows.append(dict(image=os.path.relpath(p, src), condition=kind, truth=truth,
                             whole_frame=whole, seat_zone=seat, seat_zone_capped=seat_c,
                             correct=int(seat_c == truth), confidences=" ".join(map(str, confs))))
            if seat_c != truth or kind == "original":
                name = os.path.relpath(p, src).replace("/", "_")[:-4] + f"__{kind}.jpg"
                cv2.putText(vis, f"truth {truth} / seat {seat_c} / whole {whole}", (10, 30 if h < 600 else 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6 if h < 600 else 1.6, (0, 0, 255), 2 if h < 600 else 4)
                cv2.imwrite(os.path.join(out, "annotated", name), vis, [cv2.IMWRITE_JPEG_QUALITY, 80])
    with open(os.path.join(out, "results.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    # summary
    print(f"model {model_name}")
    for kind in KINDS:
        rs = [r for r in rows if r["condition"] == kind]
        t = sum(r["truth"] for r in rs); s = sum(r["seat_zone_capped"] for r in rs); wf = sum(r["whole_frame"] for r in rs)
        print(f"{kind:16s} chairs right {sum(r['correct'] for r in rs):2d}/18  riders truth {t} seat {s} ({(s-t)/t*100:+.0f}%)  whole-frame {wf} ({(wf-t)/t*100:+.0f}%)")
    conf = collections.Counter((r["truth"], r["seat_zone_capped"]) for r in rows if r["condition"] == "original")
    print("original confusion (truth,pred):", dict(conf))
    for r in rows:
        if not r["correct"]: print("MISS", r["condition"], r["image"], "truth", r["truth"], "pred", r["seat_zone_capped"], "raw", r["seat_zone"])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "yolo11n.pt")
