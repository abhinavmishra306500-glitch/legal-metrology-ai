"""
Manufacturer-Level Risk & Repeat Violation Engine.
Tracks cumulative compliance risk across all products of a manufacturer.
Normalizes company identities, computes weighted risk scores, detects recurring portfolio patterns,
and flags repeat violators for statutory review.
"""

import os
import re
import json
import sqlite3
from datetime import datetime

# =========================================================================
# CONFIGURABLE SEVERITY WEIGHTS & RISK THRESHOLDS
# =========================================================================

SEVERITY_WEIGHTS = {
    "CRITICAL": 25,
    "HIGH": 15,
    "MEDIUM": 8,
    "LOW": 3,
    "UNVERIFIED": 0
}

RISK_THRESHOLDS = {
    "LOW_MAX": 19,
    "MEDIUM_MAX": 49,
    "HIGH_MAX": 79,
    "CRITICAL_MIN": 80
}

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legal_metrology.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_manufacturer_risk_tables():
    """Initializes manufacturer risk tables in SQLite database if not present."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS manufacturer_profiles (
        normalized_name TEXT PRIMARY KEY,
        display_name TEXT NOT NULL,
        risk_score REAL DEFAULT 0.0,
        risk_level TEXT DEFAULT 'LOW',
        status TEXT DEFAULT 'OK',
        total_scans INTEGER DEFAULT 0,
        unique_products_count INTEGER DEFAULT 0,
        violating_products_count INTEGER DEFAULT 0,
        violation_rate REAL DEFAULT 0.0,
        total_confirmed_violations INTEGER DEFAULT 0,
        repeated_violation_count INTEGER DEFAULT 0,
        recurring_patterns TEXT,
        last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS manufacturer_violation_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        normalized_manufacturer TEXT NOT NULL,
        manufacturer_name TEXT NOT NULL,
        product_name TEXT NOT NULL,
        product_id TEXT,
        scan_id INTEGER,
        scan_timestamp TEXT NOT NULL,
        violation_fields TEXT,
        violation_types TEXT,
        severity TEXT DEFAULT 'LOW',
        points_added INTEGER DEFAULT 0,
        is_confirmed INTEGER DEFAULT 1,
        risk_score_after REAL DEFAULT 0.0,
        FOREIGN KEY(normalized_manufacturer) REFERENCES manufacturer_profiles(normalized_name)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS manufacturer_products_scanned (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        normalized_manufacturer TEXT NOT NULL,
        product_name TEXT NOT NULL,
        product_id TEXT,
        has_violation INTEGER DEFAULT 0,
        last_scan_date TEXT,
        total_scans INTEGER DEFAULT 1,
        UNIQUE(normalized_manufacturer, product_name)
    );
    """)

    conn.commit()
    conn.close()


def normalize_manufacturer_name(name):
    """
    Normalizes company names before grouping so these are treated as the same company:
    - 'ABC Foods Pvt. Ltd.' -> 'abc foods'
    - 'ABC Foods Private Limited' -> 'abc foods'
    - 'ABC FOODS PVT LTD' -> 'abc foods'
    - 'Lotte India Corporation Limited' -> 'lotte india'
    - 'Haldiram Snacks Pvt. Ltd.' -> 'haldiram snacks'
    
    Preserves distinct entities (e.g. 'abc foods' vs 'xyz foods' or 'abc electronics').
    """
    if not name or any(m in str(name).upper() for m in ["NOT DETECTED", "MISSING", "UNKNOWN"]):
        return "UNVERIFIED"

    raw = str(name).strip()
    clean = re.sub(r'[^\w\s]', ' ', raw.lower())
    
    suffixes = [
        r'\bcorporation\b', r'\bcorp\b', r'\blimited\b', r'\bltd\b',
        r'\bprivate\b', r'\bpvt\b', r'\bincorporated\b', r'\binc\b',
        r'\bcompany\b', r'\bco\b', r'\bllp\b', r'\bplc\b',
        r'\bindia\s+pvt\s+ltd\b', r'\bindia\s+private\s+limited\b'
    ]
    for s in suffixes:
        clean = re.sub(s, ' ', clean)

    # Remove extra whitespace
    normalized = " ".join(clean.split())
    return normalized if normalized else "UNVERIFIED"


