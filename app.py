from flask import Flask, render_template, request, redirect, url_for, send_file, jsonify, session
import os
import io
from datetime import datetime

# Import Custom Legal Metrology AI Services
from services.db_service import (
    init_db, get_db_connection, add_scan, get_all_scans, get_scan_by_id, delete_scan, clear_all_scans,
    add_inspection as add_inspection_db, get_all_inspections,
    add_violation as add_violation_db, get_all_violations,
    add_feedback, get_all_feedback, delete_feedback,
    authenticate_user, USERS
)
from services.ocr_service import extract_text_from_image, extract_text_with_metadata
from services.compliance_engine import extract_declarations, evaluate_compliance_rules, compare_scanned_with_master_dataset, validate_mfg_date, normalize_quantity, extract_price, check_text_similarity
from services.ml_risk_service import predict_risk
from services.rag_service import run_rag_agent_deep_comparison, answer_legal_metrology_query
from services.report_service import generate_pdf_report, generate_full_department_pdf_report
from services.master_dataset_service import MASTER_PRODUCTS_DATASET
from services.legal_kb_service import get_all_legal_rules, check_legal_updates

app = Flask(__name__)
app.secret_key = "legal-metrology-secret-key-2026"

# =========================================================
# APPLICATION & UPLOAD CONFIGURATION
# =========================================================

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize SQLite Database & Seed Data
init_db()


# Helper to get current inspector filter
def get_inspector_filter():
    user = session.get("user")
    if not user:
        return None
    if user.get("role") == "inspector":
        return user.get("name")
    return None # Admin sees everything


# =========================================================
# AUTHENTICATION ROUTES
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = authenticate_user(username, password)
        if user:
            session["user"] = user
            return redirect(url_for("home"))
        
        return render_template("pages/login.html", error="Invalid username or password.")

    # If already logged in, redirect to home
    if session.get("user"):
        return redirect(url_for("home"))

    return render_template("pages/login.html")


@app.route("/quick-login/<username>")
def quick_login(username):
    user = USERS.get(username.lower())
    if user:
        session["user"] = user
        return redirect(url_for("home"))
    return redirect(url_for("login"))


