import sys
import os
import cv2
import torch
from torchvision import models
from PIL import Image, ImageChops

def main():
    if len(sys.argv) < 2:
        return

    img_path = sys.argv[1]
    expected_cat = sys.argv[2].strip().lower() if len(sys.argv) > 2 else ""

    # 1. Image Processing (OpenCV Laplacian Sharpness + Error Level Analysis)
    img_cv = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    if img_cv is None:
        print("IMAGE_VERDICT=Error reading image")
        return

    blur_score = float(cv2.Laplacian(img_cv, cv2.CV_64F).var())

    orig = Image.open(img_path).convert("RGB")
    temp_jpg = img_path + "_ela_temp.jpg"
    orig.save(temp_jpg, "JPEG", quality=90)
    resaved = Image.open(temp_jpg)
    ela_diff = ImageChops.difference(orig, resaved)
    max_diff = max([ex[1] for ex in ela_diff.getextrema()])
    resaved.close()
    if os.path.exists(temp_jpg):
        os.remove(temp_jpg)

    # 2. Deep Learning (Pretrained MobileNetV2 CNN)
    weights = models.MobileNet_V2_Weights.DEFAULT
    model = models.mobilenet_v2(weights=weights).eval()
    preprocess = weights.transforms()

    batch = preprocess(orig).unsqueeze(0)
    with torch.no_grad():
        probs = model(batch).squeeze(0).softmax(0)
        top_id = probs.argmax().item()
        conf = probs[top_id].item() * 100.0
        label = weights.meta["categories"][top_id]

    category_match = "Not Specified"
    if expected_cat:
        if expected_cat in label.lower() or label.lower() in expected_cat:
            category_match = "Matched"
        else:
            category_match = f"Mismatch (Expected '{expected_cat}')"

    status = "Authentic Photo"
    if blur_score < 75.0:
        status = "Flagged: Blurry / Low-Res Screenshot"
    elif max_diff > 70:
        status = "Flagged: Possible Photoshop / ELA Anomaly"

    print(f"BLUR_SCORE={blur_score:.1f}")
    print(f"ELA_SCORE={max_diff}")
    print(f"DETECTED_OBJECT={label} ({conf:.1f}%)")
    print(f"CATEGORY_MATCH={category_match}")
    print(f"IMAGE_VERDICT={status}")

if __name__ == "__main__":
    main()

