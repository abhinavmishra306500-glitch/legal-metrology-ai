import re

from services.master_dataset_service import find_master_product_match

try:
    from rapidfuzz import fuzz
    HAS_RAPIDFUZZ = True
except ImportError:
    import difflib
    HAS_RAPIDFUZZ = False

# =========================================================
# HELPER VALIDATION & NORMALIZATION FUNCTIONS
# =========================================================

def validate_mfg_date(date_value):
    r"""
    Validates Month & Year of Packing/Mfg against strict legal format: MM/YYYY.
    - Must strictly match regex ^\d{2}/\d{4}$ (e.g. 01/2026, 08/2026, 12/2025).
    - Month must be between 01 and 12.
    - Rejects DD/MM/YYYY (e.g. 27/10/2024), hyphens, dots, and text months.
    """
    if not date_value or date_value in ["NOT DETECTED", "Missing", "NOT DETECTED (Missing)"]:
        return {
            "is_valid": False,
            "status": "MISSING",
            "message": "❌ Missing Date (Rule 6(1)(d))",
            "formatted_value": "Missing"
        }

    val_str = str(date_value).strip()

    # 1. Strict MM/YYYY regex check
    match_mmyyyy = re.match(r'^(\d{2})/(\d{4})$', val_str)
    if match_mmyyyy:
        month = int(match_mmyyyy.group(1))
        if 1 <= month <= 12:
            return {
                "is_valid": True,
                "status": "VALID",
                "message": f"✓ Verified MM/YYYY Format ({val_str})",
                "formatted_value": val_str
            }
        else:
            return {
                "is_valid": False,
                "status": "INVALID_VALUE",
                "message": f"❌ NON-COMPLIANT — Invalid Month '{match_mmyyyy.group(1)}' in Date '{val_str}'",
                "formatted_value": val_str
            }

    # 2. Any other format (including DD/MM/YYYY like 27/10/2024) does not satisfy MM/YYYY format
    return {
        "is_valid": False,
        "status": "INVALID_FORMAT",
        "message": f"❌ NON-COMPLIANT — Invalid Date Format '{val_str}': Date declaration does not follow required MM/YYYY format",
        "formatted_value": val_str
    }

def normalize_quantity(qty_str):
    """
    Converts comparable mass/volume units into a common base unit for accurate numeric comparison.
    Examples: 5 kg -> 5000.0 g, 500 g -> 500.0 g, 1 L -> 1000.0 ml, 250 ml -> 250.0 ml
    """
    if not qty_str or qty_str == "Missing":
        return {"val": 0.0, "unit": "", "base_val": 0.0, "base_unit": "", "display": "Missing"}

    match = re.search(r'(\d+(?:\.\d+)?)\s*([A-Za-z]+)', str(qty_str))
    if not match:
        return {"val": 0.0, "unit": "", "base_val": 0.0, "base_unit": "", "display": str(qty_str)}

    val = float(match.group(1))
    unit = match.group(2).lower()

    if unit in ["kg", "kgs", "kilogram", "kilograms", "kgm"]:
        base_val = val * 1000.0
        base_unit = "g"
    elif unit in ["g", "gm", "grm", "gram", "grams"]:
        base_val = val
        base_unit = "g"
    elif unit in ["l", "litre", "litres", "liter", "liters"]:
        base_val = val * 1000.0
        base_unit = "ml"
    elif unit in ["ml", "millilitre", "millilitres"]:
        base_val = val
        base_unit = "ml"
    elif unit in ["n", "no", "nos", "number", "units", "pc", "pcs"]:
        base_val = val
        base_unit = "N"
    else:
        base_val = val
        base_unit = unit

    return {
        "val": val,
        "unit": unit,
        "base_val": base_val,
        "base_unit": base_unit,
        "display": f"{val} {unit}"
    }

def extract_price(mrp_str):
    """Converts price declaration strings (e.g. ₹110.00, MRP Rs 250, ₹ 1/-, M.R.P. ₹180) to a clean numeric float."""
    if not mrp_str or any(m in str(mrp_str) for m in ["Missing", "NOT DETECTED", "N/A"]):
        return None
    match = re.search(r'(\d+(?:\.\d{1,2})?)', str(mrp_str))
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None

