"""Part 2 of DSR 2023 amendments: CS 02, CS 08 (DAR 07), CS 10 (DAR 09), CS 11 (DAR 10), CS 12 (DAR 11)."""
from decimal import Decimal as D
from dsr_builder import DSRUpdater


def apply_cs02(u: DSRUpdater):
    """CS 02 / DAR CS 02 Vol II (07.03.2024): SH 22 Hybrid Polyurea Waterproofing (6 new items).

    Uses OLD GST cascade (+1% WC -> +0.2127 GST -> +15% CP&OH -> +1% Cess).
    Note: 22.27A.2 PDF has a broken Excel CP&OH cell (prints 164.46 instead of ~3491.34);
    database keeps exact DAR formula in ana_items and printed book rate 2885.30 in rate.
    """
    ref = "DAR 2023 CS 02 Vol-II (07.03.2024)"
    cat = "WATER PROOFING"
    # New materials/plant without CPWD numeric codes in the PDF
    u.ensure_resource("CS02.PRIM", "Two component solvent free resin / epoxy primer", "kg", "450.00", reference=ref)
    u.ensure_resource("CS02.POLY", "Hybrid polyurea polyurethane component Part A & B", "kg", "680.00", reference=ref)
    u.ensure_resource("CS02.GEOT", "Non woven polypropylene geotextile 120 gsm (tensile >= 2.40 kN/m)", "sqm", "71.15", reference=ref)
    u.ensure_resource("CS02.DRBD", "20-25 mm thick polyethylene HDPE drain board with inbuilt geotextile", "sqm", "270.00", reference=ref)
    u.ensure_resource("CS02.SAND", "Washed coarse sand (kg rate as in CS 02)", "kg", "1.50", reference=f"{ref}; PDF uses 0982 in kg @ 1.50")
    u.ensure_resource("CS02.WPC", "Waterproofing compound (liquid)", "litre", "160.00", reference=ref)
    u.ensure_resource("CS02.HM1", "Hire charges of spray machine", "day", "1000.00", category="HIRE CHARGES OF PLANTS & MACHINERY", reference=ref)
    u.ensure_resource("CS02.HM2", "Hire charges of two component hot spray machine", "day", "1500.00", category="HIRE CHARGES OF PLANTS & MACHINERY", reference=ref)
    # Schedule-rate sub-item references
    r_422 = u.ensure_sub_item_resource("4.2.2", "Rate as per item 4.2.2 (CC 1:1.5:3)", "cum", "10357.55", reference=ref)
    r_1556 = u.ensure_sub_item_resource("15.56", "Rate as per item 15.56 (dismantling old plaster)", "sqm", "54.65", reference=ref)
    r_1310 = u.ensure_sub_item_resource("13.10", "Rate as per item 13.10 (15 mm cement plaster 1:3)", "sqm", "506.60", reference=ref)
    # 22.28A.2 PDF cites "13.10" @ 380.40 for 6 mm plaster (not actual DB 13.10 = 506.60)
    r_1310_6 = u.ensure_sub_item_resource("CS02.1310_6", "6 mm cement plaster 1:3 as cited in CS 02 item 22.28A.2 (@ 380.40)", "sqm", "380.40", reference=f"{ref}; PDF cites 13.10 @ 380.40")
    subs = {"4.2.2": r_422, "15.56": r_1556, "13.10": r_1310, "CS02.1310_6": r_1310_6}

    u.ensure_heading("22.27", (
        "Providing and spray applying two component hybrid polyurea polyurethane waterproofing system "
        "at all levels for podium garden waterproofing by manufacturer or approved applicator: brushing "
        "& vacuum cleaning, surface repair, solvent-free epoxy primer (0.20-0.40 kg/sqm), washed coarse "
        "sand sprinkling (0.25-0.40 kg/sqm), hybrid polyurea coating (min 1.5 mm DFT, elongation >400%, "
        "Shore A >75, tensile >=10 MPa), 120 gsm non-woven polypropylene geotextile, and 20-25 mm HDPE "
        "dimple drain board with inbuilt geotextile (screed 1:1.5:3 paid separately where applicable)."
    ), cat, remarks=ref)
    u.upsert_item("22.27.1", "New Work on Horizontal Surfaces", "sqm", cat, [
        ("SURFACE PREPARATION", [("9999", "200", "Brushing and vacuum cleaning of surface")]),
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "3.25", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
        ("GEOTEXTILE & DRAIN BOARD", [("CS02.GEOT", "10.20", ""), ("CS02.DRBD", "10.20", ""), ("0160", "0.11", ""), ("0114", "0.11", "")]),
    ], parent="22.27", cascade="old", per="10", per_text="sqm", target_rate="2701.95",
        ana_remarks="Details of cost for 10 sqm (4.00 x 2.50 m)", remarks=ref, source_tag="CS02")

    u.ensure_heading("22.28", (
        "Providing and spray applying two component hybrid polyurea polyurethane waterproofing system "
        "at all levels for podium garden waterproofing on vertical surfaces: brushing & vacuum cleaning, "
        "CC 1:1.5:3 concave coving 75x75 mm, solvent-free epoxy primer (0.20-0.40 kg/sqm), washed coarse "
        "sand sprinkling (0.40-0.50 kg/sqm), and hybrid polyurea coating (min 1.5 mm DFT)."
    ), cat, remarks=ref)
    u.upsert_item("22.28.1", "New Work on Vertical Surfaces", "sqm", cat, [
        ("SURFACE PREPARATION", [("9999", "200", "Brushing and vacuum cleaning of surface")]),
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "4.50", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
    ], parent="22.28", cascade="old", a_rows=[("4.2.2", "0.08", "CC 1:1.5:3 coving 0.075x0.075x15")],
        per="10", per_text="sqm", target_rate="2243.70", extra_resources=subs,
        ana_remarks="Details of cost for height 0.67 m x length 15 m = 10 sqm",
        remarks=f"{ref}. NOTE: PDF has Excel typo printing 1% cess on 'Z-A' = 19.87 instead of 215.88 (book rate 2243.70 vs corrected analysis 2263.30).",
        source_tag="CS02")

    u.ensure_heading("22.27A", (
        "Old work — two component hybrid polyurea polyurethane waterproofing system at all levels for "
        "podium garden waterproofing on horizontal surfaces (including dismantling, surface prep, primer, "
        "sand, polyurea min 1.5 mm DFT, 120 gsm geotextile, 50 mm CC 1:1.5:3 screed, and HDPE drain board)."
    ), cat, remarks=ref)
    u.upsert_item("22.27A.1", "Old work of integral water proofing treatment surface (i.e. brick coba) on Horizontal surfaces", "sqm", cat, [
        ("SURFACE CLEANING & SLURRY", [("0367", "0.02", "Cement slurry"), ("CS02.WPC", "0.09", ""), ("0115", "0.54", ""), ("0155", "0.27", ""), ("9999", "10.79", "Brushes/Vacuum cleaner etc.")]),
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "3.25", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
        ("GEOTEXTILE & DRAIN BOARD", [("CS02.GEOT", "10.20", ""), ("CS02.DRBD", "10.20", ""), ("0160", "0.11", ""), ("0114", "0.11", "")]),
    ], parent="22.27A", cascade="old", a_rows=[
        ("15.56", "10", "Dismantling brick coba cement plaster"),
        ("4.2.2", "0.50", "50 mm CC 1:1.5:3 screed"),
    ], per="10", per_text="sqm", target_rate="3319.55", extra_resources=subs,
        ana_remarks="Details of cost for 4 m x 2.5 m = 10 sqm", remarks=ref, source_tag="CS02")

    u.upsert_item("22.27A.2", "Old work of APP treated on Horizontal surfaces", "sqm", cat, [
        ("REMOVAL & MODIFIED MORTAR", [("0114", "0.36", "APP removal & grinding"), ("9999", "88", "Modified cement mortar & vacuum cleaning")]),
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "3.25", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
        ("GEOTEXTILE & DRAIN BOARD", [("CS02.GEOT", "10.20", ""), ("CS02.DRBD", "10.20", ""), ("0160", "0.11", ""), ("0114", "0.11", "")]),
    ], parent="22.27A", cascade="old", a_rows=[("4.2.2", "0.50", "50 mm CC 1:1.5:3 screed")],
        per="10", per_text="sqm", target_rate="2885.30", extra_resources=subs,
        ana_remarks="Details of cost for 10 sqm",
        remarks=f"{ref}. NOTE: PDF has Excel formula error printing 15% CP&OH = 164.46 instead of 3491.34 (book rate 2885.30 vs corrected analysis ~3221.30).",
        source_tag="CS02")

    u.ensure_heading("22.28A", (
        "Old work — two component hybrid polyurea polyurethane waterproofing system on vertical surfaces "
        "(including dismantling/re-plastering, 75x75 mm CC 1:1.5:3 coving, primer, sand, and polyurea min 1.5 mm DFT)."
    ), cat, remarks=ref)
    u.upsert_item("22.28A.1", "Old work on brick masonry wall", "sqm", cat, [
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "4.50", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
    ], parent="22.28A", cascade="old", a_rows=[
        ("15.56", "10", "Dismantling old plaster"),
        ("13.10", "10", "15 mm cement plaster 1:3"),
        ("4.2.2", "0.08", "CC 1:1.5:3 coving 0.075x0.075x15"),
    ], per="10", per_text="sqm", target_rate="2759.95", extra_resources=subs,
        ana_remarks="Details of cost for height 0.67 m x length 15 m = 10 sqm", remarks=ref, source_tag="CS02")

    u.upsert_item("22.28A.2", "Old work on RCC wall", "sqm", cat, [
        ("PRIMER COAT", [("CS02.PRIM", "3.30", ""), ("0157", "0.02", ""), ("0115", "0.04", ""), ("CS02.HM1", "0.02", ""), ("9999", "8.06", "Sundries")]),
        ("SAND SPRINKLING", [("CS02.SAND", "4.50", ""), ("0115", "0.02", "")]),
        ("POLYUREA COATING", [("CS02.POLY", "19.25", ""), ("0138", "0.04", ""), ("0114", "0.08", ""), ("0160", "0.04", ""), ("CS02.HM2", "0.04", "")]),
    ], parent="22.28A", cascade="old", a_rows=[
        ("CS02.1310_6", "10", "6 mm cement plaster 1:3 (PDF cites 13.10 @ 380.40)"),
        ("4.2.2", "0.08", "CC 1:1.5:3 coving 0.075x0.075x15"),
    ], per="10", per_text="sqm", target_rate="2579.10", extra_resources=subs,
        ana_remarks="Details of cost for 10 sqm",
        remarks=f"{ref}. PDF cites item 13.10 @ 380.40/sqm for 6 mm plaster.", source_tag="CS02")