def clean_display_manufacturer_name(raw_name):
    """Formats a clean display company name from raw OCR or Master text."""
    if not raw_name or raw_name in ["NOT DETECTED (Missing)", "Missing", "UNVERIFIED"]:
        return "Unidentified Manufacturer"
    # Take first line if multi-line
    lines = [l.strip() for l in raw_name.split('\n') if l.strip()]
    first_line = lines[0] if lines else raw_name
    # Strip trailing addresses if too long
    parts = first_line.split(',')
    return parts[0].strip()


def calculate_risk_level_and_status(score, prev_status=None):
    """Determines risk level and status. Once FLAGGED_FOR_REVIEW, status persists."""
    if score >= RISK_THRESHOLDS["CRITICAL_MIN"]:
        level = "CRITICAL"
        status = "FLAGGED_FOR_REVIEW"
    elif score >= RISK_THRESHOLDS["MEDIUM_MAX"] + 1:
        level = "HIGH"
        status = "HIGH_RISK"
    elif score >= RISK_THRESHOLDS["LOW_MAX"] + 1:
        level = "MEDIUM"
        status = "MONITOR"
    else:
        level = "LOW"
        status = "OK"

    # Persistent Flagging: Once FLAGGED_FOR_REVIEW, it stays FLAGGED_FOR_REVIEW
    if prev_status == "FLAGGED_FOR_REVIEW" and score >= 50:
        status = "FLAGGED_FOR_REVIEW"

    return level, status