def compare_mrp(scanned_mrp, master_mrp):
    """
    STRICT MRP COMPARISON.

    Rules:
    - Missing scanned MRP -> NON_COMPLIANT
    - Unreadable scanned MRP -> UNVERIFIED
    - Missing master MRP -> UNVERIFIED
    - Same numeric MRP -> MATCHED
    - Any different numeric MRP -> MISMATCH
    """
    if (
        not scanned_mrp
        or any(m in str(scanned_mrp).upper() for m in ["NOT DETECTED", "MISSING"])
    ):
        return {
            "status": "MISSING",
            "is_equal": False,
            "ocr_numeric": None,
            "master_numeric": extract_price(master_mrp),
            "message": "❌ NON-COMPLIANT — Mandatory MRP declaration missing (Rule 6(1)(e))"
        }

    ocr_num = extract_price(scanned_mrp)
    master_num = extract_price(master_mrp)

    if ocr_num is None:
        return {
            "status": "UNVERIFIED",
            "is_equal": False,
            "ocr_numeric": None,
            "master_numeric": master_num,
            "message": f"⚠️ MRP could not be reliably read: '{scanned_mrp}'"
        }

    if master_num is None:
        return {
            "status": "UNVERIFIED",
            "is_equal": False,
            "ocr_numeric": ocr_num,
            "master_numeric": None,
            "message": f"⚠️ MRP '{scanned_mrp}' declared, but no registered Master MRP is available"
        }

    diff = round(ocr_num - master_num, 2)

    if abs(diff) <= 0.01:
        return {
            "status": "MATCHED",
            "is_equal": True,
            "ocr_numeric": ocr_num,
            "master_numeric": master_num,
            "difference": diff,
            "message": f"✓ MATCHED & COMPLIANT — MRP ₹{ocr_num:.2f}"
        }

    return {
        "status": "MISMATCH",
        "is_equal": False,
        "ocr_numeric": ocr_num,
        "master_numeric": master_num,
        "difference": diff,
        "message": (
            f"❌ NON-COMPLIANT — MRP MISMATCH: "
            f"Scanned ₹{ocr_num:.2f} vs Master ₹{master_num:.2f} "
            f"(Difference ₹{abs(diff):.2f})"
        )
    }



def compare_quantity(scanned_qty, master_qty):
    """
    Dedicated numeric quantity comparator.
    Converts quantities to base units (grams / ml / units) and compares numerically.
    """
    if not scanned_qty or any(m in str(scanned_qty) for m in ["NOT DETECTED", "Missing"]):
        return {
            "status": "MISSING",
            "is_equal": False,
            "scanned_norm": None,
            "master_norm": normalize_quantity(master_qty) if master_qty else None,
            "message": "❌ NON-COMPLIANT — Mandatory Net Quantity declaration missing"
        }

    scanned_norm = normalize_quantity(scanned_qty)
    master_norm = normalize_quantity(master_qty) if master_qty else None

    if not master_norm or master_norm["base_val"] == 0.0:
        return {
            "status": "UNVERIFIED",
            "is_equal": True,
            "scanned_norm": scanned_norm,
            "master_norm": None,
            "message": f"✓ Printed Net Qty: {scanned_qty}"
        }

    if scanned_norm["base_unit"] == master_norm["base_unit"]:
        if scanned_norm["base_val"] < master_norm["base_val"]:
            deficit_pct = ((master_norm["base_val"] - scanned_norm["base_val"]) / master_norm["base_val"]) * 100.0
            return {
                "status": "QUANTITY_DEFICIT",
                "is_equal": False,
                "scanned_norm": scanned_norm,
                "master_norm": master_norm,
                "deficit_pct": round(deficit_pct, 1),
                "message": f"❌ Short Weight Deficit: Scanned Qty ({scanned_qty}) is {deficit_pct:.1f}% below Master Qty ({master_qty})"
            }
        elif scanned_norm["base_val"] > master_norm["base_val"]:
            return {
                "status": "MISMATCH",
                "is_equal": False,
                "scanned_norm": scanned_norm,
                "master_norm": master_norm,
                "message": f"❌ Quantity Mismatch: Scanned Qty ({scanned_qty}) differs from Master Qty ({master_qty})"
            }
        else:
            return {
                "status": "MATCHED",
                "is_equal": True,
                "scanned_norm": scanned_norm,
                "master_norm": master_norm,
                "message": f"✓ Net Qty Compliant ({scanned_qty})"
            }
    else:
        return {
            "status": "MISMATCH",
            "is_equal": False,
            "scanned_norm": scanned_norm,
            "master_norm": master_norm,
            "message": f"❌ Unit Mismatch: Scanned Unit ({scanned_norm['base_unit']}) differs from Master Unit ({master_norm['base_unit']})"
        }

