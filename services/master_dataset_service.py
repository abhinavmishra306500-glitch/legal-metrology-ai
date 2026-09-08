# Master Registered Packaged Commodities Dataset
# Authoritative statutory registry for legal metrology verification

import re
from rapidfuzz import fuzz
from services.reference_data_service import ReferenceProfileManager

MASTER_PRODUCTS_DATASET = [
    # =========================================================
    # HALDIRAM'S REGISTERED PRODUCT CATALOG (MULTI-SKU)
    # =========================================================
    {
        "id": "REG-HLD-101-440G",
        "commodity": "Haldiram's Aloo Bhujia",
        "category": "Packaged Snacks / Namkeen",
        "brand": "Haldiram's",
        "barcode": "8904063214339",
        "registered_mrp": "₹110",
        "registered_mrp_val": 110.0,
        "registered_net_qty": "440 g",
        "registered_net_qty_val": 440.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt. Ltd., C-3, Sector-67, Noida-201307",
        "customer_care_address": "Haldiram Snacks Pvt. Ltd., C-31, Sector-62, Noida-201307",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "0120-2400286 | sales@haldiram.com",
        "fssai_lic": "10012051000020"
    },
    {
        "id": "REG-HLD-101-200G",
        "commodity": "Haldiram's Aloo Bhujia",
        "category": "Packaged Snacks / Namkeen",
        "brand": "Haldiram's",
        "barcode": "8904004401412",
        "registered_mrp": "₹110",
        "registered_mrp_val": 110.0,
        "registered_net_qty": "200 g",
        "registered_net_qty_val": 200.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt. Ltd., C-31, Sector-62, Noida-201307",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "0120-2400286 | sales@haldiram.com",
        "fssai_lic": "10012051000065"
    },
    {
        "id": "REG-HLD-102",
        "commodity": "Haldiram's Nagpur Moong Dal",
        "category": "Packaged Snacks / Namkeen",
        "brand": "Haldiram's",
        "barcode": "8904004401528",
        "registered_mrp": "₹55",
        "registered_mrp_val": 55.0,
        "registered_net_qty": "200 g",
        "registered_net_qty_val": 200.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Foods International Pvt Ltd, Kapsi, Bhandara Road, Nagpur - 440035",
        "min_font_size_mm": "2.5",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800-209-4444 | support@haldiramsnagpur.com"
    },
    {
        "id": "REG-HLD-103",
        "commodity": "Haldiram's Nagpur Soan Papdi",
        "category": "Packaged Sweets",
        "brand": "Haldiram's",
        "barcode": "8904004401634",
        "registered_mrp": "₹140",
        "registered_mrp_val": 140.0,
        "registered_net_qty": "500 g",
        "registered_net_qty_val": 500.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt Ltd, Sector 63, Noida, Uttar Pradesh - 201307",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 2.0,
        "customer_care": "0120-2400010 | care@haldiram.com"
    },
    {
        "id": "REG-HLD-104",
        "commodity": "Haldiram's Nagpur Khatta Meetha",
        "category": "Packaged Snacks / Namkeen",
        "brand": "Haldiram's",
        "barcode": "8904004401740",
        "registered_mrp": "₹105",
        "registered_mrp_val": 105.0,
        "registered_net_qty": "400 g",
        "registered_net_qty_val": 400.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt Ltd, New Delhi - 110044",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "customercare@haldiram.com"
    },
    {
        "id": "REG-HLD-105",
        "commodity": "Haldiram's Nagpur All In One Mixture",
        "category": "Packaged Snacks / Namkeen",
        "brand": "Haldiram's",
        "barcode": "8904004401856",
        "registered_mrp": "₹120",
        "registered_mrp_val": 120.0,
        "registered_net_qty": "400 g",
        "registered_net_qty_val": 400.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt Ltd, Mathura Road, New Delhi",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "011-47201000 | care@haldiram.com"
    },
    {
        "id": "REG-HLD-106",
        "commodity": "Haldiram's Nagpur Gulab Jamun Tin",
        "category": "Packaged Sweets in Syrup",
        "brand": "Haldiram's",
        "barcode": "8904004401962",
        "registered_mrp": "₹240",
        "registered_mrp_val": 240.0,
        "registered_net_qty": "1 kg",
        "registered_net_qty_val": 1.0,
        "registered_unit": "kg",
        "registered_manufacturer": "Haldiram Foods International Pvt Ltd, Kapsi, Nagpur - 440035",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 1.5,
        "customer_care": "1800-209-4444 | customercare@haldiram.com"
    },
    {
        "id": "REG-HLD-107",
        "commodity": "Haldiram's Nagpur Rasgulla Tin",
        "category": "Packaged Sweets in Syrup",
        "brand": "Haldiram's",
        "barcode": "8904004402075",
        "registered_mrp": "₹230",
        "registered_mrp_val": 230.0,
        "registered_net_qty": "1 kg",
        "registered_net_qty_val": 1.0,
        "registered_unit": "kg",
        "registered_manufacturer": "Haldiram Foods International Pvt Ltd, Nagpur - 440035",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 1.5,
        "customer_care": "1800-209-4444 | support@haldiramsnagpur.com"
    },
    {
        "id": "REG-HLD-108",
        "commodity": "Haldiram's Minute Khana Rajma Chawal",
        "category": "Ready-to-Eat Foods",
        "brand": "Haldiram's",
        "barcode": "8904004402181",
        "registered_mrp": "₹125",
        "registered_mrp_val": 125.0,
        "registered_net_qty": "300 g",
        "registered_net_qty_val": 300.0,
        "registered_unit": "g",
        "registered_manufacturer": "Haldiram Snacks Pvt Ltd, Gurugram, Haryana",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.0,
        "customer_care": "care@haldiram.com"
    },

    # =========================================================
    # GENERAL COMMODITIES DATASET
    # =========================================================
    {
        "id": "REG-1001",
        "commodity": "Premium Basmati Rice",
        "category": "Food Product / Grains",
        "brand": "SunShine",
        "barcode": "8901234567890",
        "registered_mrp": "₹350",
        "registered_mrp_val": 350.0,
        "registered_net_qty": "5 kg",
        "registered_net_qty_val": 5.0,
        "registered_unit": "kg",
        "registered_manufacturer": "SunShine Foods Pvt Ltd, Delhi",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 1.5,
        "customer_care": "care@sunshine.com / 1800-111-2222"
    },
    {
        "id": "REG-1002",
        "commodity": "Crispy Chocolate Wafers",
        "category": "Packaged Bakery / Snacks",
        "brand": "Sunshine",
        "barcode": "8902345678901",
        "registered_mrp": "₹40",
        "registered_mrp_val": 40.0,
        "registered_net_qty": "150 g",
        "registered_net_qty_val": 150.0,
        "registered_unit": "g",
        "registered_manufacturer": "Sunshine Confectionery Ltd, Mumbai",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "support@sunshinebakery.com"
    },
    {
        "id": "REG-1003",
        "commodity": "Refined Sunflower Oil",
        "category": "Edible Oils",
        "brand": "Golden",
        "barcode": "8903456789012",
        "registered_mrp": "₹180",
        "registered_mrp_val": 180.0,
        "registered_net_qty": "1 Litre",
        "registered_net_qty_val": 1.0,
        "registered_unit": "Litre",
        "registered_manufacturer": "Golden Oil Mills Pvt Ltd, Gujarat",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 1.0,
        "customer_care": "1800-123-4567 | care@goldenoil.com"
    },
    {
        "id": "REG-1004",
        "commodity": "Washing Detergent Powder",
        "category": "Household Care",
        "brand": "CleanHome",
        "barcode": "8904567890123",
        "registered_mrp": "₹140",
        "registered_mrp_val": 140.0,
        "registered_net_qty": "1 kg",
        "registered_net_qty_val": 1.0,
        "registered_unit": "kg",
        "registered_manufacturer": "CleanHome Care India Ltd, Bengaluru",
        "min_font_size_mm": "4.0",
        "allowed_tolerance_pct": 2.0,
        "customer_care": "customercare@cleanhome.in"
    },
    {
        "id": "REG-1005",
        "commodity": "Organic Honey",
        "category": "Natural Foods",
        "brand": "NaturePure",
        "barcode": "8905678901234",
        "registered_mrp": "₹320",
        "registered_mrp_val": 320.0,
        "registered_net_qty": "500 g",
        "registered_net_qty_val": 500.0,
        "registered_unit": "g",
        "registered_manufacturer": "NaturePure Organics Pvt Ltd, Uttarakhand",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "helpline@naturepure.org"
    },
    {
        "id": "REG-LOTTE-101",
        "commodity": "Lotte Choco Pie",
        "category": "Packaged Bakery / Confectionery",
        "brand": "Lotte",
        "barcode": "8901123003720",
        "registered_mrp": "₹110",
        "registered_mrp_val": 110.0,
        "registered_net_qty": "414 g",
        "registered_net_qty_val": 414.0,
        "registered_unit": "g",
        "registered_manufacturer": "Lotte India Corporation Limited, Chennai, Tamil Nadu",
        "min_font_size_mm": "3.0",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "1800 5999059 | care@lotteindia.com",
        "fssai_lic": "10014042001600"
    },

    # =========================================================
    # LAY'S / PEPSICO REGISTERED PRODUCT CATALOG (MULTI-SKU)
    # =========================================================
    {
        "id": "REG-LAYS-101-50G",
        "commodity": "Lay's India's Magic Masala Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491101837",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-101-115G",
        "commodity": "Lay's India's Magic Masala Potato Chips Party Pack",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491102919",
        "registered_mrp": "₹50",
        "registered_mrp_val": 50.0,
        "registered_net_qty": "115 g",
        "registered_net_qty_val": 115.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.5",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-102-50G",
        "commodity": "Lay's American Style Cream & Onion Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491101820",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-102-115G",
        "commodity": "Lay's American Style Cream & Onion Potato Chips Party Pack",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491102933",
        "registered_mrp": "₹50",
        "registered_mrp_val": 50.0,
        "registered_net_qty": "115 g",
        "registered_net_qty_val": 115.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.5",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-103-50G",
        "commodity": "Lay's Classic Salted Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491101813",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-103-115G",
        "commodity": "Lay's Classic Salted Potato Chips Party Pack",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491102926",
        "registered_mrp": "₹50",
        "registered_mrp_val": 50.0,
        "registered_net_qty": "115 g",
        "registered_net_qty_val": 115.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.5",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-104-50G",
        "commodity": "Lay's Spanish Tomato Tango Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491101844",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-105-50G",
        "commodity": "Lay's West Indies Hot 'n' Sweet Chilli Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491101851",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-106-50G",
        "commodity": "Lay's Sizzling Hot Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491103206",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-LAYS-107-48G",
        "commodity": "Lay's Wafer Style Salted Potato Chips",
        "category": "Packaged Potato Chips / Snacks",
        "brand": "Lay's",
        "barcode": "8901491501231",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "48 g",
        "registered_net_qty_val": 48.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },

    # =========================================================
    # KURKURE REGISTERED PRODUCT CATALOG (MULTI-SKU)
    # =========================================================
    {
        "id": "REG-KURK-101-75G",
        "commodity": "Kurkure Masala Munch Crispy Namkeen",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001014",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "75 g",
        "registered_net_qty_val": 75.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-101-36G",
        "commodity": "Kurkure Masala Munch Crispy Namkeen (Small Pack)",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001021",
        "registered_mrp": "₹10",
        "registered_mrp_val": 10.0,
        "registered_net_qty": "36 g",
        "registered_net_qty_val": 36.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "1.5",
        "allowed_tolerance_pct": 4.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-101-145G",
        "commodity": "Kurkure Masala Munch Crispy Namkeen Family Pack",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001038",
        "registered_mrp": "₹40",
        "registered_mrp_val": 40.0,
        "registered_net_qty": "145 g",
        "registered_net_qty_val": 145.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.5",
        "allowed_tolerance_pct": 2.5,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-102-75G",
        "commodity": "Kurkure Green Chutney Style Crispy Namkeen",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001113",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "75 g",
        "registered_net_qty_val": 75.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-103-75G",
        "commodity": "Kurkure Chilli Chatka Crispy Namkeen",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001212",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "75 g",
        "registered_net_qty_val": 75.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-104-75G",
        "commodity": "Kurkure Hyderabadi Hungama Crispy Namkeen",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001311",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "75 g",
        "registered_net_qty_val": 75.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-105-70G",
        "commodity": "Kurkure Sizzling Hot Chatpata Crispy Namkeen",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001410",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "70 g",
        "registered_net_qty_val": 70.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-106-55G",
        "commodity": "Kurkure Puffcorn Yummy Cheese Snacks",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001519",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "55 g",
        "registered_net_qty_val": 55.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-107-65G",
        "commodity": "Kurkure Solid Masti Twisteez Masala Teekha",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001618",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "65 g",
        "registered_net_qty_val": 65.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    },
    {
        "id": "REG-KURK-108-50G",
        "commodity": "Kurkure Playz Pastax Chatpata Masala",
        "category": "Packaged Extruded Snacks / Namkeen",
        "brand": "Kurkure",
        "barcode": "8901491001717",
        "registered_mrp": "₹20",
        "registered_mrp_val": 20.0,
        "registered_net_qty": "50 g",
        "registered_net_qty_val": 50.0,
        "registered_unit": "g",
        "registered_manufacturer": "PepsiCo India Holdings Pvt. Ltd., Level 3-5, Pioneer Square, Sector 62, Near Golf Course Extension Road, Gurugram, Haryana - 122101",
        "customer_care_address": "PepsiCo India Holdings Pvt. Ltd., Consumer Care Cell, Pioneer Square, Sector 62, Gurugram, Haryana - 122101",
        "min_font_size_mm": "2.0",
        "allowed_tolerance_pct": 3.0,
        "customer_care": "1800 224 020 | consumer.feedback@pepsico.com",
        "fssai_lic": "10014064000435"
    }
]


