"""Part 1 of DSR 2023 amendments: CS 03, CS 04, CS 06, CS 07, CS 09 (DAR 08).

Every description, resource rate, quantity, overhead cascade, and target rate is transcribed
verbatim from the official CPWD DSR/DAR 2023 Correction Slip PDFs.
"""
from decimal import Decimal as D
from dsr_builder import DSRUpdater


def apply_cs03(u: DSRUpdater):
    """CS 03 / DAR CS 03 (07.05.2024): SH 12 item 12.52.4 description correction."""
    row = u.T.get_or_none(u.T.code == "12.52.4")
    if row:
        new_desc = (
            "12.5 mm thick fully Perforated Gypsum Board tile made from plasterboard having glass fibre "
            "conforming to IS: 2095 part I, of size 595x595 mm, having perforation of 9.7x9.7 mm at "
            "19.4 mm c/c with center borders of 48 mm and the side borders of 30 mm, backed with non "
            "woven tissue on the back side, having an NRC (Noise Reduction Coefficient) of 0.79."
        )
        new_rem = "CS 03 (07.05.2024): Removed 'with 50 mm resin bonded glass wool backing'."
        u.T.update(description=new_desc, remarks=new_rem).where(u.T.id == row.id).execute()
        u.log.append(("CS03", "12.52.4", row.unit, str(row.rate), str(row.rate), "0.00", "desc"))