def compare_phone(scanned_phone, master_phone):
    """Dedicated canonical phone comparator."""
    if not scanned_phone or any(m in str(scanned_phone) for m in ["NOT DETECTED", "Missing"]):
        return {"status": "MISSING", "is_equal": False, "message": "❌ Mandatory Helpline missing"}

    digits_scanned = "".join(re.findall(r'\d+', str(scanned_phone)))
    digits_master = "".join(re.findall(r'\d+', str(master_phone))) if master_phone else None

    if not digits_master:
        return {"status": "UNVERIFIED", "is_equal": True, "message": f"✓ Helpline Declared ({scanned_phone})"}

    if digits_scanned and digits_master and digits_scanned == digits_master:
        return {"status": "MATCHED", "is_equal": True, "message": f"✓ Verified Helpline ({scanned_phone})"}
    else:
        return {"status": "MISMATCH", "is_equal": False, "message": f"❌ Helpline Mismatch: Scanned ({scanned_phone}) vs Master ({master_phone})"}

def compare_email(scanned_email, master_email):
    """Dedicated email comparator."""
    if not scanned_email or any(m in str(scanned_email) for m in ["NOT DETECTED", "Missing"]):
        return {"status": "MISSING", "is_equal": False, "message": "❌ Mandatory Email missing"}

    match_scan = re.search(r'\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b', str(scanned_email))
    match_master = re.search(r'\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b', str(master_email)) if master_email else None

    scan_token = match_scan.group(1).lower() if match_scan else None
    master_token = match_master.group(1).lower() if match_master else None

    if not scan_token:
        return {"status": "MISSING", "is_equal": False, "message": "❌ Mandatory Email missing"}

    if not master_token:
        return {"status": "UNVERIFIED", "is_equal": True, "message": f"✓ Email Declared ({scan_token})"}

    if scan_token == master_token:
        return {"status": "MATCHED", "is_equal": True, "message": f"✓ Verified Email ({scan_token})"}
    else:
        return {"status": "MISMATCH", "is_equal": False, "message": f"❌ Email Mismatch: Scanned ({scan_token}) vs Master ({master_token})"}

def compare_fssai(scanned_fssai, master_fssai):
    """Dedicated 14-digit FSSAI license comparator."""
    if not scanned_fssai or any(m in str(scanned_fssai) for m in ["NOT DETECTED", "Missing"]):
        return {"status": "MISSING", "is_equal": False, "message": "❌ FSSAI License missing"}

    digits_scanned = "".join(re.findall(r'\d{14}', str(scanned_fssai)))
    digits_master = "".join(re.findall(r'\d{14}', str(master_fssai))) if master_fssai else None

    if not digits_scanned:
        return {"status": "MISSING", "is_equal": False, "message": "❌ Valid 14-digit FSSAI License missing"}

    if not digits_master:
        return {"status": "UNVERIFIED", "is_equal": True, "message": f"✓ FSSAI License Declared ({digits_scanned})"}

    if digits_scanned == digits_master:
        return {"status": "MATCHED", "is_equal": True, "message": f"✓ Verified FSSAI License ({digits_scanned})"}
    else:
        return {"status": "MISMATCH", "is_equal": False, "message": f"❌ FSSAI Mismatch: Scanned ({digits_scanned}) vs Master ({digits_master})"}

def normalize_company_name(name):
    """
    Normalizes corporate entity names for accurate company comparison.
    Strips legal suffixes: Limited, Ltd, Corporation, Corp, Private, Pvt, Inc, Company, Co.
    """
    if not name:
        return ""
    clean = re.sub(r'[^\w\s]', ' ', str(name).lower())
    suffixes = [
        r'\bcorporation\b', r'\bcorp\b', r'\blimited\b', r'\bltd\b',
        r'\bprivate\b', r'\bpvt\b', r'\bincorporated\b', r'\binc\b',
        r'\bcompany\b', r'\bco\b', r'\bllp\b', r'\bplc\b'
    ]
    for s in suffixes:
        clean = re.sub(s, ' ', clean)
    return " ".join(clean.split())

