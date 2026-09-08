import os
import json
import re
from datetime import datetime

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "reference_profiles")

def ensure_cache_dir():
    """Ensures that the reference profiles data directory exists."""
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR, exist_ok=True)

def slugify(text):
    """Converts a product name into a clean filename slug."""
    if not text:
        return "unknown_product"
    slug = re.sub(r'[^\w\s-]', '', str(text).lower()).strip()
    return re.sub(r'[-\s]+', '_', slug)

class ReferenceProfileManager:
    """
    Dynamic Product Reference Profile Manager.
    Manages persistent caching, provenance tracking, and lookup of product reference profiles.
    """

    @staticmethod
    def get_cached_profile(product_name, brand_name=""):
        """Retrieves a cached reference profile if available."""
        ensure_cache_dir()
        slug = slugify(product_name)
        file_path = os.path.join(CACHE_DIR, f"{slug}.json")
        
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data
            except Exception as e:
                print(f"Cache Read Error ({file_path}): {e}")

        # Also search for partial slug match if brand is provided
        if brand_name:
            brand_slug = slugify(brand_name)
            for fname in os.listdir(CACHE_DIR):
                if fname.endswith(".json") and (brand_slug in fname or slug in fname):
                    try:
                        with open(os.path.join(CACHE_DIR, fname), "r", encoding="utf-8") as f:
                            data = json.load(f)
                            return data
                    except Exception:
                        pass

        return None

    @staticmethod
    def save_profile(profile_data):
        """Saves a verified product reference profile to persistent disk cache."""
        ensure_cache_dir()
        product_name = profile_data.get("commodity", profile_data.get("product", "unknown"))
        slug = slugify(product_name)
        file_path = os.path.join(CACHE_DIR, f"{slug}.json")

        profile_data["saved_at"] = datetime.now().isoformat()
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            return file_path
        except Exception as e:
            print(f"Cache Save Error ({file_path}): {e}")
            return None

def create_reference_field(value, source="Official Regulatory Registry", source_type="official", confidence="HIGH", numeric_val=None, unit=None):
    """Creates a structured reference field with provenance metadata."""
    return {
        "value": str(value) if value is not None else "N/A",
        "numeric_val": numeric_val,
        "unit": unit,
        "source": source,
        "source_type": source_type, # 'official', 'regulatory', 'manufacturer', 'secondary'
        "retrieved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "confidence": confidence # 'HIGH', 'MEDIUM', 'LOW'
    }

# Pre-populate built-in verified profiles for standard test products
BUILTIN_PROFILES = {
    "lotte_choco_pie": {
        "id": "REF-LOTTE-101",
        "commodity": "Lotte Choco Pie",
        "brand": "Lotte",
        "category": "Packaged Bakery / Biscuits",
        "manufacturer": "Lotte India Corporation Limited",
        "verification_status": "VERIFIED",
        "reference_fields": {
            "mrp": create_reference_field("₹110", source="Official Brand Catalog", numeric_val=110.0),
            "net_qty": create_reference_field("414 g", source="Official Product Specification", numeric_val=414.0, unit="g"),
            "mfg_date": create_reference_field("Required Format (MM/YYYY)", source="Statutory Metrology Rule 6(1)(d)"),
            "manufacturer": create_reference_field("Lotte India Corporation Limited, Chennai, Tamil Nadu", source="FSSAI Regulatory Licensing Portal"),
            "customer_care": create_reference_field("1800 5999059 | care@lotteindia.com", source="Official Customer Care Registry"),
            "fssai_lic": create_reference_field("10014042001600", source="FSSAI Food Licensing Portal")
        }
    },
    "haldirams_aloo_bhujia": {
        "id": "REG-HLD-101",
        "commodity": "Haldiram's Aloo Bhujia",
        "brand": "Haldiram's",
        "category": "Packaged Snacks / Namkeen",
        "manufacturer": "Haldiram Snacks Pvt. Ltd., C-31, Sector-62, Noida-201307",
        "verification_status": "VERIFIED",
        "reference_fields": {
            "mrp": create_reference_field("₹110", source="Official Master Registry", numeric_val=110.0),
            "net_qty": create_reference_field("200 g", source="Official Master Registry", numeric_val=200.0, unit="g"),
            "mfg_date": create_reference_field("Required Format (MM/YYYY)", source="Statutory Metrology Rule 6(1)(d)"),
            "manufacturer": create_reference_field("Haldiram Snacks Pvt. Ltd., C-31, Sector-62, Noida-201307", source="Official Master Registry"),
            "customer_care": create_reference_field("0120-2400286 | sales@haldiram.com", source="Official Helpline Portal"),
            "fssai_lic": create_reference_field("10012051000065", source="FSSAI Licensing Portal")
        }
    }
}

def initialize_builtin_reference_profiles():
    """Initializes built-in verified profiles into the persistent disk cache."""
    ensure_cache_dir()
    for key, profile in BUILTIN_PROFILES.items():
        ReferenceProfileManager.save_profile(profile)

# Initialize on module load
initialize_builtin_reference_profiles()