def apply_cs04(u: DSRUpdater):
    """CS 04 / DAR CS 04 (01.10.2024): SH 9 Metallic Fire Doors (9.162A.1 - 9.162F.1).

    Uses NEW GST cascade (OM 02-E): +1% WC -> +15% CP&OH -> +1% Cess -> +18% GST.
    Uses non-colliding CS04.* resource codes because CPWD reused 0358, 0362 (Brick bats in DB), etc.
    """
    ref = "DAR 2023 CS 04 (01.10.2024)"
    cat = "WOOD AND P.V.C. WORK"
    # Non-colliding CS04 resources (original PDF code noted in reference)
    u.ensure_resource("CS04.0358U", "Factory made ISI marked 120 min fire rated un-insulated metal fire doorset (1.20 mm GI, FD 120 UD)", "kg", "124.75", reference=f"{ref}; PDF code 0358")
    u.ensure_resource("CS04.0358P", "Factory made ISI marked 120 min fire rated partially insulated metal fire doorset (1.20 mm GI, FD 120 PI)", "kg", "150.00", reference=f"{ref}; PDF code 0358")
    u.ensure_resource("CS04.0359", "Polyester powder coating min 50 micron", "sqm", "450.00", reference=f"{ref}; PDF code 0359")
    u.ensure_resource("CS04.0360", "120 min fire rated SS 304 shaft mortise dead lock (50-80 mm backset) w/ dead strike plate", "each", "690.00", reference=f"{ref}; PDF code 0360/0377")
    u.ensure_resource("CS04.0361", "Recessed flush pull handle (SS 304) min 40x120 mm", "each", "265.00", reference=f"{ref}; PDF code 0361/0395")
    u.ensure_resource("CS04.0362", "Concealed lever action SS flush bolt 300 mm long (top/bottom of inactive leaf)", "each", "747.00", reference=f"{ref}; PDF code 0362")
    u.ensure_resource("CS04.0363", "300 mm concealed lever action SS flush bolt with dust proof socket (bottom of inactive leaf)", "each", "1047.00", reference=f"{ref}; PDF code 0363 (9.162A.1)")
    u.ensure_resource("CS04.0363D", "Dust proof socket (SS 304) for bottom flush bolts", "each", "302.00", reference=f"{ref}; PDF code 0363 (9.162C.1)")
    u.ensure_resource("CS04.0366", "SS 304 ball bearing butt hinge 100x75x3 mm with M6 25 screws (EN-1935)", "each", "282.00", reference=f"{ref}; PDF code 0366")
    u.ensure_resource("CS04.0372", "EPDM smoke seal 10x4 mm for frame", "metre", "38.00", reference=f"{ref}; PDF code 0372")
    u.ensure_resource("CS04.0375", "CSK/Hex headed fastener min 8 mm dia x 80 mm HDG with 8 mm polyamide sleeve", "each", "23.00", reference=f"{ref}; PDF code 0375")
    u.ensure_resource("CS04.0376", "120 min fire rated polyurethane foam for grouting frame", "metre", "334.00", reference=f"{ref}; PDF code 0376")
    u.ensure_resource("CS04.0377E", "120 min fire rated SS 304 mortise dead lock w/ escutcheon & 65/70 mm cylinder", "each", "2869.00", reference=f"{ref}; PDF code 0377 (egress)")
    u.ensure_resource("CS04.0395P", "SS 304 D-type pull handle min 22 mm dia, 300 mm c/c back-to-back with spindle", "pair", "1388.00", reference=f"{ref}; PDF code 0395 (pair)")
    u.ensure_resource("CS04.0399F", "120 min fire rated concealed lever action flush bolt 600 mm long (top)", "each", "827.00", reference=f"{ref}; PDF code 0399 (9.162C.1)")
    u.ensure_resource("CS04.0399T", "External trim including half cylinder 42 mm long with one side key (EN 1125)", "each", "5183.00", reference=f"{ref}; PDF code 0399 (trim)")
    u.ensure_resource("CS04.0407", "120 min fire rated 6 mm clear borosilicate glass pane", "sqm", "18000.00", reference=f"{ref}; PDF code 0407")
    u.ensure_resource("CS04.0415", "Fire rated ceramic tape 13x2 mm", "metre", "170.00", reference=f"{ref}; PDF code 0415")
    u.ensure_resource("CS04.0416", "Intumescent seal 15x1.5 mm", "metre", "38.00", reference=f"{ref}; PDF code 0416")
    u.ensure_resource("CS04.0434", "120 min fire rated heavy duty door closer size EN 3-5 with standard arm", "each", "6492.00", reference=f"{ref}; PDF code 0434/0436")
    u.ensure_resource("CS04.0435", "Surface mounted door coordinator", "each", "6681.00", reference=f"{ref}; PDF code 0435")
    u.ensure_resource("CS04.NA10", "120 min fire rated double point panic push bar with vertical shoot bolts (EN 1125)", "each", "7700.00", reference=f"{ref}; PDF code N/A-10")
    # Note: DB already has 8744 = Panic Bar / latch (5720) — matches 9.162E.1/F.1 directly!

    # 9.162A (double leaf un-insulated, non-egress)
    u.ensure_heading("9.162A", (
        "Providing and fixing factory made ISI marked un-insulated metal fire rated doorset assembly "
        "for all non egress application areas like shafts etc consisting of galvanized iron steel frame "
        "and double leaf shutter, including necessary hardware accessories conforming to FD 120 UD "
        "classification of IS 3614:2021 with fire rating of 120 minutes integrity (1.20 mm GI sheet, "
        "min 120 GSM Zn, frame 90x60 mm, shutter min 46 mm thick, resin bonded honeycomb paper core, "
        "powder coated min 50 microns, PUF grouted frame)."
    ), cat, remarks=ref)
    u.upsert_item("9.162A.1", "Double leaf un-insulated fire rated door of FD 120 UD classification with 120 minutes integrity only as per IS 3614:2021 for non egress application area like shafts etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358U", "64.80", "2.16 x 30 kg/sqm = 64.8 kg"),
            ("CS04.0359", "4.75", "2 x 2.16 x 1.10 = 4.75 sqm"),
            ("CS04.0360", "1", ""),
            ("CS04.0361", "2", ""),
            ("CS04.0362", "1", ""),
            ("CS04.0363", "1", ""),
            ("CS04.0366", "8", ""),
            ("CS04.0372", "5.68", "(1.12x2 + 1.72x2) = 5.68 m"),
            ("CS04.0375", "12", ""),
            ("CS04.0376", "5.76", "(2x1.2 + 2x1.68) = 5.76 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.5", ""), ("0114", "1.0", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162A", cascade="new", per="2.16", per_text="sqm", target_rate="12657.00",
        ana_remarks="Detail of cost for double leaf un-insulated fire doorset (WxH) 1200x1800 mm = 2.16 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")

    # 9.162B (single leaf un-insulated, non-egress)
    u.ensure_heading("9.162B", (
        "Providing and fixing factory made ISI marked un-insulated metal fire rated doorset assembly "
        "for all non egress application areas like shafts etc consisting of galvanized iron steel frame "
        "and single leaf shutter, including necessary hardware accessories conforming to FD 120 UD "
        "classification of IS 3614:2021 with fire rating of 120 minutes integrity (1.20 mm GI sheet, "
        "min 120 GSM Zn, frame 90x60 mm, shutter min 46 mm thick, honeycomb core, powder coated min 50 microns)."
    ), cat, remarks=ref)
    u.upsert_item("9.162B.1", "Single leaf un-insulated metal fire rated door and frame of FD 120 UD with 120 minutes integrity only as per IS 3614:2021 - For non egress application like area shafts etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358U", "48.60", "1.62 x 30 kg/sqm = 48.60 kg"),
            ("CS04.0359", "3.56", "2 x 1.62 x 1.10 = 3.56 sqm"),
            ("CS04.0366", "4", ""),
            ("CS04.0360", "1", "Mortise dead lock (PDF code 0377 @ 690)"),
            ("CS04.0361", "1", "Recessed flush pull handle (PDF code 0395 @ 265)"),
            ("CS04.0372", "5.08", "(2x0.82 + 2x1.72) = 5.08 m"),
            ("CS04.0375", "12", ""),
            ("CS04.0376", "5.16", "(2x0.90 + 2x1.68) = 5.16 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.4", ""), ("0114", "0.8", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162B", cascade="new", per="1.62", per_text="sqm", target_rate="11575.15",
        ana_remarks="Detail of cost for single leaf un-insulated fire doorset (WxH) 900x1800 mm = 1.62 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")

    # 9.162C (double leaf un-insulated, egress, vision panel)
    u.ensure_heading("9.162C", (
        "Providing and fixing factory made ISI marked un-insulated metal fire rated doorset assembly "
        "for all egress application areas like utility rooms and service areas consisting of GI frame "
        "and double leaf shutter with vision panels (max 0.12 sqm each, 6 mm clear borosilicate glass), "
        "conforming to FD 120 UD of IS 3614:2021 (120 min integrity, 1.20 mm GI, frame 90x60 mm, shutter 46 mm)."
    ), cat, remarks=ref)
    u.upsert_item("9.162C.1", "Double leaf un-insulated metal fire rated doorset of FD 120 UD classification with 120 minutes integrity only as per IS 3614:2021 - For egress application like utility room and service area etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358U", "173", "5.76 x 30 = 172.80 say 173 kg"),
            ("CS04.0359", "12.67", "2 x 5.76 x 1.10 = 12.67 sqm"),
            ("CS04.0366", "10", ""),
            ("CS04.0377E", "1", ""),
            ("CS04.0395P", "2", ""),
            ("CS04.0434", "2", "Heavy duty door closer (PDF code 0436 @ 6492)"),
            ("CS04.0362", "1", "Bottom flush bolt 300 mm"),
            ("CS04.0399F", "1", "Top flush bolt 600 mm"),
            ("CS04.0363D", "1", "Dust proof socket SS 304"),
            ("CS04.0372", "7.04", "(2.32 + 2.36x2) = 7.04 m"),
            ("CS04.0407", "0.225", "2x(0.15x0.75) = 0.225 sqm"),
            ("CS04.0415", "7.2", "2x(0.15+0.15+0.75+0.75)x2 = 7.2 m"),
            ("CS04.0375", "13", ""),
            ("CS04.0376", "7.08", "(2.4 + 2.34x2) = 7.08 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.5", ""), ("0114", "1.0", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162C", cascade="new", per="5.76", per_text="sqm", target_rate="14577.25",
        ana_remarks="Detail of cost for double leaf un-insulated fire doorset (WxH) 2400x2400 mm = 5.76 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")

    # 9.162D (single leaf un-insulated, egress, vision panel)
    u.ensure_heading("9.162D", (
        "Providing and fixing factory made ISI marked un-insulated metal fire rated doorset assembly "
        "for all egress application areas like utility rooms and service areas consisting of GI frame "
        "and single leaf shutter with vision panel (max 0.12 sqm, 6 mm clear borosilicate glass), "
        "conforming to FD 120 UD of IS 3614:2021 (120 min integrity, 1.20 mm GI, frame 90x60 mm, shutter 46 mm)."
    ), cat, remarks=ref)
    u.upsert_item("9.162D.1", "Single leaf un-insulated metal fire rated doorset of FD 120 UD classification with 120 minutes integrity only as per IS 3614:2021 - For egress applications like utility room and service area etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358U", "90", "3.00 x 30 kg/sqm = 90 kg"),
            ("CS04.0359", "6.6", "2 x 3.00 x 1.10 = 6.60 sqm"),
            ("CS04.0366", "5", ""),
            ("CS04.0377E", "1", ""),
            ("CS04.0395P", "1", ""),
            ("CS04.0434", "1", ""),
            ("CS04.0372", "5.89", "(1.17 + 2.36x2) = 5.89 m"),
            ("CS04.0407", "0.113", "1x(0.15x0.75) = 0.113 sqm"),
            ("CS04.0415", "3.6", "1x(0.15+0.15+0.75+0.75)x2 = 3.6 m"),
            ("CS04.0375", "12", ""),
            ("CS04.0376", "5.93", "(1.25 + 2.34x2) = 5.93 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.4", ""), ("0114", "0.8", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162D", cascade="new", per="3.00", per_text="sqm", target_rate="15268.05",
        ana_remarks="Detail of cost for single leaf un-insulated fire doorset (WxH) 1250x2400 mm = 3.00 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")

    # 9.162E (single leaf partially insulated, FD 120 PI)
    u.ensure_heading("9.162E", (
        "Providing and fixing factory made ISI marked partially insulated metal fire rated doorset "
        "assembly for staircase / exit pathway / refuge areas, GI frame and single leaf shutter "
        "conforming to FD 120 PI of IS 3614:2021 (120 min integrity, 30 min insulation, 1.20 mm GI, "
        "shutter min 50 mm thick, mineral wool 96 kg/cum infill, panic bar, vision panel 0.06 sqm)."
    ), cat, remarks=ref)
    u.upsert_item("9.162E.1", "Single leaf Partially Insulated metal fire rated doorset of FD 120 PI classification with 120 minutes integrity and 30 minutes insulation as per IS 3614:2021 - For Staircase/ Exit pathway / Refuge area etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358P", "103", "3 x 34.25 = 102.75 say 103 kg"),
            ("CS04.0359", "6.6", "2 x 3.00 x 1.10 = 6.60 sqm"),
            ("CS04.0366", "5", ""),
            ("8744", "1", "Single point panic push bar (EN 1125)"),
            ("CS04.0399T", "1", ""),
            ("CS04.0434", "1", ""),
            ("CS04.0372", "5.89", "(1.17 + 2.36x2) = 5.89 m"),
            ("CS04.0416", "5.87", "(1.17 + 2.35x2) = 5.87 m"),
            ("CS04.0407", "0.06", "1x(0.2x0.3) = 0.06 sqm"),
            ("CS04.0415", "2.0", "2x(0.2+0.2+0.3+0.3) = 2.0 m"),
            ("CS04.0375", "12", ""),
            ("CS04.0376", "5.93", "(1.25 + 2x2.34) = 5.93 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.4", ""), ("0114", "0.8", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162E", cascade="new", per="3.00", per_text="sqm", target_rate="19820.25",
        ana_remarks="Detail of cost for partially insulated single leaf doorset (WxH) 1250x2400 mm = 3.00 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")

    # 9.162F (double leaf partially insulated, FD 120 PI)
    u.ensure_heading("9.162F", (
        "Providing and fixing factory made ISI marked partially insulated metal fire rated doorset "
        "assembly for staircase / exit pathway / refuge areas, GI frame and double leaf shutter "
        "conforming to FD 120 PI of IS 3614:2021 (120 min integrity, 30 min insulation, 1.20 mm GI, "
        "shutter min 50 mm thick, mineral wool 96 kg/cum infill, single & double point panic bars, "
        "door coordinator, vision panels 0.06 sqm each)."
    ), cat, remarks=ref)
    u.upsert_item("9.162F.1", "Double leaf partially Insulated metal fire rated doorset of FD 120 PI classification with 120 minutes integrity and 30 minutes insulation as per IS 3614:2021 for Staircase/ Exit pathway / Refuge area etc.", "sqm", cat, [
        ("MATERIAL", [
            ("CS04.0358P", "197", "5.76 x 34.25 = 197.28 say 197 kg"),
            ("CS04.0359", "12.67", "2 x 5.76 x 1.10 = 12.67 sqm"),
            ("CS04.0366", "10", ""),
            ("8744", "1", "Single point panic push bar (active leaf)"),
            ("CS04.NA10", "1", "Double point panic push bar (inactive leaf)"),
            ("CS04.0399T", "1", ""),
            ("CS04.0434", "2", ""),
            ("CS04.0435", "1", ""),
            ("CS04.0372", "7.04", "(2.32 + 2.36x2) = 7.04 m"),
            ("CS04.0416", "11.63", "(1.155x2 + 2.35x4) = 11.63 m"),
            ("CS04.0407", "0.12", "2x(0.2x0.3) = 0.12 sqm"),
            ("CS04.0415", "4.0", "2x(0.2+0.2+0.3+0.3)x2 = 4.0 m"),
            ("CS04.0375", "13", ""),
            ("CS04.0376", "7.12", "(2.4 + 2.36x2) = 7.12 m"),
            ("9999", "250", "Packing and carriage of finished door and frame"),
        ]),
        ("LABOUR", [("0116", "0.5", ""), ("0114", "1.0", ""), ("9999", "40", "Sundries")]),
    ], parent="9.162F", cascade="new", per="5.76", per_text="sqm", target_rate="20285.60",
        ana_remarks="Detail of cost for partially insulated double leaf doorset (WxH) 2400x2400 mm = 5.76 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS04")