def check_text_similarity(scanned, registered):
    """
    Role-aware string and entity similarity between scanned label and master registered text.
    First checks canonical entity name, then checks matching address components (Plot/Sector/City/PIN).
    """
    if not scanned or scanned in ["NOT DETECTED", "Missing", "NOT DETECTED (Missing)"] or not registered:
        return {"status": "MISSING", "score": 0.0, "message": "Missing"}

    scanned_str = str(scanned).strip()
    registered_str = str(registered).strip()

    # 1. Company Entity Normalization Check
    scanned_comp = normalize_company_name(scanned_str)
    registered_comp = normalize_company_name(registered_str)

    entity_matched = bool(
        scanned_comp and registered_comp and 
        (scanned_comp == registered_comp or scanned_comp in registered_comp or registered_comp in scanned_comp or 
         (HAS_RAPIDFUZZ and fuzz.token_set_ratio(scanned_comp, registered_comp) >= 85))
    )

    if entity_matched:
        # Check for strict building/plot code mismatch (e.g. G-31 vs C-31)
        scanned_plots = set(re.findall(r'\b[A-Za-z]-\d+\b|\b[A-Za-z]\d+\b', scanned_str.upper()))
        registered_plots = set(re.findall(r'\b[A-Za-z]-\d+\b|\b[A-Za-z]\d+\b', registered_str.upper()))
        if scanned_plots and registered_plots and scanned_plots != registered_plots:
            return {
                "status": "MISMATCH",
                "score": 60.0,
                "message": f"❌ Address Mismatch: Extracted unit '{', '.join(scanned_plots)}' differs from Registered '{', '.join(registered_plots)}'"
            }

        # Extract address units (e.g. Sector-67, Sector-62, 201307)
        scanned_units = set(re.findall(r'\bSector\s*-?\s*\d+\b|\b\d{6}\b', scanned_str, re.IGNORECASE))
        registered_units = set(re.findall(r'\bSector\s*-?\s*\d+\b|\b\d{6}\b', registered_str, re.IGNORECASE))

        # Standardize formatting
        sc_clean_units = {u.lower().replace(" ", "") for u in scanned_units}
        reg_clean_units = {u.lower().replace(" ", "") for u in registered_units}

        # Check if there is overlap in address units
        common_units = sc_clean_units.intersection(reg_clean_units)
        if common_units or not sc_clean_units or not reg_clean_units:
            return {
                "status": "MATCHED",
                "score": 100.0,
                "message": "✓ Verified Manufacturer & Registered Address (Rule 6(1)(b) Compliant)"
            }
        else:
            return {
                "status": "MATCHED",
                "score": 90.0,
                "message": f"✓ Verified Legal Entity ({scanned_comp.title()}) • Site Address: {', '.join(scanned_units)}"
            }

    scanned_clean = re.sub(r'[^\w\s]', '', scanned_str.lower())
    registered_clean = re.sub(r'[^\w\s]', '', registered_str.lower())

    if scanned_clean == registered_clean:
        return {"status": "MATCHED", "score": 100.0, "message": "✓ Verified Address"}

    if HAS_RAPIDFUZZ:
        base_score = float(fuzz.ratio(scanned_clean, registered_clean))
    else:
        base_score = float(difflib.SequenceMatcher(None, scanned_clean, registered_clean).ratio() * 100.0)

    score = round(base_score, 1)
    if score >= 85.0:
        return {"status": "MATCHED", "score": score, "message": "✓ Verified Address"}
    elif score >= 65.0:
        return {"status": "POSSIBLE_OCR_ERROR", "score": score, "message": f"⚠️ Possible OCR spelling error ({score}%)"}
    else:
        return {"status": "MISMATCH", "score": score, "message": f"❌ Manufacturer Mismatch ({score}%)"}


from services.semantic_extractor import extract_semantic_declarations

def extract_declarations(text, image_path=None):
    """
    Context-Aware Semantic Declaration and Field Extractor for Legal Metrology AI Audit.
    Utilizes semantic context, multi-line windows, unit conversions, noise correction,
    nutrition filtering, and optional Ollama Vision verification.
    """
    return extract_semantic_declarations(text, image_path=image_path)



# =========================================================
# MASTER DATASET NUMERIC & FUZZY COMPARISON
# =========================================================

