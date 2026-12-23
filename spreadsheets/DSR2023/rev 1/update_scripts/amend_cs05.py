"""CS 05 / DAR CS 06 Vol II (19.12.2024): New Sub-Head 27 — Energy Efficient Buildings and Techniques.

All 26 items (27.1.1-27.1.10, 27.2.1-27.2.9, 27.3.1-27.3.6, 27.4.1) and all 29 basic material
codes (7262-7316, all free in base DSR2023.eproj) transcribed verbatim from 66629.pdf.
Uses OLD GST cascade (+1% WC -> +0.2127 GST -> +15% CP&OH -> +1% Cess).
"""
from dsr_builder import DSRUpdater


def apply_cs05(u: DSRUpdater):
    ref = "DAR 2023 CS 05/06 Vol-II / DSR CS 05 (19.12.2024)"
    cat = "ENERGY EFFICIENT BUILDINGS AND TECHNIQUES"
    u.ensure_schedule_category(cat)

    # All 29 free basic rates from pages 21-22 of 66629.pdf
    res_defs = [
        ("7262", "9 mm XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "370.20"),
        ("7263", "19 mm XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "570.00"),
        ("7264", "25 mm XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "690.00"),
        ("7265", "40 mm XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "990.00"),
        ("7275", "50 mm XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "1190.40"),
        ("7276", "Total 59 mm thick (40mm + 19mm sandwich slab) XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "1369.80"),
        ("7277", "Total 100 mm thick slab (50mm + 50mm sandwich slab) XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "2190.60"),
        ("7278", "Total 115 mm thick (75mm + 40mm sandwich slab) XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "2490.00"),
        ("7279", "Total 125 mm thick (75mm + 50mm sandwich slab) XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "2690.40"),
        ("7282", "Total 150 mm thick (75mm + 75mm sandwich slab) XLPE self adhesive-slab having density 25-30 kg/m3", "sqm", "3190.20"),
        ("7283", "9 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "288.00"),
        ("7284", "19 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "487.80"),
        ("7285", "25 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "607.80"),
        ("7286", "40 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "907.80"),
        ("7287", "50 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "1108.20"),
        ("7288", "59 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "1299.60"),
        ("7289", "65 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "1419.60"),
        ("7290", "75 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "1608.00"),
        ("7291", "125 mm XLPE slab having density 25-30 kg/m3 with both sides Aluminium Foil", "sqm", "2608.20"),
        ("7292", "Polyamide insulation fastener upto 90 mm", "each", "15.00"),
        ("7293", "75 mm wide self adhesive tape", "metre", "10.00"),
        ("7294", "Polyamide insulation fastener above 90 mm upto 140 mm long", "each", "16.00"),
        ("7301", "Polyamide insulation fastener above 140 mm upto 190 mm long", "each", "18.00"),
        ("7304", "Float glass 6mm reflective (face #2) + 12mm airgap + 6mm clear, toughened, VLT 30-45%, SHGC<=0.25, U<=3 W/m2K (lat<15 deg)", "sqm", "3190.00"),
        ("7305", "Float glass 6mm reflective (face #2) + 12mm airgap + 6mm clear, toughened, VLT 35-55%, SHGC<=0.50, U<=3 W/m2K (lat>=15 deg)", "sqm", "3070.00"),
        ("7308", "Float glass 6mm reflective (face #2) + 12mm airgap + 6mm clear, toughened, VLT 35-55%, SHGC<=0.62, U<=3 W/m2K (cold)", "sqm", "3070.00"),
        ("7310", "Float glass 6mm reflective (face #2) + 12mm airgap + 6mm clear, toughened, VLT 35-55%, SHGC<=0.62, U<=3 W/m2K (item desc U<=1.8)", "sqm", "3370.00"),
        ("7311", "Float glass 6mm reflective (face #2) + 12mm airgap + 6mm clear, toughened, VLT 35-55%, SHGC<=0.25, U<=2.2 W/m2K", "sqm", "3370.00"),
        ("7316", "6mm heat strengthened glass vision panel, reflective soft coat #2, VLT 30-50%, SHGC 0.35-0.50, U 3.9-5 W/m2K", "sqm", "1780.00"),
    ]
    for code, desc, unit, rate in res_defs:
        u.ensure_resource(code, desc, unit, rate, reference=ref)

    # 27.1 Under-deck ceiling insulation (10 items, lot 21.60 sqm)
    u.ensure_heading("27.1", (
        "Providing and fixing thermal insulation of ceiling (under deck insulation) with Closed cell "
        "Chemical cross linked polyolefin foam (XLPE) with factory reinforced aluminium foil facing and "
        "self adhesive from manufacturer, with Class-O fire properties, density not less than 25 kg/m3, "
        "fixed to ceiling with Polyamide insulation fasteners and 75 mm wide self adhesive Aluminium tape complete."
    ), cat, remarks=ref)
    for code, mat, qty, fast, rate, desc in [
        ("27.1.1", "7262", "22.03", "7292", "628.80", "9 mm thick Closed cell XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation (Tolerance ±1mm)"),
        ("27.1.2", "7263", "22.032", "7292", "918.75", "19 mm thick Closed cell XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation (Tolerance ±1.5mm)"),
        ("27.1.3", "7264", "22.032", "7292", "1092.85", "25 mm thick Closed cell XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation (Tolerance ±1.5mm)"),
        ("27.1.4", "7265", "22.032", "7292", "1528.20", "40 mm thick Closed cell XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation (Tolerance -2mm & +3.5mm)"),
        ("27.1.5", "7275", "22.032", "7294", "1821.10", "50 mm thick Closed cell XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation (Tolerance -2mm & +3.5mm)"),
        ("27.1.6", "7276", "22.032", "7294", "2081.40", "Total 59 mm thick (40mm + 19mm sandwich slab) XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation"),
        ("27.1.7", "7277", "22.032", "7301", "3276.70", "Total 100 mm thick (50mm + 50mm sandwich slab) XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation"),
        ("27.1.8", "7278", "22.032", "7301", "3711.15", "Total 115 mm thick (75mm + 40mm sandwich slab) XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation"),
        ("27.1.9", "7279", "22.032", "7301", "4001.95", "Total 125 mm thick (75mm + 50mm sandwich slab) XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation"),
        ("27.1.10", "7282", "22.032", "7301", "4727.20", "Total 150 mm thick (75mm + 75mm sandwich slab) XLPE Class-O self adhesive Aluminium Foam Slab under deck insulation"),
    ]:
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIAL", [(mat, qty, "21.60 sqm + 2% wastage"), (fast, "32.00", ""), ("7293", "13.50", "")]),
            ("LABOUR", [("0112", "0.50", ""), ("0114", "0.50", "")]),
        ], parent="27.1", cascade="old", per="21.60", per_text="sqm", target_rate=rate,
            ana_remarks="Details of cost for a room of size 4.80 m x 4.50 m i.e. 21.60 sqm",
            remarks=ref, source_tag="CS05")

    # 27.2 Cavity wall insulation (9 items, lot 13.50 sqm)
    u.ensure_heading("27.2", (
        "Providing and fixing cavity wall insulation with Closed cell Chemical cross linked polyolefin "
        "foam (XLPE) with factory reinforced both sides Aluminium foil facing, Class-O fire properties, "
        "density not less than 25 kg/m3, fixed to wall with Polyamide insulation fasteners and 75 mm wide "
        "self-adhesive Aluminium tape complete."
    ), cat, remarks=ref)
    for code, mat, fast, rate, desc in [
        ("27.2.1", "7283", "7292", "499.90", "9 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance ±1mm)"),
        ("27.2.2", "7284", "7292", "789.85", "19 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance ±1.5mm)"),
        ("27.2.3", "7285", "7292", "963.95", "25 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance ±1.5mm)"),
        ("27.2.4", "7286", "7292", "1399.30", "40 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance -2mm & +3.5mm)"),
        ("27.2.5", "7287", "7292", "1690.10", "50 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance -2mm & +3.5mm)"),
        ("27.2.6", "7288", "7294", "1969.95", "Total 59 mm thick (40mm + 19mm sandwich slab) XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation"),
        ("27.2.7", "7289", "7294", "2144.05", "Total 65 mm thick (40mm + 25mm sandwich slab) XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation"),
        ("27.2.8", "7290", "7294", "2417.45", "75 mm thick Closed cell XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation (Tolerance -2mm & +3.5mm)"),
        ("27.2.9", "7291", "7301", "3873.05", "Total 125 mm thick (75mm + 50mm sandwich slab) XLPE Class-O Slab with both sides Aluminium Foil for cavity wall insulation"),
    ]:
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIAL", [(mat, "13.77", "13.50 sqm + 2% wastage"), (fast, "20.00", ""), ("7293", "9.00", "")]),
            ("LABOUR", [("0112", "0.25", ""), ("0114", "0.25", "")]),
        ], parent="27.2", cascade="old", per="13.50", per_text="sqm", target_rate=rate,
            ana_remarks="Details of cost for a wall of size 4.50 m x 3.00 m i.e. 13.50 sqm",
            remarks=ref, source_tag="CS05")

    # 27.3 Hermetically sealed double glazing units (6 items, per 1.00 sqm)
    u.ensure_heading("27.3", (
        "Providing and fixing hermetically sealed double glazing unit in windows, ventilators and "
        "partition etc. consisting of float glass 6mm thick substrate with reflective coating on face #2 "
        "(outer side), + 12mm Airgap + 6mm Clear Glass (inner side), both glass fully toughened, with "
        "EPDM gasket perforated aluminium spacers, desiccants and sealant (primary & secondary) complete."
    ), cat, remarks=ref)
    for code, mat, rate, desc, note in [
        ("27.3.1", "7304", "5330.60", "VLT 30-45%, SHGC<=0.25, U<=3 W/m2K for non-north latitude <15 deg (all zones except cold, ECBC-2017)", ""),
        ("27.3.2", "7305", "5159.90", "VLT 35-55%, SHGC<=0.50, U<=3 W/m2K for north latitude >=15 deg (all zones except cold, ECBC-2017)", ""),
        ("27.3.3", "7308", "5159.90", "VLT 35-55%, SHGC<=0.62, U<=3 W/m2K for cold climate in all directions (ECBC-2017)", ""),
        ("27.3.4", "7310", "5586.70", "VLT 35-55%, SHGC<=0.62, U<=1.8 W/m2K for cold climate in all directions (ECBC-2017)", "Note: PDF material 7310 says U<=3 W/m2K."),
        ("27.3.5", "7311", "5586.70", "VLT 35-55%, SHGC<=0.25, U<=2.2 W/m2K for non-north/north latitude <15 deg (all zones except cold, ECBC-2017)", ""),
        ("27.3.6", "7311", "5586.70", "VLT 35-55%, SHGC<=0.25, U<=2.2 W/m2K for non-north/north latitude <15 deg (all zones except cold, ECBC-2017)", "Duplicate of 27.3.5 printed verbatim in CPWD PDF."),
    ]:
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIALS", [(mat, "1.00", ""), ("9977", "6.66", "Carriage of glass")]),
            ("LABOUR", [("0112", "0.23", "Glazier / Carpenter 2nd class"), ("0114", "0.46", ""), ("9988", "6.89", "Sundries including EPDM gasket")]),
        ], parent="27.3", cascade="old", target_rate=rate,
            ana_remarks="Details of cost for 1.00 sqm",
            remarks=(f"{ref}. {note}".strip()), source_tag="CS05")

    # 27.4 Vision glass panels (1 item, per 1.00 sqm)
    u.ensure_heading("27.4", (
        "Providing and fixing vision glass panels of heat strengthened glass consisting of 6mm thick "
        "Glass vision panel units of size and shape as required and specified, comprising of a reflective "
        "soft coating on glass substrate surface #2, including silicon sealant, backer rod, desiccant etc. complete."
    ), cat, remarks=ref)
    u.upsert_item("27.4.1", (
        "6mm thick heat strengthened Glass substrate having properties as visible Light transmittance "
        "(VLT) 30-50%, Solar Heat Gain Coefficient (0.35-0.50) and U value of 3.9 to 5 W/m2 degree K etc."
    ), "sqm", cat, [
        ("MATERIALS", [("7316", "1.00", ""), ("9977", "6.66", "Carriage of glass")]),
        ("LABOUR", [("0112", "0.23", "Glazier / Carpenter 2nd class"), ("0114", "0.46", ""), ("9988", "6.89", "Sundries")]),
    ], parent="27.4", cascade="old", target_rate="3324.70",
        ana_remarks="Details of cost for 1.00 sqm", remarks=ref, source_tag="CS05")
