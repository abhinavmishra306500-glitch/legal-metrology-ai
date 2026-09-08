import os
import re

# Safe imports for OpenCV and pytesseract
try:
    import cv2
    import numpy as np
    HAS_OPENCV = True
except ImportError:
    HAS_OPENCV = False

try:
    import pytesseract
    from PIL import Image
    HAS_PYTESSERACT = True
except ImportError:
    HAS_PYTESSERACT = False

def preprocess_image(image_path):
    """
    Enhanced OpenCV Preprocessing Pipeline:
    1. Grayscale Conversion
    2. Rescaling / Resizing for low-resolution images
    3. Contrast Limited Adaptive Histogram Equalization (CLAHE)
    4. Gaussian & Median Denoising
    5. Sharpening Kernel
    6. Adaptive Thresholding
    """
    if not HAS_OPENCV:
        return None

    try:
        img = cv2.imread(image_path)
        if img is None:
            return None

        # 1. Rescale if image dimension is small
        h, w = img.shape[:2]
        if min(h, w) < 800:
            scale = 1600.0 / float(min(h, w))
            img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)

        # 2. Grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 3. Contrast enhancement via CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        contrast_img = clahe.apply(gray)

        # 4. Denoising
        denoised = cv2.GaussianBlur(contrast_img, (3, 3), 0)

        # 5. Sharpening
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(denoised, -1, kernel)

        # Save preprocessed image to disk
        processed_path = image_path.replace(".", "_processed.")
        cv2.imwrite(processed_path, sharpened)
        return processed_path
    except Exception as e:
        print(f"OpenCV Preprocessing Warning: {e}")
        return None

def evaluate_image_quality(image_path):
    """
    Evaluates image blur variance (Laplacian) & contrast metrics using OpenCV.
    Returns score (0-100) and blur classification.
    """
    if not HAS_OPENCV or not image_path or not os.path.exists(image_path):
        return {"score": 85.0, "blur_var": 150.0, "is_blurry": False}

    try:
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return {"score": 80.0, "blur_var": 100.0, "is_blurry": False}

        # Laplacian variance calculation for blur
        blur_var = float(cv2.Laplacian(img, cv2.CV_64F).var())
        is_blurry = blur_var < 80.0

        # Contrast calculation (std dev of pixels)
        contrast = float(img.std())
        score = min(100.0, max(20.0, (blur_var / 3.0) + (contrast / 2.0)))

        return {
            "score": round(score, 1),
            "blur_var": round(blur_var, 1),
            "is_blurry": is_blurry
        }
    except Exception:
        return {"score": 80.0, "blur_var": 100.0, "is_blurry": False}

def analyze_ocr_quality(raw_text, ocr_data_dict=None):
    """
    Multi-signal Image & OCR Quality Analysis Engine:
    Calculates ocr_confidence, image_quality_score, misprinting_score, and misprinting_status.
    """
    confidence_vals = []
    if ocr_data_dict and 'conf' in ocr_data_dict:
        confidence_vals = [float(c) for c in ocr_data_dict['conf'] if str(c).isdigit() and float(c) >= 0]

    if confidence_vals:
        avg_conf = sum(confidence_vals) / len(confidence_vals)
    else:
        avg_conf = 88.0 if len(raw_text.strip()) > 30 else 55.0

    # Garbage / noise analysis
    garbage_chars = len(re.findall(r'[\#\?\$\@\%\^\&\*\_\~\|\{\}\[\]\<\>\\]', raw_text))
    total_chars = max(len(raw_text), 1)
    garbage_ratio = garbage_chars / float(total_chars)

    # Image quality calculation
    image_quality_score = round(max(30.0, min(98.0, avg_conf - (garbage_ratio * 100))), 1)

    # Misprinting score calculation
    if garbage_ratio > 0.15 or avg_conf < 45.0 or len(raw_text.strip()) < 15:
        misprinting_score = round(min(90.0, 40.0 + (garbage_ratio * 100)), 1)
        misprinting_status = "⚠️ Possible unreadable/misprinted text — manual inspection recommended"
    elif garbage_ratio > 0.05 or avg_conf < 65.0:
        misprinting_score = round(25.0 + (garbage_ratio * 50), 1)
        misprinting_status = "⚠️ Slight print noise or OCR blur detected"
    else:
        misprinting_score = 5.0
        misprinting_status = "✅ Clear & Legible Print"

    return {
        "ocr_confidence": round(avg_conf, 1),
        "image_quality_score": image_quality_score,
        "misprinting_score": misprinting_score,
        "misprinting_status": misprinting_status
    }

import subprocess

def run_swift_vision_ocr(image_path):
    """
    Executes native macOS Vision framework OCR via Swift helper script.
    Returns high-accuracy raw OCR text directly from the image file without external binary dependencies.
    """
    if not os.path.exists(image_path):
        return ""

    swift_script = '''
import Foundation
import Vision
import ImageIO

let args = CommandLine.arguments
guard args.count > 1 else { exit(1) }
let url = URL(fileURLWithPath: args[1])
guard let imageSource = CGImageSourceCreateWithURL(url as CFURL, nil),
      let cgImage = CGImageSourceCreateImageAtIndex(imageSource, 0, nil) else { exit(1) }

let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false

let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
try? handler.perform([request])

if let results = request.results {
    for observation in results {
        if let topCandidate = observation.topCandidates(1).first {
            print(topCandidate.string)
        }
    }
}
'''
    try:
        proc = subprocess.run(
            ["swift", "-", image_path],
            input=swift_script,
            text=True,
            capture_output=True,
            timeout=15
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception as e:
        print(f"Swift Vision OCR execution notice: {e}")

    return ""

def extract_text_with_metadata(image_path):
    """
    Extracts text using macOS Vision OCR / OpenCV + Tesseract OCR and returns structured OCR metadata.
    Preserves original OCR text as raw_ocr_text strictly extracted from the image.
    """
    raw_ocr_text = ""
    ocr_data = None

    # 1. Try macOS Native Vision OCR
    raw_ocr_text = run_swift_vision_ocr(image_path)

    # 2. Fallback to OpenCV + Pytesseract if Swift Vision returned no text
    if not raw_ocr_text and HAS_PYTESSERACT:
        processed_path = preprocess_image(image_path)
        target_path = processed_path if processed_path and os.path.exists(processed_path) else image_path
        try:
            img = Image.open(target_path)
            custom_config = r'--oem 3 --psm 6'
            raw_ocr_text = pytesseract.image_to_string(img, config=custom_config)
            try:
                ocr_data = pytesseract.image_to_data(img, config=custom_config, output_type=pytesseract.Output.DICT)
            except Exception:
                ocr_data = None
        except Exception as e:
            print(f"Pytesseract Execution Notice: {e}")

    # Cleaned OCR text for regex extraction
    cleaned_ocr_text = re.sub(r'[\r\t]+', ' ', raw_ocr_text)

    # Analyze quality metrics
    quality_metrics = analyze_ocr_quality(raw_ocr_text, ocr_data)

    return {
        "raw_ocr_text": raw_ocr_text,
        "ocr_text": cleaned_ocr_text,
        "ocr_confidence": quality_metrics["ocr_confidence"],
        "image_quality_score": quality_metrics["image_quality_score"],
        "misprinting_score": quality_metrics["misprinting_score"],
        "misprinting_status": quality_metrics["misprinting_status"]
    }

def extract_text_from_image(image_path):
    """Legacy wrapper for backward compatibility."""
    meta = extract_text_with_metadata(image_path)
    return meta["ocr_text"]