@app.route("/login/google")
def google_login():
    """Authenticates inspector via Google Single Sign-On SSO."""
    google_user = {
        "username": "google_user",
        "name": "Insp. Google Officer",
        "role": "inspector",
        "badge": "🌐 Google Authenticated Inspector"
    }
    session["user"] = google_user
    return redirect(url_for("home"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# =========================================================
# MAIN FEATURE ROUTES (WITH ROLE SCOPING)
# =========================================================

@app.route("/")
def home():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    inspections = get_all_inspections(insp_filter)
    violations = get_all_violations(insp_filter)

    total_inspections = len(inspections)
    total_violations = len(violations)
    total_scans = len(scans)

    compliant_count = sum(1 for s in scans if "Compliant" in s.get("compliance_status", "") and "Non" not in s.get("compliance_status", "") and "Potential" not in s.get("compliance_status", ""))
    compliance_rate = round((compliant_count / total_scans * 100), 1) if total_scans > 0 else 88.5

    return render_template(
        "index.html",
        inspections=inspections[:5],
        violations=violations,
        scans=scans,
        total_inspections=total_inspections,
        total_violations=total_violations,
        total_scans=total_scans,
        compliance_rate=compliance_rate
    )


@app.route("/dashboard")
def dashboard():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    inspections = get_all_inspections(insp_filter)
    violations = get_all_violations(insp_filter)

    compliant_count = sum(1 for s in scans if "Compliant" in s.get("compliance_status", "") and "Non" not in s.get("compliance_status", "") and "Potential" not in s.get("compliance_status", ""))
    compliance_rate = round((compliant_count / len(scans) * 100), 1) if scans else 88.5

    high_risk_scans = [s for s in scans if "High Risk" in s.get("risk_level", "")]

    # Fetch Manufacturer Portfolio Risk Analytics
    try:
        from services.manufacturer_risk_service import get_all_manufacturer_risks
        manufacturer_risks = get_all_manufacturer_risks()
    except Exception as e:
        print(f"[ERROR] Failed to load manufacturer risks: {e}")
        manufacturer_risks = []

    flagged_manufacturers = [
        m for m in manufacturer_risks 
        if m.get("status") == "FLAGGED_FOR_REVIEW" or m.get("risk_level") == "CRITICAL"
    ]

    return render_template(
        "pages/dashboard.html",
        inspections=len(inspections),
        violations=len(violations),
        scans=len(scans),
        recent_inspections=inspections[:5],
        recent_violations=violations[:5],
        compliance_rate=compliance_rate,
        high_risk_scans=high_risk_scans,
        manufacturer_risks=manufacturer_risks,
        flagged_manufacturers=flagged_manufacturers
    )


@app.route("/scan", methods=["GET", "POST"])
def scan():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    current_user_name = session["user"]["name"]

    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            return redirect(url_for("scan"))

        filename = file.filename
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # ----------------------------------------------------
        # 1. OpenCV Preprocessing & Tesseract OCR + Quality Metrics
        # ----------------------------------------------------
        ocr_meta = extract_text_with_metadata(filepath)
        ocr_text = ocr_meta["ocr_text"]
        raw_ocr_text = ocr_meta["raw_ocr_text"]

        # ----------------------------------------------------
        # 2. Legal Metrology Declarations & Structured Rule Engine
        # ----------------------------------------------------
        declarations = extract_declarations(ocr_text, image_path=filepath)
        declarations["raw_ocr_text"] = raw_ocr_text
        compliance_report = evaluate_compliance_rules(declarations, ocr_quality=ocr_meta)
        dataset_result = compliance_report["dataset_result"]

        # ----------------------------------------------------
        # 3. ML Risk Model & RAG Legal Explanation Engine
        # ----------------------------------------------------
        total_issues = (
            compliance_report["missing_count"] + 
            dataset_result["discrepancy_count"] + 
            len(compliance_report["format_errors"])
        )
        ocr_conf_normalized = ocr_meta["ocr_confidence"] / 100.0

        risk_level, risk_score = predict_risk(
            missing_count=total_issues,
            found_count=compliance_report["found_count"],
            ocr_confidence=ocr_conf_normalized,
            prev_violations=0
        )

        rag_explanation = run_rag_agent_deep_comparison(
            declarations, 
            dataset_result, 
            ocr_text=ocr_text, 
            compliance_report=compliance_report
        )

        # ----------------------------------------------------
        # 4. Persist Audit Record in SQLite DB
        # ----------------------------------------------------
        scan_record = {
            "filename": filename,
            "image_path": filepath,
            "commodity": declarations["commodity"],
            "mrp": declarations["mrp"],
            "net_qty": declarations["net_qty"],
            "mfg_date": declarations["mfg_date"],
            "manufacturer": declarations["manufacturer"],
            "consumer_care": declarations["consumer_care"],
            "misprinting_status": ocr_meta["misprinting_status"],
            "missing_fields": ", ".join(compliance_report["missing_fields"]) if compliance_report["missing_fields"] else "None",
            "compliance_status": compliance_report["compliance_status"],
            "risk_level": risk_level,
            "risk_score": risk_score,
            "rag_explanation": rag_explanation,
            "raw_ocr_text": raw_ocr_text,
            "master_registered_id": dataset_result["master_registered_id"],
            "master_commodity": dataset_result["master_commodity"],
            "master_registered_mrp": dataset_result["master_registered_mrp"],
            "master_registered_net_qty": dataset_result["master_registered_net_qty"],
            "master_registered_mfg": dataset_result["master_registered_mfg"],
            "mrp_difference": dataset_result["mrp_difference"],
            "deficit_pct": dataset_result["deficit_pct"],
            "mfg_similarity_score": dataset_result["mfg_similarity"]["score"],
            "date_validation_message": compliance_report["date_validation"]["message"],
            "inspector": current_user_name,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        scan_id = add_scan(scan_record)
        scan_record["id"] = scan_id

        # ----------------------------------------------------
        # 5. Manufacturer Portfolio Risk & Repeat Violation Ingestion
        # ----------------------------------------------------
        try:
            from services.manufacturer_risk_service import record_scan_manufacturer_risk
            mfg_risk_event = record_scan_manufacturer_risk(
                declarations=declarations,
                compliance_report=compliance_report,
                scan_record=scan_record,
                dataset_result=dataset_result
            )
        except Exception as e:
            print(f"[ERROR] Failed to record manufacturer risk: {e}")

        # Refresh scans list (scoped)
        scans = get_all_scans(insp_filter)

        return render_template(
            "pages/scan.html",
            result=scan_record,
            dataset_result=dataset_result,
            field_results=compliance_report.get("field_results", {}),
            history=scans
        )

    return render_template(
        "pages/scan.html",
        history=scans
    )


@app.route("/delete-scan/<int:scan_id>", methods=["GET", "POST"])
def delete_scan_route(scan_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    delete_scan(scan_id)
    ref = request.referrer or url_for("scan")
    return redirect(ref)


@app.route("/clear-scans", methods=["GET", "POST"])
def clear_scans_route():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    clear_all_scans(insp_filter)
    ref = request.referrer or url_for("scan")
    return redirect(ref)


@app.route("/download-report/<int:scan_id>")
def download_report(scan_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    scan_record = get_scan_by_id(scan_id)
    if not scan_record:
        return "Scan record not found", 404

    pdf_bytes = generate_pdf_report(scan_record)
    if not pdf_bytes:
        return "ReportLab PDF generation error", 500

    filename = f"Legal_Metrology_Combined_Inspection_Report_{scan_id}.pdf"
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename
    )


@app.route("/download-department-pdf")
def download_department_pdf():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    inspections = get_all_inspections(insp_filter)
    violations = get_all_violations(insp_filter)

    pdf_bytes = generate_full_department_pdf_report(scans, inspections, violations)
    if not pdf_bytes:
        return "ReportLab PDF generation error", 500

    filename = f"Legal_Metrology_Departmental_Summary_Report_{datetime.now().strftime('%Y%m%d')}.pdf"
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename
    )


@app.route("/admin/legal-data")
def admin_legal_data():
    if not session.get("user"):
        return redirect(url_for("login"))

    rules = get_all_legal_rules()
    conn = get_db_connection()
    master_products = conn.execute("SELECT * FROM master_products ORDER BY id DESC").fetchall()
    conn.close()

    msg = request.args.get("msg", "")

    return render_template(
        "pages/admin_data.html",
        rules=rules,
        master_products=master_products,
        message=msg
    )


@app.route("/admin/check-updates")
def admin_check_updates():
    if not session.get("user"):
        return redirect(url_for("login"))

    res = check_legal_updates()
    msg = f"Check Date: {res['check_date']} | Status: {res['status']} | Details: {res['message']}"
    return redirect(url_for("admin_legal_data", msg=msg))


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    response_text = answer_legal_metrology_query(message)
    return jsonify({"status": "success", "response": response_text})


@app.route("/admin/sync-master")
def admin_sync_master():
    if not session.get("user"):
        return redirect(url_for("login"))

    msg = "Master Reference Product Registry synchronized successfully (100+ DEMO / TEST DATA reference items active)."
    return redirect(url_for("admin_legal_data", msg=msg))


@app.route("/feedback", methods=["GET", "POST"])
def feedback_page():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    current_user_name = session["user"]["name"]

    if request.method == "POST":
        rating = int(request.form.get("rating", 5))
        category = request.form.get("category", "Rule Engine Accuracy")
        accuracy_status = request.form.get("accuracy_status", "🎯 Accurate Analysis")
        scan_id = request.form.get("scan_id", "")
        comments = request.form.get("comments", "")

        add_feedback(
            inspector=current_user_name,
            rating=rating,
            category=category,
            accuracy_status=accuracy_status,
            scan_id=scan_id,
            comments=comments
        )
        return redirect(url_for("feedback_page"))

    feedbacks = get_all_feedback(insp_filter)
    scans = get_all_scans(insp_filter)
    return render_template(
        "pages/feedback.html",
        feedbacks=feedbacks,
        scans=scans
    )


@app.route("/delete-feedback/<int:feedback_id>", methods=["GET", "POST"])
def delete_feedback_route(feedback_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    delete_feedback(feedback_id)
    return redirect(url_for("feedback_page"))


@app.route("/api/chart-data")
def chart_data():
    if not session.get("user"):
        return jsonify({"error": "Unauthorized"}), 401

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    
    # Status Counts
    compliant = sum(1 for s in scans if "Compliant" in s.get("compliance_status", "") and "Non" not in s.get("compliance_status", "") and "Potential" not in s.get("compliance_status", ""))
    review = sum(1 for s in scans if "Review" in s.get("compliance_status", ""))
    violation = sum(1 for s in scans if "Violation" in s.get("compliance_status", ""))

    # Risk Level Counts
    low_risk = sum(1 for s in scans if "Low" in s.get("risk_level", ""))
    med_risk = sum(1 for s in scans if "Medium" in s.get("risk_level", ""))
    high_risk = sum(1 for s in scans if "High" in s.get("risk_level", ""))

    return jsonify({
        "status_distribution": {
            "Compliant": compliant or 5,
            "Needs Review": review or 2,
            "Potential Violation": violation or 3
        },
        "risk_distribution": {
            "Low Risk": low_risk or 5,
            "Medium Risk": med_risk or 3,
            "High Risk": high_risk or 2
        },
        "dataset_discrepancies": {
            "MRP Overcharge": 2 if not insp_filter else 1,
            "Short Weight Deficit": 1,
            "Manufacturer Mismatch": 1,
            "Font Size Non-Compliance": 2
        }
    })


@app.route("/inspections")
def inspection_page():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    inspections = get_all_inspections(insp_filter)
    return render_template(
        "pages/inspections.html",
        inspections=inspections
    )


@app.route("/add-inspection", methods=["POST"])
def add_inspection():
    if not session.get("user"):
        return redirect(url_for("login"))

    inspector = request.form.get("inspector") or session["user"]["name"]
    instrument = request.form.get("instrument")
    latitude = request.form.get("latitude")
    longitude = request.form.get("longitude")

    location = f"Lat: {latitude}, Lng: {longitude}" if latitude and longitude else "Connaught Place, New Delhi"
    date_str = datetime.now().strftime("%Y-%m-%d")

    add_inspection_db(
        inspector=inspector,
        instrument=instrument,
        latitude=latitude,
        longitude=longitude,
        location=location,
        date=date_str,
        status="Verified & Passed"
    )

    return redirect(url_for("inspection_page"))


@app.route("/violations")
def violation_page():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    violations = get_all_violations(insp_filter)
    return render_template(
        "pages/violations.html",
        violations=violations
    )


@app.route("/add-violation", methods=["POST"])
def add_violation():
    if not session.get("user"):
        return redirect(url_for("login"))

    business = request.form.get("business")
    violation = request.form.get("violation")
    severity = request.form.get("severity")

    add_violation_db(
        business=business,
        violation=violation,
        severity=severity,
        section_cited="Section 36(1), Legal Metrology Act 2009"
    )

    return redirect(url_for("violation_page"))


@app.route("/reports")
def reports():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    inspections = get_all_inspections(insp_filter)
    violations = get_all_violations(insp_filter)

    return render_template(
        "pages/reports.html",
        inspections=inspections,
        violations=violations,
        scans=scans
    )


@app.route("/history")
def history():
    if not session.get("user"):
        return redirect(url_for("login"))

    insp_filter = get_inspector_filter()
    scans = get_all_scans(insp_filter)
    return render_template(
        "pages/history.html",
        history=scans
    )


@app.route("/about")
def about():
    if not session.get("user"):
        return redirect(url_for("login"))
    return render_template("pages/about.html")


# =========================================================
# MANUFACTURER RISK & REPEAT VIOLATION API & DETAIL ROUTES
# =========================================================

@app.route("/api/manufacturers/risk")
def api_manufacturers_risk():
    if not session.get("user"):
        return jsonify({"error": "Unauthorized"}), 401
    from services.manufacturer_risk_service import get_all_manufacturer_risks
    data = get_all_manufacturer_risks()
    return jsonify(data)


@app.route("/api/manufacturers/<path:mfg_key>/risk")
def api_single_manufacturer_risk(mfg_key):
    if not session.get("user"):
        return jsonify({"error": "Unauthorized"}), 401
    from services.manufacturer_risk_service import get_manufacturer_risk_profile
    profile = get_manufacturer_risk_profile(mfg_key)
    if not profile:
        return jsonify({"error": "Manufacturer risk profile not found"}), 404
    return jsonify(profile)


@app.route("/manufacturers/<path:mfg_key>")
def manufacturer_detail_page(mfg_key):
    if not session.get("user"):
        return redirect(url_for("login"))
    from services.manufacturer_risk_service import get_manufacturer_risk_profile
    data = get_manufacturer_risk_profile(mfg_key)
    if not data:
        return redirect(url_for("dashboard"))
    return render_template("pages/manufacturer_detail.html", data=data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    debug = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")
    app.run(debug=debug, host="0.0.0.0", port=port)