def apply_cs08(u: DSRUpdater):
    """CS 08 DSR / DAR CS 07 Vol I (12.11.2025): Modify item 5.49 (RCC Diaphragm Wall)."""
    ref = "DAR 2023 CS 07 / DSR CS 08 (12.11.2025)"
    old = u.T.get_or_none(u.T.code == "5.49")
    if not old:
        raise KeyError("Item 5.49 missing from DB")
    new_desc = (
        old.description
        .replace("using minimum 400kg. cement per cum", "using minimum 350 kg cement per cum")
        .replace(
            "necessary guide walls as required and as specified",
            "necessary guide walls of Reinforced cement concrete grade M-25 using minimum cement content "
            "of 330 kg per cum (considering moderate exposure condition as per IS 456: 2000) as required and as specified",
        )
    )
    subs = {
        "5.33.1.1": u.ensure_sub_item_resource("5.33.1.1", "Rate as per item 5.33.1.1 (RCC M-25 upto plinth)", "cum", "9504.75", reference=ref),
        "5.33.1.2": u.ensure_sub_item_resource("5.33.1.2", "Rate as per item 5.33.1.2 (RCC M-30 upto plinth)", "cum", "9655.70", reference=ref),
        "5.22.6": u.ensure_sub_item_resource("5.22.6", "Rate as per item 5.22.6 (TMT bars Fe-500D)", "kg", "107.85", reference=ref),
        "10.22": u.ensure_sub_item_resource("10.22", "Rate as per item 10.22 (Welding)", "cm", "3.70", reference=ref),
        "15.60": u.ensure_sub_item_resource("15.60", "Rate as per item 15.60 (Disposal of rubbish/malba)", "cum", "263.95", reference=ref),
        "15.3": u.ensure_sub_item_resource("15.3", "Rate as per item 15.3 (Demolishing RCC)", "cum", "3551.25", reference=ref),
    }
    u.upsert_item("5.49", new_desc, "cum", "REINFORCED CEMENT CONCRETE", [
        ("MATERIAL", [
            ("0082", "240", ""),
            ("7183", "13.81", "Bentonite @6% of RCC qty"),
            ("0367", "6.90", "Add 10% extra cement due to concreting under water"),
            ("0367", "2.40", "Add cement for grouting of wall using nozzles"),
            ("0025", "1.00", ""),
            ("1005", "18.084", "Extra reinforcement for hooks @ 5% of cage"),
            ("9999", "23530", "Labour for grouting diaphragm wall under pressure i/c fixing nozzle etc"),
            ("7318", "276.19", "Retarders/plasticizers @ 0.4% cement qty"),
            ("8954", "240", ""),
            ("8955", "240", ""),
            ("0026", "2.00", ""),
            ("9999", "1177", "Sundries (Extra for concreting by Trimme)"),
            ("9999", "19200", "Sundries (Design Charges)"),
        ]),
    ], cascade="old", a_rows=[
        ("5.33.1.1", "11.70", "Guide wall RCC M-25 (PDF code col still prints 5.1.3)"),
        ("5.22.6", "819", "Reinforcement @ 70 kg/cum for guide wall"),
        ("5.33.1.2", "164.40", "RMC M-30 incl. 10% bulge & top 50 cm (PDF code col still prints 5.33.1.1)"),
        ("10.22", "6161", "Extra for welding reinforcement cage"),
        ("15.60", "193.32", "Disposal of bentonite muck/slurry + excavated earth"),
        ("15.3", "27.00", "Disposal of chipping/dismantling contaminated concrete & guide wall (was 20.40)"),
    ], per="144", per_text="cum", target_rate="20870.40", extra_resources=subs,
        ana_remarks="Details of cost for 144.0 cum (20 m x 12 m x 0.60 m = 240 sqm)",
        remarks=f"{ref}: Updated from Rs 20460.45 to Rs 20870.40/cum.", source_tag="CS08")