def record_scan_manufacturer_risk(declarations, compliance_report, scan_record=None, dataset_result=None):
    """
    Core Manufacturer Risk Ingestion Pipeline:
    1. Identifies & normalizes manufacturer name.
    2. Identifies confirmed compliance violations.
    3. Excludes unverified OCR / uncertain matches from risk points.
    4. Records violation event & updates manufacturer profile score in SQLite.
    5. Detects recurring violation patterns across different products.
    """
    init_manufacturer_risk_tables()

    # 1. Identify manufacturer
    master_prod = compliance_report.get("master_product") or (dataset_result and dataset_result.get("product"))
    raw_mfg = None
    if master_prod and master_prod.get("registered_manufacturer"):
        raw_mfg = master_prod.get("registered_manufacturer")
    elif declarations.get("manufacturer") and "NOT DETECTED" not in declarations.get("manufacturer"):
        raw_mfg = declarations.get("manufacturer")

    norm_mfg = normalize_manufacturer_name(raw_mfg)
    if norm_mfg == "UNVERIFIED":
        print(f"[MANUFACTURER RISK] Manufacturer could not be verified for '{declarations.get('commodity')}'. Risk points NOT added.")
        return None

    display_name = clean_display_manufacturer_name(raw_mfg)
    product_name = declarations.get("commodity", "Unknown Product").strip()
    product_id = master_prod.get("id") if master_prod else declarations.get("commodity")
    scan_id = scan_record.get("id") if scan_record else None

    # 2. Extract Confirmed Violations
    field_results = compliance_report.get("field_results", {})
    confirmed_violations = []
    violation_types = []
    points_to_add = 0
    max_severity = "LOW"

    for field_name, f_res in field_results.items():
        status = f_res.get("status")
        msg = f_res.get("message", "")

        # EXCLUDE UNVERIFIED DATA
        if status in ["UNVERIFIED", "COMPLIANT"]:
            continue

        if field_name == "mrp" and status == "NON_COMPLIANT":
            if "MISMATCH" in msg:
                confirmed_violations.append("MRP Mismatch")
                violation_types.append("MRP_MISMATCH")
                points_to_add += SEVERITY_WEIGHTS["HIGH"]
                max_severity = "HIGH"
            elif "Missing" in msg:
                confirmed_violations.append("Missing MRP (Rule 6(1)(e))")
                violation_types.append("MISSING_MRP")
                points_to_add += SEVERITY_WEIGHTS["HIGH"]
                max_severity = "HIGH"

        elif field_name == "net_qty" and status == "NON_COMPLIANT":
            if "Deficit" in msg or "Short" in msg:
                confirmed_violations.append("Short Weight Quantity Deficit")
                violation_types.append("SHORT_WEIGHT")
                points_to_add += SEVERITY_WEIGHTS["HIGH"]
                max_severity = "HIGH"
            elif "Missing" in msg:
                confirmed_violations.append("Missing Net Quantity (Rule 6(1)(c))")
                violation_types.append("MISSING_NET_QTY")
                points_to_add += SEVERITY_WEIGHTS["HIGH"]
                max_severity = "HIGH"

        elif field_name == "mfg_date" and status == "NON_COMPLIANT":
            if "Invalid" in msg or "Format" in msg:
                confirmed_violations.append("Invalid Date Format (Rule 6(1)(d))")
                violation_types.append("INVALID_DATE_FORMAT")
                points_to_add += SEVERITY_WEIGHTS["MEDIUM"]
                if max_severity != "HIGH": max_severity = "MEDIUM"
            elif "Missing" in msg:
                confirmed_violations.append("Missing Mfg Date (Rule 6(1)(d))")
                violation_types.append("MISSING_MFG_DATE")
                points_to_add += SEVERITY_WEIGHTS["HIGH"]
                max_severity = "HIGH"

        elif field_name == "manufacturer" and status in ["NON_COMPLIANT", "MANUFACTURER_MISMATCH"]:
            confirmed_violations.append("Missing / Incorrect Manufacturer Address (Rule 6(1)(b))")
            violation_types.append("MANUFACTURER_ADDRESS_MISMATCH")
            points_to_add += SEVERITY_WEIGHTS["HIGH"]
            max_severity = "HIGH"

        elif field_name == "consumer_care" and status == "NON_COMPLIANT":
            confirmed_violations.append("Missing Consumer Care Details (Rule 6(2))")
            violation_types.append("MISSING_CONSUMER_CARE")
            points_to_add += SEVERITY_WEIGHTS["MEDIUM"]
            if max_severity != "HIGH": max_severity = "MEDIUM"

    has_confirmed_violation = len(confirmed_violations) > 0

    # 3. Update Database
    conn = get_db()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Check existing profile
    cursor.execute("SELECT * FROM manufacturer_profiles WHERE normalized_name = ?", (norm_mfg,))
    profile = cursor.fetchone()

    prev_score = profile["risk_score"] if profile else 0.0
    prev_status = profile["status"] if profile else "OK"
    total_scans = (profile["total_scans"] if profile else 0) + 1
    total_violations_count = (profile["total_confirmed_violations"] if profile else 0) + len(confirmed_violations)

    new_score = prev_score + points_to_add
    new_level, new_status = calculate_risk_level_and_status(new_score, prev_status=prev_status)

    # Track unique product scanned
    cursor.execute("""
    INSERT INTO manufacturer_products_scanned (normalized_manufacturer, product_name, product_id, has_violation, last_scan_date, total_scans)
    VALUES (?, ?, ?, ?, ?, 1)
    ON CONFLICT(normalized_manufacturer, product_name) DO UPDATE SET
        total_scans = total_scans + 1,
        has_violation = MAX(has_violation, ?),
        last_scan_date = ?
    """, (norm_mfg, product_name, str(product_id), 1 if has_confirmed_violation else 0, now_str, 1 if has_confirmed_violation else 0, now_str))

    # Calculate portfolio metrics
    cursor.execute("SELECT COUNT(*) as total_prods, SUM(has_violation) as viol_prods FROM manufacturer_products_scanned WHERE normalized_manufacturer = ?", (norm_mfg,))
    prod_stats = cursor.fetchone()
    unique_products_count = prod_stats["total_prods"] or 1
    violating_products_count = prod_stats["viol_prods"] or 0
    violation_rate = round((violating_products_count / unique_products_count) * 100.0, 1)

    # 4. Insert Violation Event if violations confirmed
    if has_confirmed_violation:
        cursor.execute("""
        INSERT INTO manufacturer_violation_events (
            normalized_manufacturer, manufacturer_name, product_name, product_id,
            scan_id, scan_timestamp, violation_fields, violation_types,
            severity, points_added, is_confirmed, risk_score_after
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            norm_mfg, display_name, product_name, str(product_id),
            scan_id, now_str, json.dumps(confirmed_violations), json.dumps(violation_types),
            max_severity, points_to_add, 1, new_score
        ))

    # 5. Compute Recurring Patterns across products
    cursor.execute("""
    SELECT violation_types, product_name FROM manufacturer_violation_events
    WHERE normalized_manufacturer = ? AND is_confirmed = 1
    """, (norm_mfg,))
    events = cursor.fetchall()

    pattern_map = {} # violation_type -> set of product names
    for ev in events:
        try:
            v_list = json.loads(ev["violation_types"])
            p_name = ev["product_name"]
            for vt in v_list:
                clean_t = vt.replace("_", " ").title()
                if clean_t not in pattern_map:
                    pattern_map[clean_t] = set()
                pattern_map[clean_t].add(p_name)
        except Exception:
            pass

    recurring_patterns = []
    repeated_violation_count = 0
    for v_name, prods in pattern_map.items():
        if len(prods) >= 2:
            recurring_patterns.append(f"{v_name} detected across {len(prods)} different products ({', '.join(list(prods)[:3])})")
            repeated_violation_count += len(prods)

    patterns_json = json.dumps(recurring_patterns)

    # Upsert Profile
    cursor.execute("""
    INSERT INTO manufacturer_profiles (
        normalized_name, display_name, risk_score, risk_level, status,
        total_scans, unique_products_count, violating_products_count,
        violation_rate, total_confirmed_violations, repeated_violation_count,
        recurring_patterns, last_updated
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(normalized_name) DO UPDATE SET
        display_name = ?,
        risk_score = ?,
        risk_level = ?,
        status = ?,
        total_scans = ?,
        unique_products_count = ?,
        violating_products_count = ?,
        violation_rate = ?,
        total_confirmed_violations = ?,
        repeated_violation_count = ?,
        recurring_patterns = ?,
        last_updated = ?
    """, (
        norm_mfg, display_name, new_score, new_level, new_status,
        total_scans, unique_products_count, violating_products_count,
        violation_rate, total_violations_count, repeated_violation_count,
        patterns_json, now_str,
        # Update values
        display_name, new_score, new_level, new_status,
        total_scans, unique_products_count, violating_products_count,
        violation_rate, total_violations_count, repeated_violation_count,
        patterns_json, now_str
    ))

    conn.commit()
    conn.close()

    # Debug Log output
    print(
        f"[MANUFACTURER RISK] MANUFACTURER: '{display_name}' ({norm_mfg}) | "
        f"PRODUCT: '{product_name}' | VIOLATIONS: {confirmed_violations} | "
        f"POINTS ADDED: +{points_to_add} | PREV SCORE: {prev_score} | "
        f"NEW SCORE: {new_score} | LEVEL: {new_level} | STATUS: {new_status}"
    )

    return {
        "normalized_name": norm_mfg,
        "display_name": display_name,
        "risk_score": new_score,
        "risk_level": new_level,
        "status": new_status,
        "points_added": points_to_add,
        "unique_products": unique_products_count,
        "violating_products": violating_products_count,
        "violation_rate": violation_rate,
        "recurring_patterns": recurring_patterns
    }


def get_all_manufacturer_risks():
    """Returns all manufacturer risk profiles sorted by risk_score DESC."""
    init_manufacturer_risk_tables()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM manufacturer_profiles
    ORDER BY risk_score DESC, total_confirmed_violations DESC
    """)
    rows = cursor.fetchall()
    results = []
    for r in rows:
        d = dict(r)
        try:
            d["recurring_patterns"] = json.loads(d.get("recurring_patterns") or "[]")
        except Exception:
            d["recurring_patterns"] = []
        results.append(d)
    conn.close()
    return results


def get_manufacturer_risk_profile(normalized_name):
    """Returns full manufacturer risk details including violation history."""
    init_manufacturer_risk_tables()
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM manufacturer_profiles WHERE normalized_name = ?", (normalized_name,))
    profile_row = cursor.fetchone()
    if not profile_row:
        conn.close()
        return None

    profile = dict(profile_row)
    try:
        profile["recurring_patterns"] = json.loads(profile.get("recurring_patterns") or "[]")
    except Exception:
        profile["recurring_patterns"] = []

    # Get violation events
    cursor.execute("""
    SELECT * FROM manufacturer_violation_events
    WHERE normalized_manufacturer = ?
    ORDER BY id DESC
    """, (normalized_name,))
    events = [dict(ev) for ev in cursor.fetchall()]
    for ev in events:
        try:
            ev["violation_fields"] = json.loads(ev.get("violation_fields") or "[]")
            ev["violation_types"] = json.loads(ev.get("violation_types") or "[]")
        except Exception:
            ev["violation_fields"] = []
            ev["violation_types"] = []

    # Get scanned products list
    cursor.execute("""
    SELECT * FROM manufacturer_products_scanned
    WHERE normalized_manufacturer = ?
    ORDER BY has_violation DESC, product_name ASC
    """, (normalized_name,))
    products = [dict(p) for p in cursor.fetchall()]

    conn.close()

    return {
        "profile": profile,
        "events": events,
        "products": products
    }
