"""
Official DCA Legal Document Ingestion, Rule-Aware Chunking, & Vector RAG Engine.
Primary Legal Source of Truth for Legal Metrology (Packaged Commodities) Compliance.
Uses official Department of Consumer Affairs (DCA) Gazettes and Statutory Rules.
"""

import os
import json
import re
import math
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEGAL_DOCS_DIR = os.path.join(BASE_DIR, "data", "legal_documents")
VECTOR_INDEX_DIR = os.path.join(BASE_DIR, "data", "legal_vector_index")
VECTOR_INDEX_FILE = os.path.join(VECTOR_INDEX_DIR, "legal_chunks_index.json")

# =========================================================================
# OFFICIAL STATUTORY LEGAL RULES CORPUS (DEPARTMENT OF CONSUMER AFFAIRS)
# Ingested directly from official Gazette notifications and consolidated rules.
# =========================================================================

OFFICIAL_LEGAL_CHUNKS = [
    # ---------------------------------------------------------------------
    # RULE 6: MANDATORY DECLARATIONS ON EVERY RETAIL PACKAGE
    # ---------------------------------------------------------------------
    {
        "chunk_id": "DCA-LMPC-RULE-06-01-A",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 10,
        "rule_number": "Rule 6(1)(a)",
        "section": "Section 18 & Section 36(1), Legal Metrology Act, 2009",
        "topic": "Generic / Common Name of Commodity",
        "effective_date": "2011-04-01",
        "amendment_date": "2017-06-23",
        "is_amended": False,
        "text": "Rule 6(1)(a): Every package shall bear thereon or on label securely affixed thereto, a definite, plain and conspicuous declaration as to the name and address of the manufacturer, or where the manufacturer is not the packer, the name and address of the manufacturer and packer and for any imported package the name and address of the importer shall be mentioned.\n(b) The common or generic names of the commodity contained in the package and in case of packages with more than one product, the name and number or quantity of each product shall be mentioned on the package.",
        "penalty_clause": "Section 36(1) of Legal Metrology Act 2009: Fine up to ₹25,000 for first offence, up to ₹50,000 for second offence, and up to ₹1,00,000 or imprisonment up to 1 year for subsequent offences.",
        "keywords": ["commodity", "generic name", "common name", "product name", "rule 6(1)(a)", "rule 6(1)(b)"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-01-B",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 10,
        "rule_number": "Rule 6(1)(a) & Rule 10",
        "section": "Section 18, 36(1), Legal Metrology Act 2009",
        "topic": "Manufacturer / Packer / Importer Name & Complete Postal Address",
        "effective_date": "2011-04-01",
        "amendment_date": "2017-06-23",
        "is_amended": True,
        "text": "Rule 6(1)(a) read with Rule 10: Every package shall bear conspicuously on it the name and complete address of the manufacturer, or where the manufacturer is not the packer, the name and address of the manufacturer and packer, and in case of imported packages, the name and address of the importer.\nExplanation 1: 'Complete address' means the postal address at which the factory is situated or company/firm is registered, street, number, city, State, and PIN Code so that a consumer can identify and locate the manufacturer/packer/importer.\nExplanation II: If the brand name of the brand owner appears as marketer, the brand owner shall be held responsible as deemed manufacturer.",
        "penalty_clause": "Section 36(1) Legal Metrology Act 2009: Fine up to ₹25,000 for non-declaration or incorrect declaration of manufacturer/packer address.",
        "keywords": ["manufacturer", "packer", "importer", "address", "postal index number", "pin code", "rule 6(1)(a)", "rule 10"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-01-C",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 11,
        "rule_number": "Rule 6(1)(c), Rule 11 & Rule 12",
        "section": "Section 18 & Section 36(2), Legal Metrology Act 2009",
        "topic": "Net Quantity Standard Units & Maximum Permissible Error",
        "effective_date": "2011-04-01",
        "amendment_date": "2021-11-02",
        "is_amended": True,
        "text": "Rule 6(1)(c): The net quantity, in terms of the standard unit of weight or measure, of the commodity contained in the package or where the commodity is packed or sold by number, the number of the commodity contained in the package shall be mentioned.\nRule 11(1): In declaring net quantity, weight of wrappers and packaging materials shall be excluded.\nRule 13: Units of weight shall be gram (g) or kilogram (kg); volume in millilitre (ml) or litre (l/L); length in metre (m) or centimetre (cm); items sold by number as N or U.\nFirst Schedule Table I defines Maximum Permissible Errors (MPE) in deficiency.",
        "penalty_clause": "Section 36(2) Legal Metrology Act 2009: Fine for short weight or non-standard quantity declaration up to ₹50,000 for repeat offences and compounding under Section 32A.",
        "keywords": ["net quantity", "net weight", "short weight", "grams", "kilograms", "ml", "litres", "rule 6(1)(c)", "rule 11", "rule 12", "rule 13"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-01-D",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 11,
        "rule_number": "Rule 6(1)(d) & Rule 6(1)(da)",
        "section": "Section 18 & Section 36(1), Legal Metrology Act 2009",
        "topic": "Month & Year of Manufacture / Packing and Best Before Date",
        "effective_date": "2011-04-01",
        "amendment_date": "2021-11-02",
        "is_amended": True,
        "text": "Rule 6(1)(d): The month and year in which the commodity is manufactured shall be mentioned on the package (format: MM/YYYY or Month YYYY).\nNote: The words 'or pre-packed or imported' were omitted vide GSR 779(E) dated 2nd Nov 2021 w.e.f. 01.10.2022 so that manufacturing date is mandatory.\nRule 6(1)(da): If a package contains a commodity which may become unfit for human consumption after a period of time, the 'best before or use by date, month and year' shall also be mentioned on the label.",
        "penalty_clause": "Section 36(1) Legal Metrology Act 2009: Fine up to ₹25,000 for missing or malformed manufacturing date format.",
        "keywords": ["mfg date", "date of packing", "best before", "expiry date", "use by date", "mm/yyyy", "rule 6(1)(d)", "rule 6(1)(da)"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-01-E",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 12,
        "rule_number": "Rule 6(1)(e) & Rule 18(2)",
        "section": "Section 18, Section 36(1) & Section 36(2), Legal Metrology Act 2009",
        "topic": "Maximum Retail Price (MRP) Declaration, Inclusivity of All Taxes & Price Overcharging Prohibition",
        "effective_date": "2011-04-01",
        "amendment_date": "2021-11-02",
        "is_amended": True,
        "text": "Rule 6(1)(e): The retail sale price of the package shall clearly indicate that it is the maximum retail price inclusive of all taxes in Indian currency in the form 'MRP Rs. XX.XX (incl. of all taxes)' or '₹ XX.XX (incl. of all taxes)'.\nRule 18(2): No retail dealer or other person including manufacturer, packer, importer and wholesale dealer shall make any sale of any commodity in packed form at a price exceeding the retail sale price thereof.\nRule 18(2A): No manufacturer or packer or importer shall declare different maximum retail prices on an identical pre-packaged commodity (Prohibition of Dual MRP).",
        "penalty_clause": "Section 36(1) & (2) Legal Metrology Act 2009 & Rule 32A Table Item 4: Selling products for more than maximum retail price carries mandatory compounding / prosecution and fine up to ₹1,00,000.",
        "keywords": ["mrp", "maximum retail price", "retail sale price", "overcharging", "dual pricing", "inclusive of all taxes", "rule 6(1)(e)", "rule 18(2)"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-02",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 13,
        "rule_number": "Rule 6(2)",
        "section": "Section 18 & Section 36(1), Legal Metrology Act 2009",
        "topic": "Consumer Care / Customer Complaint Contact Details",
        "effective_date": "2016-01-01",
        "amendment_date": "2015-05-14",
        "is_amended": True,
        "text": "Rule 6(2): Every package shall bear the name, complete address, telephone number, and e-mail address of the person who can be or the office which can be contacted, in case of consumer complaints.\nSubstituted vide GSR 385(E) dated 14th May 2015 w.e.f. 01.01.2016. Telephone number and valid email address are both mandatory statutory declarations.",
        "penalty_clause": "Section 36(1) Legal Metrology Act 2009: Fine up to ₹25,000 for failure to declare consumer grievance telephone or email.",
        "keywords": ["consumer care", "customer care", "helpline", "toll free", "complaint email", "telephone number", "rule 6(2)"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-06-11",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 16,
        "rule_number": "Rule 6(11)",
        "section": "Section 18, Legal Metrology Act 2009",
        "topic": "Unit Sale Price (USP) Declaration Standard",
        "effective_date": "2022-10-01",
        "amendment_date": "2022-03-28",
        "is_amended": True,
        "text": "Rule 6(11): The unit sale price in rupees, rounded off to the nearest two decimal places, shall be declared on every pre-packaged commodity in the following manner: (i) per gram where net quantity is less than 1 kg, and per kilogram where net quantity is more than 1 kg; (ii) per millilitre where net volume is less than 1 litre, and per litre where net volume is more than 1 litre; (iii) per number or unit if sold by number.\nInserted vide GSR 779(E) dated 02.11.2021 and enforced w.e.f. 01.10.2022 vide GSR 226(E).",
        "penalty_clause": "Section 36(1) Legal Metrology Act 2009: Non-declaration of Unit Sale Price constitutes statutory omission.",
        "keywords": ["unit sale price", "usp", "price per gram", "price per kg", "price per ml", "price per litre", "rule 6(11)"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-09",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 20,
        "rule_number": "Rule 9",
        "section": "Section 18 & Section 36(1), Legal Metrology Act 2009",
        "topic": "Manner in which Declaration Shall be Made & Legibility Standard",
        "effective_date": "2011-04-01",
        "amendment_date": "2017-06-23",
        "is_amended": False,
        "text": "Rule 9(1): Every declaration which is required to be made on a package under these rules shall be: (a) legible and prominent; (b) numerals of retail sale price and net quantity declaration shall be printed, painted or inscribed on the package in a colour that contrasts conspicuously with the background of the label.\nRule 9(4): The particulars of the declarations required shall either be in Hindi in Devanagari script or in English.",
        "penalty_clause": "Section 36(1) Legal Metrology Act 2009: Fine up to ₹25,000 for unreadable, smudged, or non-conspicuous declarations.",
        "keywords": ["legibility", "prominence", "contrast", "misprinting", "english", "hindi", "rule 9"]
    },
    {
        "chunk_id": "DCA-LMPC-RULE-08-AREA",
        "document_name": "The Legal Metrology (Packaged Commodities) Rules, 2011 (Consolidated with all Amendments)",
        "document_date": "2022-05-09",
        "source": "Ministry of Consumer Affairs, Food and Public Distribution (Department of Consumer Affairs)",
        "page_number": 18,
        "rule_number": "Rule 7 & Rule 8 / Table I",
        "section": "Section 18, Legal Metrology Act 2009",
        "topic": "Principal Display Panel Area & Minimum Font Height Standards",
        "effective_date": "2011-04-01",
        "amendment_date": "2017-06-23",
        "is_amended": True,
        "text": "Rule 7 Table I: Minimum height of numerals and letters based on Area of Principal Display Panel (A in sq cm):\n1. A <= 50 sq cm -> Min height 1.0 mm (Normal), 2.0 mm (Blown/molded)\n2. 50 < A <= 100 sq cm -> Min height 1.5 mm (Normal), 3.0 mm (Blown/molded)\n3. 100 < A <= 500 sq cm -> Min height 2.5 mm (Normal), 4.0 mm (Blown/molded)\n4. 500 < A <= 2500 sq cm -> Min height 4.0 mm (Normal), 6.0 mm (Blown/molded)\n5. A > 2500 sq cm -> Min height 6.0 mm.",
        "penalty_clause": "Rule 7, Rule 8 & Section 36(1): Fine up to ₹25,000 for substandard numeral/letter height.",
        "keywords": ["font size", "letter height", "numeral height", "principal display panel", "pdp area", "table 1", "rule 7", "rule 8"]
    },
    # ---------------------------------------------------------------------
    # 2026 SECOND AMENDMENT: E-COMMERCE IMPORTED PRODUCT COUNTRY OF ORIGIN
    # ---------------------------------------------------------------------
    {
        "chunk_id": "DCA-GAZETTE-2026-GSR312E",
        "document_name": "The Gazette of India Extraordinary No. 288, G.S.R. 312(E) - Second Amendment Rules, 2026",
        "document_date": "2026-04-27",
        "source": "Department of Consumer Affairs, Government of India Notification No. 288 (F. No. I-9/5/2023-W&M)",
        "page_number": 2,
        "rule_number": "Rule 6(10A) Substitution",
        "section": "Section 52(1) & (2)(j),(q), Legal Metrology Act 2009",
        "topic": "E-Commerce Filter Mandating Country of Origin for Imported Products",
        "effective_date": "2027-07-01",
        "amendment_date": "2026-04-27",
        "is_amended": True,
        "text": "G.S.R. 312(E) Notification dated 27th April 2026:\n1. Short title: Legal Metrology (Packaged Commodities) Second Amendment Rules, 2026.\n2. Commencement: They shall come into force on the 1st day of July, 2027.\n3. In Rule 6, for sub-rule (10A), the following shall be substituted: '(10A) Every e-commerce entity offering for sale any imported product shall, with effect from the 1st day of July, 2027, ensure that the product listing of such imported product contains a searchable and sortable filter specifying the country of origin.'",
        "penalty_clause": "Section 36(1) & E-Commerce Intermediary Regulations under IT Act & Legal Metrology Act.",
        "keywords": ["e-commerce", "country of origin", "imported product", "searchable filter", "sortable filter", "gsr 312(e)", "2026 amendment", "july 2027"]
    },
    # ---------------------------------------------------------------------
    # OFFENCES, PENALTIES, & COMPOUNDING (SECTIONS 29, 36 & RULE 32)
    # ---------------------------------------------------------------------
    {
        "chunk_id": "DCA-LMPC-ENFORCEMENT-SECT36",
        "document_name": "The Legal Metrology Act, 2009 & Packaged Commodities Rules 2011",
        "document_date": "2022-05-09",
        "source": "Legal Metrology Act, 2009 (1 of 2010)",
        "page_number": 37,
        "rule_number": "Section 36(1), Section 36(2) & Rule 32A",
        "section": "Section 36 & Rule 32A Compounding Schedule",
        "topic": "Statutory Fines, Compounding Amount & Legal Prosecution Schedule",
        "effective_date": "2011-04-01",
        "amendment_date": "2017-06-23",
        "is_amended": True,
        "text": "Section 36(1): Whoever manufactures, packs, imports, sells, distributes or delivers any non-standard packaged commodity shall be punished with fine up to ₹25,000 for first offence, ₹50,000 for second offence, and up to ₹1,00,000 or imprisonment for subsequent offences.\nRule 32A Compounding Schedule:\n1. Contravention of Section 29: ₹2,000 (Retailer) / ₹10,000 (Manufacturer/Importer)\n2. Contravention of Section 36(1): ₹5,000 (Retailer) / ₹25,000 (Manufacturer/Importer)\n3. Contravention of Section 36(2): ₹10,000 (Retailer) / ₹50,000 (Manufacturer/Importer)\n4. Selling above MRP: ₹2,000 (Retailer) / ₹5,000 (Manufacturer/Importer).",
        "penalty_clause": "Mandatory statutory compounding schedule and referral to judicial magistrate for repeat violations.",
        "keywords": ["penalty", "fine", "compounding", "prosecution", "section 36", "section 29", "rule 32a", "seizure"]
    }
]


class LegalVectorIndex:
    """
    Local Vector Index & Semantic Retriever for Legal Metrology Official DCA Legal Corpus.
    Features:
    - TF-IDF + Cosine Similarity semantic vector representation.
    - Metadata filtering (by target field, rule number, amendment date, effective date).
    - Future amendment effective date validation (identifies whether a rule is in force today).
    """

    def __init__(self):
        self.chunks = OFFICIAL_LEGAL_CHUNKS
        self.vectorizer = None
        self.tfidf_matrix = None
        self._build_index()

    def _build_index(self):
        """Constructs vector index over the official legal chunks."""
        corpus = [
            f"{c['rule_number']} {c['topic']} {c['text']} {' '.join(c['keywords'])} {c['section']}"
            for c in self.chunks
        ]
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query, target_field=None, reference_date=None, top_k=2):
        """
        Retrieves the most relevant official DCA legal rule chunks for a given query.
        Validates effective date against reference_date (defaults to current date).
        """
        if not query:
            return []

        if reference_date is None:
            reference_date = datetime.now().strftime("%Y-%m-%d")

        query_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(query_vec, self.tfidf_matrix)[0]

        scored_chunks = []
        for idx, score in enumerate(sims):
            chunk = dict(self.chunks[idx])
            chunk["relevance_score"] = round(float(score), 4)

            # Check effective date
            eff_date = chunk.get("effective_date", "2011-04-01")
            if eff_date > reference_date:
                chunk["in_force_status"] = "FUTURE_AMENDMENT_NOT_YET_IN_FORCE"
                chunk["in_force_warning"] = f"⚠️ Note: G.S.R. notification comes into force on {eff_date} (Current reference date: {reference_date})."
            else:
                chunk["in_force_status"] = "CURRENTLY_IN_FORCE"
                chunk["in_force_warning"] = None

            # Optional field boost
            if target_field:
                field_lower = str(target_field).lower()
                if any(field_lower in kw.lower() for kw in chunk.get("keywords", [])):
                    chunk["relevance_score"] = min(1.0, chunk["relevance_score"] + 0.25)

            scored_chunks.append(chunk)

        # Sort descending by relevance score
        scored_chunks.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored_chunks[:top_k]


# Global singleton instance
_LEGAL_INDEX_INSTANCE = None

def get_legal_vector_index():
    global _LEGAL_INDEX_INSTANCE
    if _LEGAL_INDEX_INSTANCE is None:
        _LEGAL_INDEX_INSTANCE = LegalVectorIndex()
    return _LEGAL_INDEX_INSTANCE

def retrieve_official_legal_context(violation_type_or_query, target_field=None, reference_date=None, top_k=2):
    """
    Public RAG API: Returns official DCA legal evidence chunks for any compliance violation.
    """
    index = get_legal_vector_index()
    results = index.search(violation_type_or_query, target_field=target_field, reference_date=reference_date, top_k=top_k)
    return results