def extract_barcode_from_text(text):
    """Extracts 13-digit EAN-13 barcode starting with 890 (India) or 12-14 digits from OCR text."""
    if not text:
        return ""
    # EAN-13 barcode pattern (handles space/newline splits e.g. 8 \n 904063 214339)
    m = re.search(r'\b(8\s*9\s*0\s*[\d\s]{9,15})\b', text)
    if m:
        digits = ''.join(re.findall(r'\d', m.group(1)))
        if len(digits) == 13:
            return digits

    # General 12-14 digit standalone
    m_gen = re.search(r'\b(\d{12,14})\b', text)
    if m_gen:
        d = m_gen.group(1)
        # Avoid FSSAI 14-digit license if preceded by lic/fssai
        if not re.search(r'(?:Lic|License|FSSAI)\s*:?\s*' + d, text, re.IGNORECASE):
            return d
    return ""


def extract_pack_size_from_text(text):
    """Extracts pack size quantity token (e.g. '440g', '414g', '200g', '500g', '1kg') from text."""
    if not text:
        return ""
    m = re.search(r'\b(\d+(?:\.\d+)?\s*(?:g|kg|ml|l|L))\b', text, re.IGNORECASE)
    if m:
        return m.group(1).lower().replace(" ", "")
    return ""


def find_master_product_match(commodity_name, raw_ocr_text="", barcode=""):
    """
    Barcode-First Master Product Matcher:
    Hierarchy:
    1. Exact Barcode / GTIN Match (100% confidence)
    2. Exact Product + Brand + Pack-Size Match (95% confidence)
    3. Cached Reference Profile (with Pack-Size check)
    4. Fuzzy SKU & Variant Matching (with Pack-Size validation)
    """
    if not commodity_name and not raw_ocr_text and not barcode:
        return {
            "status": "NOT_FOUND",
            "match_confidence": 0,
            "product": None,
            "match_method": "NONE"
        }

    search_text = f"{commodity_name or ''} {raw_ocr_text or ''}".strip().lower()

    # Step 1: Detect Barcode if not passed explicitly
    if not barcode:
        barcode = extract_barcode_from_text(search_text)

    # Step 2: Exact Barcode Match (Priority 1)
    if barcode:
        for item in MASTER_PRODUCTS_DATASET:
            if item.get("barcode") == barcode:
                print(f"[BARCODE MASTER MATCH] BARCODE DETECTED: {barcode} | SELECTED MASTER RECORD: {item['commodity']} ({item['registered_net_qty']}) | CONFIDENCE: 100%")
                return {
                    "status": "FOUND",
                    "match_confidence": 100.0,
                    "product": item,
                    "match_method": "EXACT_BARCODE",
                    "barcode": barcode
                }

    # Step 3: Exact Product + Pack Size Match (Priority 2)
    detected_pack_size = extract_pack_size_from_text(search_text)
    if detected_pack_size:
        for item in MASTER_PRODUCTS_DATASET:
            item_comm = item.get("commodity", "").lower()
            item_qty = item.get("registered_net_qty", "").lower().replace(" ", "")
            # Check if commodity name matches and pack size matches
            if (commodity_name.lower() in item_comm or item_comm in commodity_name.lower()) and item_qty == detected_pack_size:
                print(f"[PRODUCT MATCH] SKU MATCHED: {item['commodity']} ({item['registered_net_qty']}) | CONFIDENCE: 95%")
                return {
                    "status": "FOUND",
                    "match_confidence": 95.0,
                    "product": item,
                    "match_method": "PRODUCT_AND_PACK_SIZE",
                    "barcode": barcode
                }

    # Step 4: Check Persistent Reference Profile Cache
    cached_profile = ReferenceProfileManager.get_cached_profile(commodity_name)
    if cached_profile:
        ref_fields = cached_profile.get("reference_fields", {})
        cached_qty = ref_fields.get("net_qty", {}).get("value", "").lower().replace(" ", "")
        # Only use cached profile if pack size aligns or is unstated
        if not detected_pack_size or not cached_qty or detected_pack_size == cached_qty:
            item = {
                "id": cached_profile.get("id", "REF-CACHED"),
                "commodity": cached_profile.get("commodity", commodity_name),
                "brand": cached_profile.get("brand", ""),
                "category": cached_profile.get("category", "Packaged Product"),
                "registered_mrp": ref_fields.get("mrp", {}).get("value", "N/A"),
                "registered_mrp_val": ref_fields.get("mrp", {}).get("numeric_val", 0.0),
                "registered_net_qty": ref_fields.get("net_qty", {}).get("value", "N/A"),
                "registered_net_qty_val": ref_fields.get("net_qty", {}).get("numeric_val", 0.0),
                "registered_manufacturer": ref_fields.get("manufacturer", {}).get("value", "N/A"),
                "customer_care": ref_fields.get("customer_care", {}).get("value", "N/A"),
                "fssai_lic": ref_fields.get("fssai_lic", {}).get("value", "N/A")
            }
            return {
                "status": "FOUND",
                "match_confidence": 90.0,
                "product": item,
                "match_method": "CACHED_PROFILE",
                "cached_profile": cached_profile,
                "barcode": barcode
            }

    # Step 5: Multi-Signal Fuzzy Matching with Variant Alignment
    best_item = None
    best_score = 0.0

    variant_keywords = {
        "REG-HLD-101-440G": ["aloo", "bhujia"],
        "REG-HLD-101-200G": ["aloo", "bhujia"],
        "REG-HLD-102": ["moong", "dal"],
        "REG-HLD-103": ["soan", "papdi"],
        "REG-HLD-104": ["khatta", "meetha"],
        "REG-HLD-105": ["all", "in", "one", "mixture"],
        "REG-HLD-106": ["gulab", "jamun"],
        "REG-HLD-107": ["rasgulla"],
        "REG-HLD-108": ["rajma", "chawal"],
        "REG-LOTTE-101": ["lotte", "choco", "pie"],
        "REG-LAYS-101-50G": ["lay", "lays", "magic", "masala"],
        "REG-LAYS-101-115G": ["lay", "lays", "magic", "masala"],
        "REG-LAYS-102-50G": ["lay", "lays", "cream", "onion"],
        "REG-LAYS-102-115G": ["lay", "lays", "cream", "onion"],
        "REG-LAYS-103-50G": ["lay", "lays", "classic", "salted"],
        "REG-LAYS-103-115G": ["lay", "lays", "classic", "salted"],
        "REG-LAYS-104-50G": ["lay", "lays", "tomato", "tango"],
        "REG-LAYS-105-50G": ["lay", "lays", "hot", "sweet", "chilli"],
        "REG-LAYS-106-50G": ["lay", "lays", "sizzling", "hot"],
        "REG-LAYS-107-48G": ["lay", "lays", "wafer", "salted"],
        "REG-KURK-101-75G": ["kurkure", "masala", "munch"],
        "REG-KURK-101-36G": ["kurkure", "masala", "munch"],
        "REG-KURK-101-145G": ["kurkure", "masala", "munch"],
        "REG-KURK-102-75G": ["kurkure", "green", "chutney"],
        "REG-KURK-103-75G": ["kurkure", "chilli", "chatka"],
        "REG-KURK-104-75G": ["kurkure", "hyderabadi", "hungama"],
        "REG-KURK-105-70G": ["kurkure", "sizzling", "hot", "chatpata"],
        "REG-KURK-106-55G": ["kurkure", "puffcorn", "cheese"],
        "REG-KURK-107-65G": ["kurkure", "solid", "masti", "twisteez"],
        "REG-KURK-108-50G": ["kurkure", "playz", "pastax"],
        "REG-1001": ["basmati", "rice"],
        "REG-1002": ["wafer", "wafers", "chocolate"],
        "REG-1003": ["sunflower", "oil"],
        "REG-1004": ["detergent"],
        "REG-1005": ["honey"]
    }

    for item in MASTER_PRODUCTS_DATASET:
        item_id = item.get("id")
        comm = item.get("commodity", "").lower()

        required_words = variant_keywords.get(item_id, [])
        if required_words:
            word_matches = [w for w in required_words if w in search_text]
            if not word_matches:
                continue

        score_token = float(fuzz.token_set_ratio(comm, search_text))
        score_sort = float(fuzz.token_sort_ratio(comm, search_text))
        total_score = (score_token * 0.7) + (score_sort * 0.3)

        # Pack size boost or penalty
        item_qty = item.get("registered_net_qty", "").lower().replace(" ", "")
        if detected_pack_size and item_qty:
            if detected_pack_size == item_qty:
                total_score += 15.0
            else:
                total_score -= 10.0

        if total_score > best_score:
            best_score = total_score
            best_item = item

    if best_score >= 65 and best_item:
        print(f"[PRODUCT MATCH] FUZZY MATCHED: {best_item['commodity']} ({best_item['registered_net_qty']}) | CONFIDENCE: {best_score:.1f}%")
        return {
            "status": "FOUND",
            "match_confidence": round(min(100.0, best_score), 1),
            "product": best_item,
            "match_method": "FUZZY_MULTI_SIGNAL",
            "barcode": barcode
        }
    elif best_score >= 45 and best_item:
        return {
            "status": "POSSIBLE_MATCH",
            "match_confidence": round(best_score, 1),
            "product": best_item,
            "match_method": "POSSIBLE_FUZZY",
            "barcode": barcode
        }
    else:
        return {
            "status": "NOT_FOUND",
            "match_confidence": round(best_score, 1),
            "product": None,
            "match_method": "NOT_FOUND",
            "barcode": barcode
        }