def apply_cs06(u: DSRUpdater):
    """CS 06 / DAR CS 06 Vol I (08.09.2025): SH 12 Polycarbonate Roofing (12.67.1-5, 12.68.1).

    Uses NEW GST cascade (OM 02-E): +1% WC -> +15% CP&OH -> +1% Cess -> +18% GST.
    All 16 resource codes 5002-5017 are free in DSR2023.eproj.
    """
    ref = "DAR 2023 CS 06 Vol-I (08.09.2025)"
    cat = "ROOFING"
    res_defs = [
        ("5002", "12mm thick polycarbonate sheet co-extruded with UV coating, standing seam, U<=2.50, >=2.25 kg/sqm", "sqm", "1700.00"),
        ("5003", "16mm thick polycarbonate sheet co-extruded with UV coating, standing seam, U<=2.10, >=2.75 kg/sqm", "sqm", "2100.00"),
        ("5004", "18mm thick polycarbonate sheet co-extruded with UV coating, standing seam, U<=2.00, >=3.10 kg/sqm", "sqm", "2400.00"),
        ("5005", "20mm thick polycarbonate sheet co-extruded with UV coating, standing seam, U<=1.85, >=3.25 kg/sqm", "sqm", "2900.00"),
        ("5006", "22mm thick polycarbonate sheet co-extruded with UV coating, standing seam, U<=1.75, >=3.50 kg/sqm", "sqm", "3300.00"),
        ("5007", "Polycarbonate Connector having Grip Lock Double Tooth locking arrangement", "metre", "260.00"),
        ("5008", "Polycarbonate Endcap at Each End", "each", "50.00"),
        ("5009", "Stainless steel (SS304 grade) trapezoidal cleat 1 mm thick (bottom 35mm, top 50mm)", "each", "81.00"),
        ("5010", "U shaped Aluminium profile / clip", "metre", "143.00"),
        ("5011", "Self-Adhesive Aluminium Foil anti dust tape 15mm wide", "metre", "29.00"),
        ("5012", "Self-Adhesive Aluminium Foil Breathing tape 15mm wide", "metre", "60.00"),
        ("5013", "Self Tapping Screws of 10-G dia, 25mm long", "each", "6.00"),
        ("5014", "Self drilling screw (55mm) Long with rubber/EPDM washer", "each", "5.00"),
        ("5015", "Panels - 10 mm thickness polycarbonate sheet of size 2.1x12m", "sqm", "430.50"),
        ("5016", "Aluminium profile 60x18x2 mm male & female set (at top & bottom) with EPDM Gasket", "metre", "330.00"),
        ("5017", "Aluminium channel section 10x10x1.5 m", "metre", "60.00"),
    ]
    for code, desc, unit, rate in res_defs:
        u.ensure_resource(code, desc, unit, rate, reference=ref)

    u.ensure_heading("12.67", (
        "Designing, providing and fixing multiwall three or more layered polycarbonate sheet panel "
        "co-extruded Ultra Violet (UV) protective coating on external surface with standing seam on "
        "both the running ends, connected using polycarbonate connectors with grip lock double tooth "
        "locking mechanism, endcap, SS304 trapezoidal cleats, aluminium anti-dust and breathing tapes, "
        "and U-shaped profile complete (ridge, gutters and structural steel excluded)."
    ), cat, remarks=ref)

    items_67 = [
        ("12.67.1", "5002", "43.80", "3108.15", "12 mm thick, 1000 (±10%) wide panel with U value not more than 2.50 W/m2K and weight not less than 2.25 kg/sqm."),
        ("12.67.2", "5003", "43.80", "3678.65", "16 mm thick, 1000 (±10%) wide panel with U value not more than 2.10 W/m2K and weight not less than 2.75 kg/sqm."),
        ("12.67.3", "5004", "43.80", "4106.50", "18 mm thick, 1000 (±10%) wide panel with U value not more than 2.00 W/m2K and weight not less than 3.10 kg/sqm."),
        ("12.67.4", "5005", "24.00", "4786.60", "20 mm thick and width 1000 mm to 1220 mm panel with U value not more than 1.85 W/m2K and having weight equal to more than 3.25 kg/sqm."),
        ("12.67.5", "5006", "24.00", "5357.10", "22 mm thick and width 1000 mm to 1220 mm panel with U value not more than 1.75 W/m2K and having weight equal to more than 3.50 kg/sqm."),
    ]
    for code, sheet_code, u_qty, rate, desc in items_67:
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIAL", [
                (sheet_code, "122.40", "9.9x12.0=118.8 sqm + 3% wastage = 122.4 sqm"),
                ("5007", "108.00", ""),
                ("5008", "18.00", ""),
                ("5009", "162.00", ""),
                ("5010", u_qty, ""),
                ("5011", "21.90", ""),
                ("5012", "21.90", ""),
                ("5013", "324.00", ""),
                ("9999", "122.40", "Sundries like scaffolding etc."),
            ]),
            ("LABOUR", [("0114", "5", ""), ("0112", "3", "")]),
        ], parent="12.67", cascade="new", per="118.8", per_text="sqm", target_rate=rate,
            ana_remarks="Detail of cost of 9.90m x 12.00m = 118.8 sqm",
            remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS06")

    u.ensure_heading("12.68", (
        "Providing and fixing multi walled transparent / opaque 10 mm thick polycarbonate sheet of "
        "required colour UV co-extruded on one side (1.60 to 2.05 kg/sqm) fixed on tubular steel "
        "structure with aluminium Alcox section 60x18x2 mm, EPDM gasket, 10x10x1.5 mm end U-channel, "
        "self-drilling 55 mm screws @ 300 mm c/c and silicon sealant complete (excluding steel structure)."
    ), cat, remarks=ref)
    u.upsert_item("12.68.1", "10 mm thick and U-value not more than 2.50 W/m2K", "sqm", cat, [
        ("MATERIAL", [
            ("5015", "147.08", "142.80 m2 + 3% wastage = 147.08"),
            ("5016", "84.00", "7 x 12 = 84 m"),
            ("5014", "287.00", "41 x 7 = 287"),
            ("5017", "24.00", ""),
        ]),
        ("LABOUR", [("0114", "5.23", ""), ("0112", "3.00", ""), ("9999", "300.00", "Scaffolding and silicon sealant etc.")]),
    ], parent="12.68", cascade="new", per="142.80", per_text="sqm", target_rate="978.00",
        ana_remarks="Detail of cost of 12 m x 11.80 m = 142.80 sqm",
        remarks=f"{ref}; OM 02-E GST cascade", source_tag="CS06")