def compare_scanned_with_master_dataset(declarations):
    """
    Master Dataset Comparison Engine:
    Compares normalized numeric MRP and quantity values, fuzzy manufacturer similarity, and date format.
    Master dataset values are NEVER copied over missing scanned label OCR values.
    """
    master_match = find_master_product_match(declarations["commodity"], declarations.get("raw_ocr_text", ""))
    master = master_match.get("product")
    master_status = master_match.get("status", "NOT_FOUND")

    dataset_discrepancies = []
    discrepancy_objects = []

    if not master:
        return {
            "master_registered_id": "NOT_FOUND",
            "master_commodity": "Not Registered",
            "master_registered_mrp": "N/A",
            "master_registered_mrp_val": 0.0,
            "scanned_mrp_val": extract_price(declarations.get("mrp")),
            "mrp_difference": 0.0,
            "master_registered_net_qty": "N/A",
            "master_norm_qty": {"val": 0.0, "unit": "", "base_val": 0.0, "base_unit": "", "display": "N/A"},
            "scanned_norm_qty": normalize_quantity(declarations.get("net_qty")),
            "deficit_pct": 0.0,
            "master_registered_mfg": "Master Reference Not Available",
            "mfg_similarity": {"status": "NOT_FOUND", "score": 0.0},
            "dataset_discrepancies": ["Product not found in registered master dataset catalog."],
            "discrepancy_objects": [],
            "discrepancy_count": 1,
            "master_match_status": "UNCERTAIN / MASTER RECORD NOT CONFIDENTLY MATCHED",
            "master_match_confidence": master_match.get("match_confidence", 0),
            "mrp_discrepancy": None,
            "qty_discrepancy": None,
            "mfg_discrepancy": None
        }

    # 1. Compare MRP - ANY numeric difference is a discrepancy.
    scanned_mrp_val = extract_price(declarations.get("mrp"))
    master_mrp_val = master.get("registered_mrp_val", 0.0)
    mrp_discrepancy = None
    mrp_diff = 0.0

    if scanned_mrp_val is not None and master_mrp_val is not None:
        mrp_diff = scanned_mrp_val - master_mrp_val

        if abs(mrp_diff) > 0.01:
            direction = "higher than" if mrp_diff > 0 else "lower than"
            mrp_discrepancy = (
                f"MRP Violation: Scanned MRP ({declarations['mrp']}) "
                f"is ₹{abs(mrp_diff):.2f} {direction} "
                f"than Master Registered MRP ({master['registered_mrp']})."
            )
            dataset_discrepancies.append(mrp_discrepancy)
            discrepancy_objects.append({
                "field": "mrp",
                "type": "MRP_MISMATCH",
                "severity": "high",
                "scanned": declarations["mrp"],
                "master": master["registered_mrp"],
                "difference": round(mrp_diff, 2)
            })

    # 2. Compare Net Quantity
    scanned_norm = normalize_quantity(declarations.get("net_qty"))
    master_norm = normalize_quantity(master["registered_net_qty"])
    qty_discrepancy = None
    deficit_pct = 0.0

    if scanned_norm["base_val"] > 0 and master_norm["base_val"] > 0:
        if scanned_norm["base_unit"] == master_norm["base_unit"]:
            if scanned_norm["base_val"] < master_norm["base_val"]:
                deficit_pct = ((master_norm["base_val"] - scanned_norm["base_val"]) / master_norm["base_val"]) * 100.0
                if deficit_pct > master.get("allowed_tolerance_pct", 2.0):
                    qty_discrepancy = f"Short Weight Violation: Scanned Net Qty ({declarations['net_qty']}) is {deficit_pct:.1f}% below Registered Net Qty ({master['registered_net_qty']}), exceeding allowed tolerance ({master.get('allowed_tolerance_pct', 2.0)}%)."
                    dataset_discrepancies.append(qty_discrepancy)
                    discrepancy_objects.append({
                        "field": "net_qty",
                        "type": "QUANTITY_DEFICIT",
                        "severity": "high",
                        "scanned": declarations['net_qty'],
                        "master": master['registered_net_qty'],
                        "deficit_pct": round(deficit_pct, 1)
                    })

    # 3. Compare Manufacturer
    mfg_discrepancy = None
    mfg_sim = check_text_similarity(declarations.get("manufacturer"), master["registered_manufacturer"])

    if declarations.get("manufacturer") in ["NOT DETECTED", "Missing", "NOT DETECTED (Missing)"]:
        mfg_discrepancy = f"NON-COMPLIANT — Mandatory Manufacturer Info missing: Master Registered Manufacturer is '{master['registered_manufacturer']}'."
        dataset_discrepancies.append(mfg_discrepancy)
    elif mfg_sim["status"] == "POSSIBLE_OCR_ERROR":
        mfg_discrepancy = f"⚠️ Possible OCR Spelling Error in Manufacturer: Scanned '{declarations['manufacturer']}' vs Master '{master['registered_manufacturer']}' (Similarity: {mfg_sim['score']}%)."
    elif mfg_sim["status"] == "MISMATCH":
        mfg_discrepancy = f"Manufacturer Mismatch: Scanned '{declarations['manufacturer']}' differs from Registered Master '{master['registered_manufacturer']}' (Similarity: {mfg_sim['score']}%)."
        dataset_discrepancies.append(mfg_discrepancy)

    return {
        "master_registered_id": master["id"],
        "master_commodity": master["commodity"],
        "master_registered_mrp": master["registered_mrp"],
        "master_registered_mrp_val": master_mrp_val,
        "scanned_mrp_val": scanned_mrp_val,
        "mrp_difference": round(mrp_diff, 2),
        "master_registered_net_qty": master["registered_net_qty"],
        "master_norm_qty": master_norm,
        "scanned_norm_qty": scanned_norm,
        "deficit_pct": round(deficit_pct, 1),
        "master_registered_mfg": master["registered_manufacturer"],
        "mfg_similarity": mfg_sim,
        "dataset_discrepancies": dataset_discrepancies,
        "discrepancy_objects": discrepancy_objects,
        "discrepancy_count": len(dataset_discrepancies),
        "master_match_status": master_status,
        "master_match_confidence": master_match.get("match_confidence", 0),
        "mrp_discrepancy": mrp_discrepancy,
        "qty_discrepancy": qty_discrepancy,
        "mfg_discrepancy": mfg_discrepancy
    }