def apply_cs10(u: DSRUpdater):
    """CS 10 DSR / DAR CS 09 Vol II (23.07.2026): SH 13 Ready Mix Plaster (13.117.1-3, 13.118)."""
    ref = "DAR 2023 CS 09 / DSR CS 10 (23.07.2026)"
    cat = "FINISHING"
    u.ensure_resource("0809", "Premixed ready-mix plaster (min compressive strength 6.0 MPa)", "kg", "9.00", reference=ref)
    u.ensure_heading("13.117", (
        "Providing and applying Ready Mix Plaster of approved brand and manufacturer, having minimum "
        "compressive Strength of 6.0MPa, of specified thickness in one coat on new/old surface of "
        "walls/ceiling, using factory produced, pre-blended, premixed, formulated ready-mix mortar "
        "supplied in dry form requiring only the addition of water at the site before start of application, "
        "and including applying Portland cement slurry @0.40Kg/Sqm applied on hacked/uneven background "
        "such as bare brick/CC and Block/RCC surface after preparation of surface etc. complete as per "
        "manufacturer's specification finished in smooth line and level at locations and all floors."
    ), cat, remarks=ref)
    for code, desc, rm_qty, m_qty, c_qty, b_qty, burrs, scaff, rate in [
        ("13.117.1", "6 mm thick", "108.00", "0.51", "0.51", "0.46", "13.39", "11.70", "318.30"),
        ("13.117.2", "12 mm thick", "216.00", "0.67", "0.67", "0.46", None, "12.61", "488.80"),
        ("13.117.3", "15 mm thick", "258.00", "0.80", "0.80", "0.495", None, "12.61", "576.10"),
    ]:
        lab = [("0155", m_qty, ""), ("0115", c_qty, ""), ("0101", b_qty, "")]
        if burrs:
            lab.append(("9999", burrs, "Extra for removing burrs, cleaning with wire brushes, pock making"))
        lab.append(("9999", scaff, "Scaffolding & sundries"))
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIAL", [("0809", rm_qty, ""), ("0367", "0.004", "Cement for slurry @ 0.40 kg/sqm")]),
            ("LABOUR", lab),
        ], parent="13.117", cascade="old", per="10", per_text="sqm", target_rate=rate,
            ana_remarks="Details of cost for 10.00 sqm", remarks=ref, source_tag="CS10")

    u.upsert_item("13.118", (
        "Providing and applying 18 mm thick two coat readymade plaster, of approved brand and manufacturer, "
        "on new/old surface of walls, using factory produced, pre-blended, premixed, formulated ready-mix "
        "mortar, having minimum compressive strength of 6.0MPa, supplied in dry form requiring only the "
        "addition of water at the site before start of application. It shall be applied on hacked/uneven "
        "background such as bare brick/CC and Block/RCC work on walls as per manufacturers specification "
        "including applying Portland cement slurry @0.40Kg/Sqm. It shall be applied in two layers, under "
        "layer 12mm thick finished with top layer 6mm thick finished in smooth line and level etc. complete."
    ), "sqm", cat, [
        ("MATERIAL", [("0809", "324.00", ""), ("0367", "0.004", "Cement for slurry @ 0.40 kg/sqm")]),
        ("LABOUR", [("0155", "1.21", ""), ("0115", "1.21", ""), ("0101", "0.525", ""), ("9999", "12.61", "Scaffolding & sundries")]),
    ], cascade="old", per="10", per_text="sqm", target_rate="757.00",
        ana_remarks="Details of cost for 10 sqm", remarks=ref, source_tag="CS10")


