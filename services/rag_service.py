"""
Statutory RAG (Retrieval-Augmented Generation) & Legal Metrology Assistant Service.
Uses official Department of Consumer Affairs (DCA) legal document vector index
and Ollama local AI layer for authoritative legal explanations without hallucination.
"""

import os
import json
from services.legal_document_ingestion import retrieve_official_legal_context
from services.ollama_service import generate_ollama_legal_explanation, is_ollama_online, OLLAMA_MODEL


def run_rag_agent_deep_comparison(declarations, dataset_result, ocr_text="", compliance_report=None):
    """
    Core Statutory RAG Pipeline:
    1. Collects confirmed discrepancies from Rule Engine & Master Dataset.
    2. Constructs targeted semantic queries.
    3. Searches the official DCA legal vector database.
    4. Validates retrieved legal rules against current/future effective dates.
    5. Dispatches retrieved statutory evidence + detected facts to Ollama.
    6. Returns structured statutory compliance report with citations.
    """
    if isinstance(ocr_text, dict) and compliance_report is None:
        compliance_report = ocr_text
        ocr_text = declarations.get("raw_ocr_text", "")

    dataset_discrepancies = dataset_result.get("dataset_discrepancies", [])
    field_results = compliance_report.get("field_results", {}) if compliance_report else {}

    # 1. Identify all triggered statutory violation topics
    violation_queries = []
    target_fields = []

    for f_name, f_val in field_results.items():
        st = f_val.get("status")
        msg = f_val.get("message", "")
        if st in ["NON_COMPLIANT", "MANUFACTURER_MISMATCH", "QUANTITY_DEFICIT", "MISSING"]:
            violation_queries.append(f"{f_name} {msg}")
            target_fields.append(f_name)

    for disc in dataset_discrepancies:
        violation_queries.append(disc)

    # 2. Retrieve official DCA legal chunks for each violation
    retrieved_chunks = []
    seen_chunk_ids = set()

    if violation_queries:
        for idx, query_text in enumerate(violation_queries[:4]):
            target_f = target_fields[idx] if idx < len(target_fields) else None
            chunks = retrieve_official_legal_context(query_text, target_field=target_f, top_k=2)
            for c in chunks:
                if c["chunk_id"] not in seen_chunk_ids:
                    seen_chunk_ids.add(c["chunk_id"])
                    retrieved_chunks.append(c)

                    # Log RAG Debug Output
                    print(
                        f"[RAG DEBUG] VIOLATION: '{query_text[:50]}' | "
                        f"RETRIEVED RULE: '{c['rule_number']}' ({c['topic']}) | "
                        f"SOURCE: '{c['document_name']}' [Page {c['page_number']}] | "
                        f"EFFECTIVE DATE: {c['effective_date']} | "
                        f"STATUS: {c['in_force_status']} | "
                        f"SCORE: {c['relevance_score']}"
                    )
    else:
        # Default compliance reference chunks
        chunks = retrieve_official_legal_context("Mandatory declarations on retail package", top_k=2)
        retrieved_chunks = chunks

    # 3. Generate synthesis via Ollama (or deterministic statutory fallback)
    master_product = compliance_report.get("master_product") if compliance_report else None
    category_info = compliance_report.get("category_info") if compliance_report else None

    all_discrepancies = list(dataset_discrepancies)
    for f_name, f_val in field_results.items():
        if f_val.get("status") in ["NON_COMPLIANT", "MANUFACTURER_MISMATCH"] and f_val.get("message") not in all_discrepancies:
            all_discrepancies.append(f"{f_name.upper()}: {f_val.get('message')}")

    explanation = generate_ollama_legal_explanation(
        discrepancies=all_discrepancies,
        retrieved_legal_chunks=retrieved_chunks,
        scanned_declarations=declarations,
        master_product=master_product,
        category_info=category_info
    )

    return explanation


def answer_legal_metrology_query(query, scan_context=None):
    """
    Hybrid Conversational & Statutory RAG Chatbot:
    - Answers legal metrology questions using official DCA legal corpus.
    - Cites specific Rules, Schedules, and Penalties.
    """
    if not query or not query.strip():
        return "Hello! 👋 I'm your LegalMetrix AI Assistant. Ask me any statutory legal question regarding Legal Metrology (Packaged Commodities) Rules!"

    q_lower = query.strip().lower()

    # Conversational small-talk
    greetings = ["hi", "hello", "hey", "namaste", "good morning", "good afternoon", "greetings"]
    if any(q_lower == g or q_lower.startswith(g + " ") for g in greetings):
        return "Hello! 👋 I'm your LegalMetrix AI Statutory Assistant. Ask me about packaged commodity rules, mandatory declarations, MRP requirements, or recent amendments!"

    # Retrieve official legal chunks from vector index
    retrieved = retrieve_official_legal_context(query, top_k=2)
    if not retrieved or retrieved[0]["relevance_score"] < 0.15:
        return (
            "⚖️ Legal Metrology Statutory Database Query:\n"
            "Under the Legal Metrology (Packaged Commodities) Rules, 2011, all retail packages must declare:\n"
            "1. Generic Name (Rule 6(1)(a))\n"
            "2. Manufacturer / Packer Name & Address (Rule 6(1)(b))\n"
            "3. Net Quantity in SI Units (Rule 6(1)(c))\n"
            "4. Manufacturing Date in MM/YYYY (Rule 6(1)(d))\n"
            "5. Maximum Retail Price (MRP) incl. of all taxes (Rule 6(1)(e))\n"
            "6. Consumer Care Contact Phone & Email (Rule 6(2)).\n"
            "For specific queries, please mention the parameter (e.g. MRP, font height, e-commerce country of origin)."
        )

    # Format response using top retrieved chunks
    response_lines = ["⚖️ Official Statutory Legal Metrology Reference:"]
    for c in retrieved:
        in_force_note = f" (Effective: {c['effective_date']})"
        if c.get("in_force_warning"):
            in_force_note += f" - {c['in_force_warning']}"
        response_lines.append(f"\n📜 {c['rule_number']}: {c['topic']}{in_force_note}")
        response_lines.append(f"• Document: {c['document_name']} [Page {c['page_number']}]")
        response_lines.append(f"• Provision: {c['text']}")
        response_lines.append(f"• Enforcement & Penalty: {c['penalty_clause']}")

    return "\n".join(response_lines)