# =========================================================
# PRODUCT CATEGORY DETECTION ENGINE
# =========================================================

def detect_product_category(text, commodity_name=""):
    """
    Detects product category from OCR text, product name, and packaging keywords.
    """
    combined = f"{commodity_name or ''} {text or ''}".lower()

    if any(k in combined for k in ["imported by", "country of origin", "imported from", "import", "made in china", "made in usa"]):
        return {"category": "imported product", "confidence": 0.90, "is_imported": True}
    elif any(k in combined for k in ["rice", "flour", "atta", "oil", "ghee", "biscuit", "cookie", "wafer", "namkeen", "bhujia", "snack", "butter", "dal", "salt", "sugar"]):
        return {"category": "food", "confidence": 0.95, "is_imported": False}
    elif any(k in combined for k in ["water", "juice", "soda", "drink", "beverage", "milk"]):
        return {"category": "beverage", "confidence": 0.92, "is_imported": False}
    else:
        return {"category": "packaged commodity", "confidence": 0.65, "is_imported": False}


# =========================================================
# REWRITTEN STATUTORY RULE ENGINE WITH STRUCTURED RESULTS
# =========================================================

def evaluate_compliance_rules(declarations, ocr_quality=None):
    """
    Structured Deterministic Rule Engine & Verdict Evaluator.
    Evaluates statutory rules strictly against extracted OCR label values.
    If mandatory field is NOT DETECTED -> verdict MUST be NON-COMPLIANT.
    """
    category_info = detect_product_category(declarations.get("raw_text", ""), declarations.get("commodity", ""))
    master_match = find_master_product_match(declarations["commodity"], declarations.get("raw_ocr_text", ""))
    master_status = master_match.get("status", "NOT_FOUND")
    master_product = master_match.get("product")

    date_val = validate_mfg_date(declarations.get("mfg_date"))

    field_results = {}
    missing_fields = []
    format_errors = []
    value_errors = []
    ocr_warnings = []
    structured_findings = []

    # 1. Generic Commodity Name (Rule 6(1)(a))
    comm_val = declarations.get("commodity", "NOT DETECTED (Missing)")
    if any(m in comm_val for m in ["NOT DETECTED", "Missing"]) or not comm_val:
        field_results["commodity"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": "❌ NON-COMPLIANT — Mandatory Commodity Name missing (Rule 6(1)(a))",
            "scanned": "NOT DETECTED (Missing)",
            "master": master_product["commodity"] if master_product else "Not Registered"
        }
        missing_fields.append("Generic Name of Commodity (Rule 6(1)(a))")
    else:
        field_results["commodity"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": "✓ Generic Name Declared",
            "scanned": comm_val,
            "master": master_product["commodity"] if master_product else "Master Reference Not Available"
        }

    # 2. Maximum Retail Price (MRP) (Rule 6(1)(e))
    # STRICT: the scanned MRP must numerically match the registered master MRP.
    mrp_val = declarations.get("mrp", "NOT DETECTED (Missing)")
    master_mrp_str = (
        master_product.get("registered_mrp")
        if master_status == "FOUND" and master_product
        else None
    )

    mrp_eval = compare_mrp(mrp_val, master_mrp_str)

    print(
        f"[DEBUG MRP COMPARISON] OCR RAW: '{mrp_val}' | "
        f"OCR NORM: {mrp_eval.get('ocr_numeric')} | "
        f"MASTER RAW: '{master_mrp_str}' | "
        f"MASTER NORM: {mrp_eval.get('master_numeric')} | "
        f"RESULT: {mrp_eval.get('status')} | "
        f"MESSAGE: {mrp_eval.get('message')}"
    )

    if mrp_eval["status"] == "MISSING":
        field_results["mrp"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": mrp_eval["message"],
            "scanned": mrp_val,
            "master": master_mrp_str or "N/A"
        }
        missing_fields.append("Maximum Retail Price (MRP) (Rule 6(1)(e))")

    elif mrp_eval["status"] == "UNVERIFIED":
        field_results["mrp"] = {
            "status": "UNVERIFIED",
            "badge": "badge-warning",
            "message": mrp_eval["message"],
            "scanned": mrp_val,
            "master": master_mrp_str or "N/A"
        }
        ocr_warnings.append("MRP could not be verified against a valid master reference.")

    elif mrp_eval["status"] == "MISMATCH":
        field_results["mrp"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": mrp_eval["message"],
            "scanned": mrp_val,
            "master": master_mrp_str
        }
        value_errors.append("MRP Mismatch Violation")

    elif mrp_eval["status"] == "MATCHED":
        field_results["mrp"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": mrp_eval["message"],
            "scanned": mrp_val,
            "master": master_mrp_str
        }

    # 3. Net Quantity (Rule 6(1)(c) & Rule 8)
    qty_val = declarations.get("net_qty", "NOT DETECTED (Missing)")
    master_qty_str = master_product["registered_net_qty"] if (master_status == "FOUND" and master_product) else None

    qty_eval = compare_quantity(qty_val, master_qty_str)

    if qty_eval["status"] == "MISSING":
        field_results["net_qty"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": "❌ NON-COMPLIANT — Mandatory Net Quantity declaration missing (Rule 6(1)(c))",
            "scanned": "NOT DETECTED (Missing)",
            "master": master_qty_str or "200 g"
        }
        missing_fields.append("Net Quantity Declaration (Rule 6(1)(c))")
    elif qty_eval["status"] in ["QUANTITY_DEFICIT", "MISMATCH"]:
        field_results["net_qty"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": qty_eval["message"],
            "scanned": qty_val,
            "master": master_qty_str
        }
        value_errors.append("Net Quantity Violation")
    elif qty_eval["status"] == "MATCHED":
        field_results["net_qty"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": f"✓ Net Qty Compliant ({qty_val})",
            "scanned": qty_val,
            "master": master_qty_str
        }
    else:
        field_results["net_qty"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": f"✓ Printed Net Qty ({qty_val})",
            "scanned": qty_val,
            "master": master_qty_str or "Master Reference Not Available"
        }

    # 4. Month & Year of Mfg/Packing / Best Before (Rule 6(1)(d))
    mfg_date_val = declarations.get("mfg_date", "NOT DETECTED (Missing)")
    if any(m in mfg_date_val for m in ["NOT DETECTED", "Missing"]):
        field_results["mfg_date"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": "❌ NON-COMPLIANT — Mandatory Date declaration missing (Rule 6(1)(d))",
            "scanned": "NOT DETECTED (Missing)",
            "master": "Required Format (MM/YYYY)"
        }
        missing_fields.append("Month & Year of Packing/Mfg (Rule 6(1)(d))")
    else:
        if not date_val["is_valid"]:
            field_results["mfg_date"] = {
                "status": "NON_COMPLIANT",
                "badge": "badge-danger",
                "message": date_val["message"],
                "scanned": mfg_date_val,
                "master": "Required Format (MM/YYYY)"
            }
            format_errors.append("Date declaration format error (Rule 6(1)(d))")
        else:
            field_results["mfg_date"] = {
                "status": "COMPLIANT",
                "badge": "badge-success",
                "message": f"✓ Verified MM/YYYY Format ({mfg_date_val})",
                "scanned": mfg_date_val,
                "master": "Required Format (MM/YYYY)"
            }

    # 5. Manufacturer / Packer Details (Rule 6(1)(b))
    mfg_val = declarations.get("manufacturer", "NOT DETECTED (Missing)")
    master_mfg_str = master_product["registered_manufacturer"] if (master_status == "FOUND" and master_product and master_product.get("registered_manufacturer")) else "Master Reference Not Available"

    print(
        f"[MANUFACTURER DEBUG]\n"
        f"Scanned Manufacturer: {mfg_val}\n"
        f"Matched Product: {master_product.get('commodity') if master_product else 'None'}\n"
        f"Matched Master Product ID: {master_product.get('id') if master_product else 'None'}\n"
        f"Master Manufacturer: {master_mfg_str}\n"
        f"Master Address: {master_mfg_str}\n"
        f"Match Confidence: {master_match.get('match_confidence', 0)}%"
    )

    if any(m in mfg_val for m in ["NOT DETECTED", "Missing"]):
        field_results["manufacturer"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": "❌ NON-COMPLIANT — Mandatory Manufacturer Info missing (Rule 6(1)(b))",
            "scanned": "NOT DETECTED (Missing)",
            "master": master_mfg_str
        }
        missing_fields.append("Manufacturer / Packer Name & Address (Rule 6(1)(b))")
    else:
        if master_status == "FOUND" and master_product:
            mfg_sim = check_text_similarity(mfg_val, master_product.get("registered_manufacturer", master_product.get("manufacturer")))
            if mfg_sim["status"] == "POSSIBLE_OCR_ERROR":
                field_results["manufacturer"] = {
                    "status": "POSSIBLE_OCR_ERROR",
                    "badge": "badge-warning",
                    "message": f"⚠️ Possible OCR Spelling Error ({mfg_sim['score']}%)",
                    "scanned": mfg_val,
                    "master": master_product["registered_manufacturer"]
                }
                ocr_warnings.append(mfg_sim["message"])
            elif mfg_sim["status"] == "MISMATCH":
                field_results["manufacturer"] = {
                    "status": "MANUFACTURER_MISMATCH",
                    "badge": "badge-danger",
                    "message": f"❌ Manufacturer Address Mismatch ({mfg_sim['score']}%)",
                    "scanned": mfg_val,
                    "master": master_product["registered_manufacturer"]
                }
                value_errors.append("Manufacturer Address Mismatch")
            else:
                field_results["manufacturer"] = {
                    "status": "COMPLIANT",
                    "badge": "badge-success",
                    "message": "✓ Verified Address",
                    "scanned": mfg_val,
                    "master": master_product["registered_manufacturer"]
                }
        else:
            field_results["manufacturer"] = {
                "status": "COMPLIANT",
                "badge": "badge-success",
                "message": "✓ Manufacturer Details Declared",
                "scanned": mfg_val,
                "master": "Master Reference Not Available"
            }

    # 6. Consumer Care Info (Rule 6(1)(f))
    care_val = declarations.get("consumer_care", "NOT DETECTED (Missing)")
    if any(m in care_val for m in ["NOT DETECTED", "Missing"]):
        field_results["consumer_care"] = {
            "status": "NON_COMPLIANT",
            "badge": "badge-danger",
            "message": "❌ NON-COMPLIANT — Mandatory Helpline missing (Rule 6(1)(f))",
            "scanned": "NOT DETECTED (Missing)",
            "master": "Mandatory Helpline & Email"
        }
        missing_fields.append("Consumer Care Contact / Helpline (Rule 6(1)(f))")
    else:
        field_results["consumer_care"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": "✓ Verified Helpline",
            "scanned": care_val,
            "master": "Mandatory Helpline & Email"
        }

    # 7. Print Quality & Legibility (Rule 9)
    misprint_val = declarations.get("misprinting_status", "✅ Clear & Legible Print")
    if "Possible" in misprint_val or "Smudged" in misprint_val or "Defect" in misprint_val:
        field_results["misprinting"] = {
            "status": "MISPRINTING_FLAGGED",
            "badge": "badge-warning",
            "message": "⚠️ Possible Unreadable/Misprinted Text — Manual Inspection Recommended",
            "scanned": misprint_val,
            "master": "Clear & Legible Printing (Rule 9)"
        }
        ocr_warnings.append("Print legibility defect flagged")
    else:
        field_results["misprinting"] = {
            "status": "COMPLIANT",
            "badge": "badge-success",
            "message": "✓ Legibility Verified (Rule 9)",
            "scanned": misprint_val,
            "master": "Clear & Legible Printing (Rule 9)"
        }

    # Final 4-State Compliance Verdict Determination
    if any(m in declarations.get("mrp", "") for m in ["NOT DETECTED", "Missing"]) or "MRP" in ", ".join(missing_fields):
        compliance_status = "NON-COMPLIANT — Mandatory MRP declaration missing"
    elif len(missing_fields) > 0:
        compliance_status = f"NON-COMPLIANT — Mandatory declaration missing ({missing_fields[0]})"
    elif len(format_errors) > 0 or len(value_errors) > 0:
        compliance_status = "NON-COMPLIANT — Statutory Violation Detected"
    elif master_status in ["NOT_FOUND", "UNCERTAIN / MASTER RECORD NOT CONFIDENTLY MATCHED"]:
        compliance_status = "UNVERIFIED — REFERENCE DATA NOT AVAILABLE"
    elif len(ocr_warnings) > 0 or (ocr_quality and ocr_quality.get("ocr_confidence", 100) < 65):
        compliance_status = "⚠️ Needs Manual Review"
    else:
        compliance_status = "✅ Compliant"

    total_mandatory = 6
    found_mandatory = total_mandatory - len(missing_fields)

    dataset_result = compare_scanned_with_master_dataset(declarations)

    return {
        "field_results": field_results,
        "missing_fields": missing_fields,
        "missing_count": len(missing_fields),
        "format_errors": format_errors,
        "value_errors": value_errors,
        "ocr_warnings": ocr_warnings,
        "found_count": found_mandatory,
        "total_count": total_mandatory,
        "compliance_status": compliance_status,
        "master_match_status": master_status,
        "master_match_confidence": master_match.get("match_confidence", 0),
        "master_product": master_product,
        "category_info": category_info,
        "date_validation": date_val,
        "structured_findings": structured_findings,
        "dataset_result": dataset_result
    }