def apply_cs11(u: DSRUpdater):
    """CS 11 DSR / DAR CS 10 Vol II (23.07.2026): SH 13 Self-Curing Ready Mix Plaster (13.119.1-3, 13.120)."""
    ref = "DAR 2023 CS 10 / DSR CS 11 (23.07.2026)"
    cat = "FINISHING"
    u.ensure_resource("0807", "Premixed Self curing/Curing-Free Ready-Mix Plaster (min 6.0 MPa)", "kg", "10.50", reference=ref)
    u.ensure_heading("13.119", (
        "Providing and applying Self Curing/Curing Free Ready-Mix Plaster of approved brand and manufacture, "
        "having minimum compressive Strength of 6.0MPa, of specified thickness in one coat on new/old surface "
        "of walls/ceiling, eliminating the need for post-application of water (curing). Ambient temperature "
        "at application <=40 deg C. Including applying Portland cement slurry @0.40Kg/Sqm complete at all floors."
    ), cat, remarks=ref)
    for code, desc, rm_qty, m_qty, c_qty, b_qty, burrs, scaff, rate in [
        ("13.119.1", "6 mm thick", "108.00", "0.51", "0.51", "0.23", "13.39", "11.70", "314.65"),
        ("13.119.2", "12 mm thick", "216.00", "0.67", "0.67", "0.23", None, "12.61", "508.20"),
        ("13.119.3", "15 mm thick", "258.00", "0.80", "0.80", "0.25", None, "12.61", "602.70"),
    ]:
        lab = [("0155", m_qty, ""), ("0115", c_qty, ""), ("0101", b_qty, "")]
        if burrs:
            lab.append(("9999", burrs, "Extra for removing burrs, cleaning with wire brushes, pock making"))
        lab.append(("9999", scaff, "Scaffolding & sundries"))
        u.upsert_item(code, desc, "sqm", cat, [
            ("MATERIAL", [("0807", rm_qty, ""), ("0367", "0.004", "Cement for slurry @ 0.40 kg/sqm (PDF displays 0.00)")]),
            ("LABOUR", lab),
        ], parent="13.119", cascade="old", per="10", per_text="sqm", target_rate=rate,
            ana_remarks="Details of cost for 10.00 sqm", remarks=ref, source_tag="CS11")

    u.upsert_item("13.120", (
        "Providing and applying Self Curing/Curing Free Ready-Mix Plaster (min 6.0 MPa), 18 mm thick "
        "in two coats (under layer 12 mm thick finished with top layer 6 mm thick), eliminating "
        "post-application curing (ambient temp <=40 deg C), including Portland cement slurry @0.40Kg/Sqm complete."
    ), "sqm", cat, [
        ("MATERIAL", [("0807", "324.00", ""), ("0367", "0.004", "Cement for slurry @ 0.40 kg/sqm (PDF displays 0.00)")]),
        ("LABOUR", [("0155", "1.21", ""), ("0115", "1.21", ""), ("0101", "0.26", ""), ("9999", "12.61", "Scaffolding & sundries")]),
    ], cascade="old", per="10", per_text="sqm", target_rate="795.40",
        ana_remarks="Details of cost for 10.00 sqm", remarks=ref, source_tag="CS11")


def apply_cs12(u: DSRUpdater):
    """CS 12 DSR / DAR CS 11 Vol I (04.08.2026): SH 5 Stainless Steel Rebars (5.22.7, 5.22A.7)."""
    ref = "DAR 2023 CS 11 / DSR CS 12 (04.08.2026)"
    cat = "REINFORCED CEMENT CONCRETE"
    u.ensure_resource("4003", "Stainless Steel deformed bars Grade G (410L), as per IS: 16651", "quintal", "11066.65", reference=ref)
    for code, parent in [("5.22.7", "5.22"), ("5.22A.7", "5.22A")]:
        u.upsert_item(code, "Hot Rolled stainless steel Deformed Bars Grade G (410L), as per IS: 16651", "kg", cat, [
            ("MATERIAL", [("4003", "1.05", "1.00 q + 5% wastage"), ("9999", "26", "Cover block")]),
            ("LABOUR", [("0102", "1", "Blacksmith 1st class (PDF prints 102)"), ("0114", "1", ""), ("9999", "26.91", "Sundries and binding wire")]),
        ], parent=parent, cascade="old", per="100", per_text="kg", target_rate="190.25",
            ana_remarks="Details of cost for 1 quintal (100 kg)", remarks=ref, source_tag="CS12")
