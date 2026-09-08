import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ocr_service import extract_text_with_metadata
from services.compliance_engine import extract_declarations, evaluate_compliance_rules, validate_mfg_date, check_text_similarity, extract_price
from services.master_dataset_service import find_master_product_match
from services.reference_data_service import ReferenceProfileManager

def run_regression_tests():
    print("==========================================================")
    print("RUNNING LEGAL METROLOGY COMPLIANCE ENGINE REGRESSION SUITE")
    print("==========================================================\n")

    passed_tests = 0
    total_tests = 0

    # --------------------------------------------------------
    # TEST 1: ALOO BHUJIA IMAGE (MISSING MRP & ADDRESS MISMATCH)
    # --------------------------------------------------------
    total_tests += 1
    aloo_image = "uploads/ChatGPT Image Sep 3, 2026, 08_30_22 AM.png"
    if os.path.exists(aloo_image):
        ocr_meta = extract_text_with_metadata(aloo_image)
        declarations = extract_declarations(ocr_meta["ocr_text"])
        declarations["raw_ocr_text"] = ocr_meta["raw_ocr_text"]
        report = evaluate_compliance_rules(declarations, ocr_quality=ocr_meta)

        mrp_ok = "Missing" in declarations["mrp"] and report["field_results"]["mrp"]["status"] == "NON_COMPLIANT" and report["dataset_result"]["mrp_discrepancy"] is None
        mfg_ok = report["field_results"]["manufacturer"]["status"] == "MANUFACTURER_MISMATCH"
        date_ok = not validate_mfg_date(declarations["mfg_date"])["is_valid"]

        if mrp_ok and mfg_ok and date_ok:
            print("✅ TEST 1 PASSED: Aloo Bhujia Label Evaluation (MRP Missing + Address Mismatch + Date Format)")
            passed_tests += 1
        else:
            print(f"❌ TEST 1 FAILED: MRP OK={mrp_ok}, MFG OK={mfg_ok}, Date OK={date_ok}")
    else:
        print(f"⚠️ TEST 1 SKIPPED: Image file not found ({aloo_image})")

    # --------------------------------------------------------
    # TEST 2: LOTTE CHOCO PIE FIELD EXTRACTION, MRP ₹ 1/-, FULL EMAIL, PHONE & COMPANY MATCH
    # --------------------------------------------------------
    total_tests += 1
    sample_lotte_ocr = """
    LOTTE CHOCO PIE
    LOTTE INDIA CORPORATION LIMITED
    NET WEIGHT : 414 g (12 N x 34.5 g)
    MRP ₹ 1/- (Incl. of all taxes)
    MFG. DATE : 01/05/2024
    EXPIRY DATE : 30/11/2024
    For Consumer Feedback Contact :
    Toll Free : 1800 5999059
    Email : customercare@lotteindia.com
    FSSAI Lic. No. 10014042001600
    """
    lotte_decls = extract_declarations(sample_lotte_ocr)
    lotte_decls["raw_ocr_text"] = sample_lotte_ocr

    lotte_comm_ok = lotte_decls["commodity"] == "Lotte Choco Pie"
    lotte_mrp_ok = extract_price(lotte_decls["mrp"]) == 1.0
    lotte_qty_ok = lotte_decls["net_qty"] == "414 g"
    lotte_email_ok = "customercare@lotteindia.com" in lotte_decls["consumer_care"]
    lotte_fssai_ok = lotte_decls["fssai_lic"] == "10014042001600"

    comp_sim = check_text_similarity("LOTTE INDIA CORPORATION LIMITED", "Lotte India Corporation Limited, Chennai, Tamil Nadu")
    company_match_ok = comp_sim["status"] == "MATCHED"

    if lotte_comm_ok and lotte_mrp_ok and lotte_qty_ok and lotte_email_ok and lotte_fssai_ok and company_match_ok:
        print("✅ TEST 2 PASSED: Lotte Choco Pie (MRP ₹ 1/- + Full Email + Company Name 100% Match)")
        passed_tests += 1
    else:
        print(f"❌ TEST 2 FAILED: Comm={lotte_comm_ok}, MRP={lotte_mrp_ok}, Qty={lotte_qty_ok}, Email={lotte_email_ok}, CompanyMatch={company_match_ok}")

    # --------------------------------------------------------
    # TEST 4: DEDICATED NUMERIC MRP COMPARATOR SUITE (TESTS A-E)
    # --------------------------------------------------------
    from services.compliance_engine import compare_mrp

    # Test A: OCR = ₹1/-, Master = ₹1 -> MATCHED
    t_a = compare_mrp("₹1/-", "₹1")
    res_a = t_a["status"] == "MATCHED" and t_a["is_equal"]

    # Test B: OCR = ₹1/-, Master = ₹110 -> MISMATCH
    t_b = compare_mrp("₹1/-", "₹110")
    res_b = t_b["status"] == "MISMATCH" and not t_b["is_equal"]

    # Test C: OCR = ₹110.00, Master = ₹110 -> MATCHED
    t_c = compare_mrp("₹110.00", "₹110")
    res_c = t_c["status"] == "MATCHED" and t_c["is_equal"]

    # Test D: OCR = ₹120, Master = ₹110 -> MISMATCH (any numeric difference)
    t_d = compare_mrp("₹120", "₹110")
    res_d = t_d["status"] == "MISMATCH" and not t_d["is_equal"]

    # Test E: OCR = MISSING, Master = ₹110 -> MISSING
    t_e = compare_mrp("NOT DETECTED (Missing)", "₹110")
    res_e = t_e["status"] == "MISSING" and not t_e["is_equal"]

    if res_a and res_b and res_c and res_d and res_e:
        print("✅ TEST 4 PASSED: Numeric MRP Comparator Suite (Tests A, B, C, D, E)")
        passed_tests += 1
        total_tests += 1
    else:
        print(f"❌ TEST 4 FAILED: A={res_a}, B={res_b}, C={res_c}, D={res_d}, E={res_e}")
        total_tests += 1

    # --------------------------------------------------------
    # TEST 5: OFFICIAL DCA LEGAL RAG RETRIEVAL & EFFECTIVE DATE TEST
    # --------------------------------------------------------
    total_tests += 1
    from services.legal_document_ingestion import retrieve_official_legal_context

    rag_mrp = retrieve_official_legal_context("MRP Mismatch overcharging", target_field="mrp", top_k=1)
    rag_mrp_ok = len(rag_mrp) > 0 and "Rule 6(1)(e)" in rag_mrp[0]["rule_number"] and rag_mrp[0]["in_force_status"] == "CURRENTLY_IN_FORCE"

    rag_ecommerce = retrieve_official_legal_context("E-commerce country of origin filter", target_field="country_of_origin", top_k=1)
    rag_ecom_ok = len(rag_ecommerce) > 0 and rag_ecommerce[0]["in_force_status"] == "FUTURE_AMENDMENT_NOT_YET_IN_FORCE"

    if rag_mrp_ok and rag_ecom_ok:
        print("✅ TEST 5 PASSED: Official DCA Legal RAG & Vector Index Retrieval (Rule 6(1)(e) & 2026 Amendment Future Status)")
        passed_tests += 1
    else:
        print(f"❌ TEST 5 FAILED: MRP RAG={rag_mrp_ok}, E-Commerce RAG={rag_ecom_ok}")

    # --------------------------------------------------------
    # TEST 6: MANUFACTURER PORTFOLIO RISK & REPEAT VIOLATION ENGINE
    # --------------------------------------------------------
    total_tests += 1
    from services.manufacturer_risk_service import (
        normalize_manufacturer_name, record_scan_manufacturer_risk,
        get_manufacturer_risk_profile, init_manufacturer_risk_tables
    )

    init_manufacturer_risk_tables()
    # Normalize tests
    n1 = normalize_manufacturer_name("ABC Foods Pvt. Ltd.")
    n2 = normalize_manufacturer_name("ABC Foods Private Limited")
    n3 = normalize_manufacturer_name("XYZ Foods Pvt Ltd")
    norm_ok = (n1 == n2 == "abc foods") and (n1 != n3)

    # Ingestion test
    mfg_res1 = record_scan_manufacturer_risk(
        declarations={"commodity": "Test Biscuit X", "manufacturer": "ABC Foods Pvt. Ltd."},
        compliance_report={"field_results": {"mrp": {"status": "NON_COMPLIANT", "message": "❌ MRP MISMATCH"}}}
    )
    mfg_res2 = record_scan_manufacturer_risk(
        declarations={"commodity": "Test Biscuit Y", "manufacturer": "ABC Foods Private Limited"},
        compliance_report={"field_results": {"mrp": {"status": "NON_COMPLIANT", "message": "❌ MRP MISMATCH"}}}
    )
    mfg_profile = get_manufacturer_risk_profile("abc foods")
    mfg_ok = (
        norm_ok and 
        mfg_profile is not None and 
        mfg_profile["profile"]["unique_products_count"] >= 2 and
        mfg_profile["profile"]["risk_score"] >= 30
    )

    if mfg_ok:
        print("✅ TEST 6 PASSED: Manufacturer Risk Engine (Normalized Entity Mapping + Multi-Product Repeat Violations)")
        passed_tests += 1
    else:
        print(f"❌ TEST 6 FAILED: Norm={norm_ok}, Profile={mfg_ok}")

    # --------------------------------------------------------
    # SUMMARY REPORT
    # --------------------------------------------------------
    print("\n----------------------------------------------------------")
    print(f"REGRESSION SUITE RESULTS: {passed_tests}/{total_tests} TESTS PASSED")
    print("----------------------------------------------------------\n")

    if passed_tests == total_tests:
        return 0
    else:
        return 1

if __name__ == "__main__":
    sys.exit(run_regression_tests())
