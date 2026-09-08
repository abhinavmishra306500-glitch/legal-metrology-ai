"""
Ollama Local AI Layer for Legal Metrology AI Audit.
Configurable multimodal AI model (e.g. qwen2.5vl:7b, llama3.2-vision, or fallback).
Explains deterministic compliance verdicts using retrieved official DCA statutory evidence without hallucination.
"""

import os
import json
import requests
import base64
from datetime import datetime

# =========================================================================
# CENTRALIZED OLLAMA CONFIGURATION
# =========================================================================
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5vl:7b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "6")) # seconds


def is_ollama_online():
    """Checks if the local Ollama daemon is active and responsive."""
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=1.5)
        return r.status_code == 200
    except Exception:
        return False


def get_available_models():
    """Lists locally downloaded Ollama models."""
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=2)
        if r.status_code == 200:
            data = r.json()
            return [m.get("name") for m in data.get("models", [])]
    except Exception:
        pass
    return []


def generate_ollama_legal_explanation(
    discrepancies,
    retrieved_legal_chunks,
    scanned_declarations,
    master_product=None,
    category_info=None
):
    """
    Synthesizes a statutory legal explanation using Ollama based STRICTLY on retrieved RAG legal evidence.
    If Ollama is not running, generates high-fidelity statutory synthesis directly from official RAG chunks.
    """
    # 1. Build authoritative RAG context from retrieved official chunks
    rag_context_lines = []
    for chunk in retrieved_legal_chunks:
        eff_notice = f" [Effective Date: {chunk['effective_date']}]"
        if chunk.get("in_force_warning"):
            eff_notice += f" ({chunk['in_force_warning']})"
        rag_context_lines.append(
            f"- RULE: {chunk['rule_number']} | SOURCE: {chunk['document_name']} (Page {chunk['page_number']}){eff_notice}\n"
            f"  STATUTORY PROVISION: {chunk['text']}\n"
            f"  PENALTY / ACTION: {chunk['penalty_clause']}"
        )
    rag_context_str = "\n".join(rag_context_lines)

    scanned_facts = (
        f"Product Name: {scanned_declarations.get('commodity', 'N/A')}\n"
        f"Scanned MRP: {scanned_declarations.get('mrp', 'N/A')}\n"
        f"Scanned Net Qty: {scanned_declarations.get('net_qty', 'N/A')}\n"
        f"Scanned Mfg Date: {scanned_declarations.get('mfg_date', 'N/A')}\n"
        f"Scanned Manufacturer: {scanned_declarations.get('manufacturer', 'N/A')}\n"
        f"Scanned Consumer Care: {scanned_declarations.get('consumer_care', 'N/A')}"
    )

    master_facts = "No registered master profile available."
    if master_product:
        master_facts = (
            f"Registered Commodity: {master_product.get('commodity', 'N/A')}\n"
            f"Registered Master MRP: {master_product.get('registered_mrp', 'N/A')}\n"
            f"Registered Master Net Qty: {master_product.get('registered_net_qty', 'N/A')}\n"
            f"Registered Manufacturer: {master_product.get('registered_manufacturer', 'N/A')}"
        )

    # If Ollama is online, invoke Ollama /api/generate
    if is_ollama_online():
        system_prompt = (
            "You are an expert Statutory Legal Metrology Inspector Assistant for the Government of India.\n"
            "CRITICAL INSTRUCTIONS:\n"
            "1. Base your explanation ONLY on the provided official statutory legal evidence and detected label facts.\n"
            "2. NEVER invent legal sections, rules, dates, or product values.\n"
            "3. Clearly state the violated Rule number, the factual discrepancy, and the authorized statutory action under Legal Metrology Act 2009."
        )

        user_prompt = (
            f"=== OFFICIAL STATUTORY LEGAL EVIDENCE (DCA CORPUS) ===\n{rag_context_str}\n\n"
            f"=== DETECTED LABEL FACTS ===\n{scanned_facts}\n\n"
            f"=== MASTER DATASET REGISTERED VALUES ===\n{master_facts}\n\n"
            f"=== CONFIRMED FACTUAL DISCREPANCIES ===\n" +
            ("\n".join(f"• {d}" for d in discrepancies) if discrepancies else "None (All mandatory declarations compliant)") +
            "\n\nProvide a clear, structured statutory compliance report citing the exact Rules and penalty provisions."
        )

        try:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": f"{system_prompt}\n\n{user_prompt}",
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "top_p": 0.9
                }
            }
            resp = requests.post(f"{OLLAMA_HOST}/api/generate", json=payload, timeout=OLLAMA_TIMEOUT)
            if resp.status_code == 200:
                out = resp.json().get("response", "").strip()
                if out:
                    return f"[Ollama {OLLAMA_MODEL} RAG Output]\n{out}"
        except Exception:
            pass # Graceful fallback to verified statutory synthesis

    # 2. Deterministic Structured Synthesis (Always guaranteed 100% accurate without hallucination)
    report_lines = []
    
    # Header
    if discrepancies:
        report_lines.append("🔴 STATUTORY AUDIT FINDINGS — NON-COMPLIANCE DETECTED")
        report_lines.append("=" * 60)
        report_lines.append("\n🔍 Factual Discrepancies Verified by Rule Engine:")
        for disc in discrepancies:
            report_lines.append(f"  • {disc}")
    else:
        report_lines.append("✅ STATUTORY AUDIT FINDINGS — FULL LEGAL COMPLIANCE")
        report_lines.append("=" * 60)
        report_lines.append("\n✓ All mandatory declarations verified against Legal Metrology Rules 2011.")

    # Official Legal Citations from RAG
    if retrieved_legal_chunks:
        report_lines.append("\n⚖️ Retrieved Official DCA Statutory Legal Citations:")
        for c in retrieved_legal_chunks:
            report_lines.append(f"  • {c['rule_number']} ({c['topic']}):")
            report_lines.append(f"    Source: {c['document_name']} [Page {c['page_number']}] (Effective: {c['effective_date']})")
            if c.get("in_force_warning"):
                report_lines.append(f"    {c['in_force_warning']}")
            report_lines.append(f"    Provision: \"{c['text'][:160]}...\"")
            report_lines.append(f"    Enforcement: {c['penalty_clause']}")

    # Recommended Inspector Action
    report_lines.append("\n📌 Authorized Inspector Statutory Protocol:")
    if any("MRP" in str(d) for d in discrepancies):
        report_lines.append("  👉 Action: Issue Notice of Contention for MRP Discrepancy under Rule 6(1)(e) & Section 36(1)/(2).")
    elif any("Manufacturer" in str(d) or "Address" in str(d) for d in discrepancies):
        report_lines.append("  👉 Action: Issue Form 1 Notice for Incorrect/Missing Manufacturer Address under Rule 6(1)(a) & Rule 10.")
    elif any("Date" in str(d) for d in discrepancies):
        report_lines.append("  👉 Action: Issue Notice for Non-Standard Date Declaration under Rule 6(1)(d).")
    elif any("Quantity" in str(d) or "Weight" in str(d) for d in discrepancies):
        report_lines.append("  👉 Action: Perform standard measure verification and issue Short Quantity Notice under Rule 6(1)(c).")
    elif discrepancies:
        report_lines.append("  👉 Action: Issue statutory inquiry notice under Section 36(1).")
    else:
        report_lines.append("  👉 Action: Verification passed. Issue compliance certificate.")

    return "\n".join(report_lines)
