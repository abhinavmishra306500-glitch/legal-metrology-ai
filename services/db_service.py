import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "legal_metrology.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

# Demo User Accounts Registry
USERS = {
    "admin": {
        "username": "admin",
        "password": "admin123",
        "role": "admin",
        "name": "System Administrator",
        "badge": "👑 Administrator"
    },
    "inspector": {
        "username": "inspector",
        "password": "inspector123",
        "role": "inspector",
        "name": "Insp. Rajesh Kumar",
        "badge": "🔍 Field Inspector"
    },
    "sharma": {
        "username": "sharma",
        "password": "sharma123",
        "role": "inspector",
        "name": "Insp. Anita Sharma",
        "badge": "🔍 Field Inspector"
    }
}

def authenticate_user(username, password):
    user = USERS.get(username.lower())
    if user and user["password"] == password:
        return user
    return None

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        from services.manufacturer_risk_service import init_manufacturer_risk_tables
        init_manufacturer_risk_tables()
    except Exception:
        pass

    # Table: Scans
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        image_path TEXT,
        commodity TEXT,
        mrp TEXT,
        net_qty TEXT,
        mfg_date TEXT,
        manufacturer TEXT,
        consumer_care TEXT,
        missing_fields TEXT,
        compliance_status TEXT,
        risk_level TEXT,
        risk_score REAL,
        rag_explanation TEXT,
        raw_ocr_text TEXT,
        inspector TEXT DEFAULT 'Insp. Rajesh Kumar',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Check if inspector column exists in scans table (migration for existing DB)
    cursor.execute("PRAGMA table_info(scans)")
    columns = [row[1] for row in cursor.fetchall()]
    if "inspector" not in columns:
        cursor.execute("ALTER TABLE scans ADD COLUMN inspector TEXT DEFAULT 'Insp. Rajesh Kumar'")

    # Table: Inspections
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inspections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inspector TEXT NOT NULL,
        instrument TEXT NOT NULL,
        latitude TEXT,
        longitude TEXT,
        location TEXT,
        date TEXT NOT NULL,
        status TEXT NOT NULL,
        notes TEXT
    );
    """)

    # Table: Violations
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business TEXT NOT NULL,
        violation TEXT NOT NULL,
        severity TEXT NOT NULL,
        section_cited TEXT,
        date TEXT NOT NULL,
        status TEXT DEFAULT 'Pending Review'
    );
    """)

    # Table: Inspector Feedback
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inspector TEXT NOT NULL,
        rating INTEGER NOT NULL,
        category TEXT NOT NULL,
        accuracy_status TEXT NOT NULL,
        scan_id TEXT,
        comments TEXT NOT NULL,
        date TEXT NOT NULL
    );
    """)

    # Table: Legal Sources
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS legal_sources (
        source_id TEXT PRIMARY KEY,
        source_name TEXT NOT NULL,
        source_type TEXT NOT NULL,
        source_url TEXT,
        trust_level TEXT DEFAULT 'LEVEL 1: Official Government Source',
        last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'ACTIVE'
    );
    """)

    # Table: Legal Rules
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS legal_rules (
        rule_id TEXT PRIMARY KEY,
        act_name TEXT NOT NULL,
        rule_name TEXT NOT NULL,
        rule_number TEXT NOT NULL,
        subsection TEXT,
        requirement TEXT NOT NULL,
        field_name TEXT NOT NULL,
        applicability_conditions TEXT,
        validation_type TEXT,
        severity TEXT DEFAULT 'High',
        effective_from TEXT,
        effective_to TEXT,
        source_title TEXT,
        source_url TEXT,
        source_document TEXT,
        source_date TEXT,
        version TEXT DEFAULT '1.0',
        active INTEGER DEFAULT 1,
        last_verified TEXT,
        notes TEXT
    );
    """)

    # Table: Legal Rule Versions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS legal_rule_versions (
        version_id INTEGER PRIMARY KEY AUTOINCREMENT,
        rule_id TEXT NOT NULL,
        version_number TEXT NOT NULL,
        changes_summary TEXT,
        superseded_date TEXT,
        active INTEGER DEFAULT 1
    );
    """)

    # Table: Legal Update Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS legal_update_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        check_date TEXT NOT NULL,
        source_url TEXT NOT NULL,
        documents_found INTEGER DEFAULT 0,
        rules_added INTEGER DEFAULT 0,
        rules_updated INTEGER DEFAULT 0,
        status TEXT NOT NULL,
        message TEXT
    );
    """)

    # Table: Master Products (Reference Dataset)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS master_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL,
        brand TEXT,
        category TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        manufacturer_address TEXT,
        packer TEXT,
        importer TEXT,
        country_of_origin TEXT DEFAULT 'India',
        registered_mrp TEXT NOT NULL,
        net_quantity TEXT NOT NULL,
        quantity_unit TEXT NOT NULL,
        barcode TEXT,
        product_code TEXT,
        registration_reference TEXT,
        source TEXT DEFAULT 'DEMO / TEST DATA',
        verified_date TEXT,
        active INTEGER DEFAULT 1
    );
    """)

    conn.commit()

    conn.commit()

    # Seed demo data if tables are empty
    seed_db(cursor)
    conn.commit()
    conn.close()