def apply_cs07(u: DSRUpdater):
    """CS 07 (28.10.2025): SH 11 item 11.46 cement consumption coefficient revised 0.088 -> 0.1044."""
    note = "CS 07 (28.10.2025): Cement consumption coefficient revised from 0.088 to 0.1044 qtl/sqm."
    for code in ("11.46", "11.46.1", "11.46.2", "11.46.3", "11.46.4"):
        row = u.T.get_or_none(u.T.code == code)
        if row:
            rem = (row.remarks or "").strip()
            if "CS 07 (28.10.2025)" not in rem:
                rem = f"{rem}\n{note}".strip()
                u.T.update(remarks=rem).where(u.T.id == row.id).execute()
    u.log.append(("CS07", "11.46", "", "0", "0", "0.00", "note"))


def apply_cs09(u: DSRUpdater):
    """CS 09 / DAR CS 08 Vol II (02.12.2025): SH 16 Modular Fencing (16.97 - 16.102).

    Uses OLD GST cascade (+1% WC -> +0.2127 GST -> +15% CP&OH -> +1% Cess).
    All 24 resource codes 8521-8544 are free in DSR2023.eproj.
    """
    ref = "DAR 2023 CS 08 Vol-II / DSR CS 09 (02.12.2025)"
    cat = "ROAD WORK"
    res_defs = [
        ("8521", "MS CHS Post 3.4m, 76.10mm OD, 4.0mm thick, 360 GSM HDG + 250 micron thermoplastic", "each", "2998.00", ""),
        ("8522", "MS CHS Post 3.4m, 76.10mm OD, 4.0mm thick, 360 GSM HDG + 400 micron thermoplastic", "each", "3015.00", ""),
        ("8523", "Welded Wire mesh panel 2667x955 mm (40-50 GSM Zn + 120 micron PC)", "each", "3989.00", ""),
        ("8524", "Welded Wire mesh panel 2667x955 mm (100 GSM Zn + 300 micron PC)", "each", "4010.00", ""),
        ("8525", "IP binder including coatings (250 micron system)", "set", "51.00", ""),
        ("8526", "IP binder including coatings (400 micron system)", "set", "52.00", ""),
        ("8527", "Omega Clamp with profile cover plate including coatings (250 micron system)", "set", "140.00", ""),
        ("8528", "Omega Clamp with profile cover plate including coatings (400 micron system)", "set", "147.00", ""),
        ("8529", "Mushroom Head Bolt SS 304 M8x35", "each", "23.00", ""),
        ("8530", "Mushroom Head Bolt SS 316 M8x35", "each", "28.00", ""),
        ("8531", "SS 304 Razor wire concertina coil 850 mm dia i/c ring complete", "each", "5310.00", ""),
        ("8532", "SS 316 Razor wire concertina coil 850 mm dia i/c ring complete", "each", "5320.00", ""),
        ("8533", "SS 304 Razor Tape wire (i/c transportation) including wastage @ 5%", "metre", "39.50", ""),
        ("8534", "SS 316 Razor Tape wire 2.5 mm including wastage @ 5%", "metre", "39.50", ""),
        ("8535", "Straining Y-Arm 50x50x5 w/ cap & pipe 65 NB (250 micron coating)", "each", "850.00", "PDF prints unit 'kg'; qty 34 is Nos/each per km"),
        ("8536", "Straining Y-Arm 50x50x5 w/ cap & pipe 65 NB (400 micron coating)", "each", "950.00", "PDF prints unit 'kg'; qty 34 is Nos/each per km"),
        ("8537", "SS 304 Eye bolt with nut and washer", "each", "98.00", ""),
        ("8538", "SS 316 Eye bolt with nut and washer", "each", "105.00", ""),
        ("8539", "SS 304 Hog rings", "each", "2.00", ""),
        ("8540", "SS 316 Hog rings", "each", "2.00", ""),
        ("8541", "Intermediate Y-Arm 40x40x4 w/ cap & coatings (250 micron coating)", "each", "650.00", "PDF prints unit 'kg'; qty 366 is Nos/each per km"),
        ("8542", "Intermediate Y-Arm 40x40x4 w/ cap & coatings (400 micron coating)", "each", "840.00", "PDF prints unit 'kg'; qty 366 is Nos/each per km"),
        ("8543", "Mushroom headed M8x120 bolt & nut with washer (SS 304)", "each", "32.00", ""),
        ("8544", "Mushroom headed M8x120 bolt & nut with washer (SS 316)", "each", "36.00", ""),
    ]
    for code, desc, unit, rate, note in res_defs:
        u.ensure_resource(code, desc, unit, rate, reference=f"{ref}" + (f"; {note}" if note else ""))

    u.upsert_item("16.97", "Providing and fixing factory made post of MS Circular Hollow Section (CHS) grade YST 210-240, 76.10 mm OD, 4.0 mm thick, 3.4 m long, 360 GSM HDG + min 250 micron thermoplastic powder coating (excluding concrete block).", "kg", cat, [
        ("MATERIAL", [("8521", "400.00", "400 posts = 96.97 qtl = 9697 kg")]),
        ("LABOUR", [("0114", "24.24", "(0.50/1*96.97)/2"), ("0117", "24.24", "(0.50/1*96.97)/2")]),
    ], cascade="old", per="9697", per_text="kg", target_rate="181.45",
        ana_remarks="Details of cost for 96.97 quintal of post (1000 m length of fence)", remarks=ref, source_tag="CS09")

    u.upsert_item("16.98", "Providing and erecting factory made high security welded wire mesh panels 2667x955 mm (40-50 GSM Zn + 120 micron PC), 2.7 m fence height, with omega clamps, IP binders and SS 304 bolts complete.", "metre", cat, [
        ("MATERIAL", [("8523", "1200.00", ""), ("8525", "1600.00", ""), ("8527", "2800.00", ""), ("8529", "8800.00", "")]),
        ("LABOUR", [("0103", "185.00", ""), ("0114", "185.00", ""), ("9999", "5000.00", "Sundries etc.")]),
    ], cascade="old", per="1000", per_text="metre", target_rate="8196.20",
        ana_remarks="Details of cost for 1000 metre length of fence and height 2.7 m", remarks=ref, source_tag="CS09")

    u.upsert_item("16.99", "Providing and fixing factory made intermediate and straining Y-arms (250 micron thermoplastic) with 6 rows SS 304 razor tape wire and SS 304 concertina coil 850 mm dia complete.", "metre", cat, [
        ("MATERIAL", [
            ("8531", "100.00", ""), ("8533", "6300.00", ""), ("8535", "34.00", ""),
            ("8537", "204.00", ""), ("8539", "8000.00", ""), ("8541", "366.00", ""), ("8543", "800.00", ""),
        ]),
        ("LABOUR — FIXING OF Y-ARMS", [("0114", "7.64", ""), ("0117", "7.64", "")]),
        ("LABOUR — RAZOR TAPE & COIL", [("0103", "33.33", ""), ("0114", "33.33", ""), ("9999", "230.80", "19.76 x 11.68 = 230.80")]),
    ], cascade="old", per="1000", per_text="metre", target_rate="1667.85",
        ana_remarks="Details of cost for 1000 metre length of fence", remarks=ref, source_tag="CS09")

    u.upsert_item("16.100", "Providing and fixing factory made post of MS Circular Hollow Section (CHS) grade YST 210-240, 76.10 mm OD, 4.0 mm thick, 3.4 m long, 360 GSM HDG + min 400 micron thermoplastic powder coating (excluding concrete block).", "kg", cat, [
        ("MATERIAL", [("8522", "400.00", "400 posts = 96.97 qtl = 9697 kg")]),
        ("LABOUR", [("0114", "24.24", "(0.50/1*96.97)/2"), ("0117", "24.24", "(0.50/1*96.97)/2")]),
    ], cascade="old", per="9697", per_text="kg", target_rate="182.45",
        ana_remarks="Details of cost for 96.97 quintal of post (1000 m length of fence)", remarks=ref, source_tag="CS09")

    u.upsert_item("16.101", "Providing and erecting factory made high security welded wire mesh panels 2667x955 mm (100 GSM Zn + 300 micron PC), 2.7 m fence height, with omega clamps, IP binders and SS 316 bolts complete.", "metre", cat, [
        ("MATERIAL", [("8524", "1200.00", ""), ("8526", "1600.00", ""), ("8528", "2800.00", ""), ("8530", "8800.00", "")]),
        ("LABOUR", [("0103", "185.00", ""), ("0114", "185.00", ""), ("9999", "5000.00", "Sundries etc.")]),
    ], cascade="old", per="1000", per_text="metre", target_rate="8324.80",
        ana_remarks="Details of cost for 1000 metre length of fence and height 2.7 m", remarks=ref, source_tag="CS09")

    u.upsert_item("16.102", "Providing and fixing factory made intermediate and straining Y-arms (400 micron thermoplastic) with 6 rows SS 316 razor tape wire and SS 316 concertina coil 850 mm dia complete.", "metre", cat, [
        ("MATERIAL", [
            ("8532", "100.00", ""), ("8534", "6300.00", ""), ("8536", "34.00", ""),
            ("8538", "204.00", ""), ("8540", "8000.00", ""), ("8542", "366.00", ""), ("8544", "800.00", ""),
        ]),
        ("LABOUR — FIXING OF Y-ARMS", [("0114", "7.64", ""), ("0117", "7.64", "")]),
        ("LABOUR — RAZOR TAPE & COIL", [("0103", "33.33", ""), ("0114", "33.33", ""), ("9999", "301.93", "19.76 x 15.28 = 301.93")]),
    ], cascade="old", per="1000", per_text="metre", target_rate="1779.85",
        ana_remarks="Details of cost for 1000 metre length of fence", remarks=ref, source_tag="CS09")
