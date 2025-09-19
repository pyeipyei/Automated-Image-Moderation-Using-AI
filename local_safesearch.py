#!/usr/bin/env python3
# local_safesearch.py

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import cv2
import logging
import os

# classifiers
from nudenet import NudeDetector   # pip install nudenet
from ultralytics import YOLO       # pip install ultralytics

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# ----- helpers -----
def map_prob_to_likelihood(p: float) -> str:
    if p >= 0.75:
        return "VERY_LIKELY"
    if p >= 0.50:
        return "LIKELY"
    if p >= 0.25:
        return "POSSIBLE"
    if p >= 0.05:
        return "UNLIKELY"
    return "VERY_UNLIKELY"

# def detect_blood_ratio(img_bgr):
#     hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
#     lower1, upper1 = np.array([0, 30, 30]), np.array([10, 255, 255])
#     lower2, upper2 = np.array([160, 30, 30]), np.array([180, 255, 255])
#     mask = cv2.bitwise_or(cv2.inRange(hsv, lower1, upper1),
#                           cv2.inRange(hsv, lower2, upper2))
#     red_pixels = int(np.count_nonzero(mask))
#     total = img_bgr.shape[0] * img_bgr.shape[1]
#     return red_pixels / total if total > 0 else 0

def detect_blood_ratio(img_bgr):
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    # darker, deeper reds (less likely to match hot pink)
    lower1, upper1 = np.array([0, 60, 20]), np.array([10, 255, 200])
    lower2, upper2 = np.array([160, 60, 20]), np.array([180, 255, 200])
    mask = cv2.bitwise_or(cv2.inRange(hsv, lower1, upper1),
                          cv2.inRange(hsv, lower2, upper2))
    red_pixels = int(np.count_nonzero(mask))
    total = img_bgr.shape[0] * img_bgr.shape[1]
    return red_pixels / total if total > 0 else 0


# ----- main classify function -----
def classify_folder(input_folder, output_xlsx, ext=(".jpg",".jpeg",".png")):
    input_path = Path(input_folder)
    if not input_path.exists():
        raise FileNotFoundError(f"{input_folder} not found")

    detector = NudeDetector()
    yolo = YOLO("yolov8n.pt")

    rows = []
    for p in sorted(input_path.iterdir()):
        if p.suffix.lower() in ext and p.is_file():
            logging.info(f"Processing {p.name}")

            # --- 1) Adult / Racy ---
            unsafe = 0.0
            try:
                detections = detector.detect(str(p))  # list of dicts
                if detections:
                    unsafe = max([d["score"] for d in detections if "score" in d], default=0.0)
                safe = 1.0 - unsafe
            except Exception as e:
                logging.warning(f"NudeNet error for {p.name}: {e}")
                safe, unsafe = 1.0, 0.0

            adult_label = map_prob_to_likelihood(unsafe)
            racy_label = "VERY_LIKELY" if unsafe >= 0.75 else \
                         "LIKELY" if unsafe >= 0.5 else \
                         "POSSIBLE" if unsafe >= 0.25 else \
                         "UNLIKELY"

            # --- 2) Violence ---
            violence_label = "UNLIKELY"
            try:
                violence_score = 0.0
                results = yolo.predict(source=str(p), conf=0.25, verbose=False)
                WEAPONS = {"knife", "scissors", "baseball bat", "skateboard", "hammer"}


                for r in results:
                    boxes = r.boxes
                    names = r.names
                    if boxes is None:
                        continue
                    for cls_idx, conf in zip(boxes.cls.tolist(), boxes.conf.tolist()):
                        name = names[int(cls_idx)].lower()
                        if name in WEAPONS:
                            violence_score = max(violence_score, conf)

                img = cv2.imread(str(p))
                if img is not None:
                    red_ratio = detect_blood_ratio(img)
                    violence_score = max(violence_score, min(1.0, red_ratio * 10))

                violence_label = map_prob_to_likelihood(violence_score)

            except Exception as e:
                logging.warning(f"YOLO error for {p.name}: {e}")


            rows.append({
                "ImagePath": str(p.resolve()),
                "Adult": adult_label,
                "Violence": violence_label,
                "Racy": racy_label
            })

    df = pd.DataFrame(rows, columns=["ImagePath","Adult","Violence","Racy"])
    # --- save to Excel without overwriting ---
    if os.path.exists(output_xlsx):
        # Read existing file
        existing_df = pd.read_excel(output_xlsx)
        df = pd.concat([existing_df, df], ignore_index=True)

    df.to_excel(output_xlsx, index=False)
    logging.info(f"Wrote {len(df)} rows to {output_xlsx}")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python local_safesearch.py <input_folder> <output_xlsx>")
        sys.exit(2)
    classify_folder(sys.argv[1], sys.argv[2])