def seed_db(cursor):
    # Seed Scans (Packaged Commodities AI Audits)
    cursor.execute("SELECT COUNT(*) FROM scans")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO scans (filename, commodity, mrp, net_qty, mfg_date, manufacturer, consumer_care, missing_fields, compliance_status, risk_level, risk_score, rag_explanation, inspector, created_at)
        VALUES 
        ('haldiram_aloo_bhujia.jpg', 'Haldiram Aloo Bhujia 400g', '₹110', '400 g', '08/2026', 'Haldiram Snacks Pvt Ltd, B-1/H-8, Mohan Co-op Ind Estate, New Delhi - 110044', 'customercare@haldiram.com | 011-47201000', 'None', '✅ Compliant', '🟢 Low Risk', 0.08, 'Rule 6(1): All mandatory statutory declarations (MRP, Net Qty 400g, Mfg Date 08/2026, Packer details) verified & compliant with Legal Metrology (Packaged Commodities) Rules 2011.', 'Insp. Rajesh Kumar', '2026-08-27 10:15:00'),
        ('packaged_rice_label.jpg', 'Premium Basmati Rice 5kg', '₹350', '5 kg', '08/2026', 'SunShine Foods Pvt Ltd, Delhi', 'care@sunshine.com', 'None', '✅ Compliant', '🟢 Low Risk', 0.12, 'Rule 6(1): All mandatory declarations present and verified in accordance with Legal Metrology (Packaged Commodities) Rules 2011.', 'Insp. Rajesh Kumar', '2026-08-28 14:30:00'),
        ('biscuit_pack_side.png', 'Crispy Chocolate Wafers', '₹45', '150 g', '07/2026', 'Missing', 'Missing', 'Manufacturer Address, Consumer Care Email', '❌ Potential Violation', '🔴 High Risk', 0.88, 'Violation of Rule 6(1)(b) & 6(1)(f): Absence of name/address of packer and consumer care helpline is punishable under Section 36(1) of Legal Metrology Act 2009.', 'Insp. Anita Sharma', '2026-08-30 11:15:00'),
        ('fortune_oil_pouch.jpg', 'Fortune Sunlite Sunflower Oil 1L', '₹185', '1 Litre', '08/2026', 'Adani Wilmar Limited, Fortune House, Near Navrangpura Railway Crossing, Ahmedabad - 380009', 'care@adaniwilmar.in | 1800-233-9999', 'None', '✅ Compliant', '🟢 Low Risk', 0.05, 'Rule 6(1) & Rule 8(1): Net volume 1 Litre matches standard metric units. All statutory packer credentials verified.', 'Insp. Rajesh Kumar', '2026-08-31 16:45:00'),
        ('cooking_oil_bottle.jpg', 'Refined Sunflower Oil 1L', '₹190', '1 Litre', '08/2026', 'Golden Oil Mills Ltd', '1800-123-4567', 'Font size marginal', '⚠️ Needs Manual Review', '🟡 Medium Risk', 0.45, 'Rule 8(1): Net Quantity declaration unit matches legal metrics, but font height requires physical caliper measurement.', 'Insp. Rajesh Kumar', '2026-09-01 09:20:00'),
        ('amul_butter_500g.jpg', 'Amul Pasteurised Butter 500g', '₹275', '500 g', '08/2026', 'GCMMF Ltd, Amul Dairy Road, Anand - 388001, Gujarat', 'customercare@amul.coop | 1800-258-3333', 'None', '✅ Compliant', '🟢 Low Risk', 0.04, 'Rule 6(1): Net Qty 500g, MRP ₹275 (Incl of all taxes), Mfg 08/2026, and customer care credentials fully compliant.', 'Insp. Anita Sharma', '2026-09-02 14:10:00');
        """)

    # Seed Inspections (Field Inspection Register)
    cursor.execute("SELECT COUNT(*) FROM inspections")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO inspections (inspector, instrument, latitude, longitude, location, date, status, notes)
        VALUES
        ('Insp. Rajesh Kumar', 'Digital Weighbridge (100 Ton)', '28.6139', '77.2090', 'Connaught Place, New Delhi', '2026-08-28', 'Verified & Passed', 'Annual calibration verified against working standards under Section 24.'),
        ('Insp. Anita Sharma', 'Electronic Retail Scale (30 kg)', '19.0760', '72.8777', 'Bandra West, Mumbai', '2026-08-29', 'Pending Stamp Verification', 'Stamp seal renewal overdue by 14 days.'),
        ('Insp. Vikram Singh', 'Fuel Dispensing Pump #4', '12.9716', '77.5946', 'MG Road, Bengaluru', '2026-08-31', 'Sealed & Verified', '5 Litre measure test within max permissible error (+- 0.5%).'),
        ('Insp. Rajesh Kumar', 'Automated Counter Scale (15 kg)', '28.5355', '77.3910', 'Noida Sector 18, UP', '2026-09-01', 'Verified & Stamped', 'Verification certificate #LM-VC-9042 issued.'),
        ('Insp. Anita Sharma', 'LPG Cylinder Net Weight Tester', '19.2183', '72.9781', 'Thane West, Maharashtra', '2026-09-02', 'Verified & Passed', 'Tare weight & net gas volume within tolerance bounds (+- 150g).'),
        ('Insp. Vikram Singh', 'Industrial Platform Scale (500 kg)', '13.0827', '80.2707', 'Anna Salai, Chennai', '2026-09-02', 'Sealed & Verified', 'Primary standard test load 500kg verified with zero corner error.');
        """)

    # Seed Violations (Statutory Offenses Log)
    cursor.execute("SELECT COUNT(*) FROM violations")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO violations (business, violation, severity, section_cited, date, status)
        VALUES
        ('Apex Supermarket Pvt Ltd', 'Missing Manufacturer Name & Customer Care Details on Packaged Rice', 'High', 'Section 36(1), Legal Metrology Act 2009', '2026-08-27', 'Seizure Notice Issued'),
        ('Metro Retail Outlet', 'Uncalibrated Electronic Weighing Scale (Error > +15g)', 'High', 'Section 24, Legal Metrology Act 2009', '2026-08-29', 'Statutory Fine Levied'),
        ('City Mart Provision Store', 'Smudged / Non-legible MRP Printing on Dairy Products', 'Medium', 'Rule 6(1)(e), PCR 2011', '2026-08-30', 'Pending Review'),
        ('Global Hypermarket Chain', 'Overcharging Above Scanned Label Declared MRP (₹190 vs ₹180)', 'High', 'Section 36(2), Legal Metrology Act 2009', '2026-09-01', 'Prosecution Notice Sent'),
        ('Star Food Products Depot', 'Non-standard Net Quantity Unit (Used \"gm\" instead of legal \"g\")', 'Low', 'Rule 8(1), PCR 2011', '2026-09-01', 'Warning Issued'),
        ('Sunrise Wholesale Traders', 'Unstamped Commercial Weighbridge operating without renewal', 'High', 'Section 24(1), Legal Metrology Act 2009', '2026-09-02', 'Sealed & Operations Suspended');
        """)

    # Seed Master Products (Reference Dataset - DEMO / TEST DATA)
    cursor.execute("SELECT COUNT(*) FROM master_products")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO master_products (product_name, brand, category, manufacturer, manufacturer_address, packer, importer, country_of_origin, registered_mrp, net_quantity, quantity_unit, barcode, product_code, registration_reference, source, verified_date)
        VALUES
        ('Haldiram Aloo Bhujia 400g', 'Haldiram', 'food', 'Haldiram Snacks Pvt Ltd', 'B-1/H-8, Mohan Co-op Ind Estate, New Delhi - 110044', 'Haldiram Snacks Pvt Ltd', 'N/A', 'India', '₹110.00', '400', 'g', '8904063200124', 'REG-1001', 'LM-REG-DEL-2024-0012', 'DEMO / TEST DATA', '2026-08-01'),
        ('Premium Basmati Rice 5kg', 'SunShine', 'food', 'SunShine Foods Pvt Ltd', 'Plot 45, APMC Market, Azadpur, Delhi - 110033', 'SunShine Foods Pvt Ltd', 'N/A', 'India', '₹350.00', '5000', 'g', '8901234567890', 'REG-1002', 'LM-REG-DEL-2024-0045', 'DEMO / TEST DATA', '2026-08-01'),
        ('Fortune Sunlite Sunflower Oil 1L', 'Fortune', 'food', 'Adani Wilmar Limited', 'Fortune House, Near Navrangpura Railway Crossing, Ahmedabad - 380009', 'Adani Wilmar Limited', 'N/A', 'India', '₹185.00', '1000', 'ml', '8906007280015', 'REG-1003', 'LM-REG-GUJ-2024-0899', 'DEMO / TEST DATA', '2026-08-01'),
        ('Crispy Chocolate Wafers 150g', 'Crispy', 'food', 'Unknown Manufacturer', 'Missing Address', 'Missing Packer', 'N/A', 'India', '₹45.00', '150', 'g', '8909988776655', 'REG-1004', 'LM-REG-MUM-2024-0123', 'DEMO / TEST DATA', '2026-08-01'),
        ('Refined Sunflower Oil 1L', 'Golden', 'food', 'Golden Oil Mills Ltd', 'Industrial Area, Phase II, Chandigarh - 160002', 'Golden Oil Mills Ltd', 'N/A', 'India', '₹190.00', '1000', 'ml', '8901122334455', 'REG-1005', 'LM-REG-CHD-2024-0056', 'DEMO / TEST DATA', '2026-08-01'),
        ('Amul Pasteurised Butter 500g', 'Amul', 'food', 'GCMMF Ltd', 'Amul Dairy Road, Anand - 388001, Gujarat', 'GCMMF Ltd', 'N/A', 'India', '₹275.00', '500', 'g', '8901262010054', 'REG-1006', 'LM-REG-GUJ-2024-0010', 'DEMO / TEST DATA', '2026-08-01'),
        ('Tata Salt Vacuum Evaporated 1kg', 'Tata', 'food', 'Tata Consumer Products Ltd', '12/14 Bakhtawar, Nariman Point, Mumbai - 400021', 'Tata Consumer Products Ltd', 'N/A', 'India', '₹28.00', '1000', 'g', '8901058000018', 'REG-1007', 'LM-REG-MUM-2024-0078', 'DEMO / TEST DATA', '2026-08-01'),
        ('Dettol Original Bathing Soap 125g', 'Dettol', 'personal care', 'Reckitt Benckiser India Pvt Ltd', 'DLF Cyber Park, Tower C, Gurgaon - 122002', 'Reckitt Benckiser India Pvt Ltd', 'N/A', 'India', '₹68.00', '125', 'g', '8901396001015', 'REG-1008', 'LM-REG-HAR-2024-0234', 'DEMO / TEST DATA', '2026-08-01'),
        ('Surf Excel Easy Wash Detergent Powder 1kg', 'Surf Excel', 'household', 'Hindustan Unilever Limited', 'Unilever House, BD Sawant Marg, Chakala, Mumbai - 400099', 'Hindustan Unilever Limited', 'N/A', 'India', '₹140.00', '1000', 'g', '8901030001011', 'REG-1009', 'LM-REG-MUM-2024-0999', 'DEMO / TEST DATA', '2026-08-01'),
        ('Nivea Soft Refreshingly Soft Moisturising Cream 100ml', 'Nivea', 'cosmetics', 'Beiersdorf India Pvt Ltd', 'B-401, Delphi, Hiranandani Business Park, Mumbai - 400076', 'Beiersdorf India Pvt Ltd', 'N/A', 'Germany / India', '₹210.00', '100', 'ml', '8904256000012', 'REG-1010', 'LM-REG-MUM-2024-0555', 'DEMO / TEST DATA', '2026-08-01');
        """)

    # Seed Legal Rules (Statutory Requirements)
    cursor.execute("SELECT COUNT(*) FROM legal_rules")
    if cursor.fetchone()[0] == 0:
        try:
            from services.legal_kb_service import LEGAL_METROLOGY_RULES
            for r in LEGAL_METROLOGY_RULES:
                cursor.execute("""
                INSERT INTO legal_rules (rule_id, act_name, rule_name, rule_number, subsection, requirement, field_name, applicability_conditions, validation_type, severity, effective_from, source_title, source_url, source_document, source_date, version, active, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    r["rule_id"], r["act_name"], r["rule_name"], r["rule_number"], r["subsection"], r["requirement"],
                    r["field_name"], r["applicability_conditions"], r["validation_type"], r["severity"], r["effective_from"],
                    r["source_title"], r["source_url"], r["source_document"], r["source_date"], r["version"], r["active"], r["notes"]
                ))
        except Exception as e:
            print(f"Warning seeding legal rules: {e}")

# CRUD Helpers
def add_scan(scan_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO scans (filename, image_path, commodity, mrp, net_qty, mfg_date, manufacturer, consumer_care, missing_fields, compliance_status, risk_level, risk_score, rag_explanation, raw_ocr_text, inspector)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scan_data.get("filename"),
        scan_data.get("image_path"),
        scan_data.get("commodity"),
        scan_data.get("mrp"),
        scan_data.get("net_qty"),
        scan_data.get("mfg_date"),
        scan_data.get("manufacturer"),
        scan_data.get("consumer_care"),
        scan_data.get("missing_fields"),
        scan_data.get("compliance_status"),
        scan_data.get("risk_level"),
        scan_data.get("risk_score"),
        scan_data.get("rag_explanation"),
        scan_data.get("raw_ocr_text"),
        scan_data.get("inspector", "Insp. Rajesh Kumar")
    ))
    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return scan_id

def get_all_scans(inspector_name=None):
    conn = get_db_connection()
    if inspector_name:
        scans = conn.execute("SELECT * FROM scans WHERE inspector LIKE ? ORDER BY id DESC", (f"%{inspector_name}%",)).fetchall()
    else:
        scans = conn.execute("SELECT * FROM scans ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(s) for s in scans]

def get_scan_by_id(scan_id):
    conn = get_db_connection()
    scan = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
    conn.close()
    return dict(scan) if scan else None

def delete_scan(scan_id):
    """Deletes a scan audit record by ID from SQLite DB."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()
    return True

def clear_all_scans(inspector_name=None):
    """Clears scan audit records from SQLite DB."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if inspector_name:
        cursor.execute("DELETE FROM scans WHERE inspector LIKE ?", (f"%{inspector_name}%",))
    else:
        cursor.execute("DELETE FROM scans")
    conn.commit()
    conn.close()
    return True

def add_inspection(inspector, instrument, latitude, longitude, location, date, status, notes=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO inspections (inspector, instrument, latitude, longitude, location, date, status, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (inspector, instrument, latitude, longitude, location, date, status, notes))
    conn.commit()
    conn.close()

def get_all_inspections(inspector_name=None):
    conn = get_db_connection()
    if inspector_name:
        inspections = conn.execute("SELECT * FROM inspections WHERE inspector LIKE ? ORDER BY id DESC", (f"%{inspector_name}%",)).fetchall()
    else:
        inspections = conn.execute("SELECT * FROM inspections ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(i) for i in inspections]

def add_violation(business, violation, severity, section_cited="Section 36(1)", date=None):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO violations (business, violation, severity, section_cited, date)
    VALUES (?, ?, ?, ?, ?)
    """, (business, violation, severity, section_cited, date))
    conn.commit()
    conn.close()

def get_all_violations(inspector_name=None):
    conn = get_db_connection()
    violations = conn.execute("SELECT * FROM violations ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(v) for v in violations]

def add_feedback(inspector, rating, category, accuracy_status, scan_id, comments, date=None):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO feedback (inspector, rating, category, accuracy_status, scan_id, comments, date)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (inspector, rating, category, accuracy_status, scan_id, comments, date))
    conn.commit()
    conn.close()
    return True

def get_all_feedback(inspector_name=None):
    conn = get_db_connection()
    if inspector_name:
        feedback = conn.execute("SELECT * FROM feedback WHERE inspector LIKE ? ORDER BY id DESC", (f"%{inspector_name}%",)).fetchall()
    else:
        feedback = conn.execute("SELECT * FROM feedback ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(f) for f in feedback]

def delete_feedback(feedback_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()
    return True

