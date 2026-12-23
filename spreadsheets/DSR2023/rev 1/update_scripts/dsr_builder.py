"""Reusable builder helpers for applying DSR 2023 / DAR 2023 amendments via GEstimator's engine.

Uses ScheduleDatabase from C:\\Users\\HP\\Documents\\GitHub\\GEstimator so all analyses,
sub-analyses, resources, totals, and atomic writes match the desktop app exactly.
"""
from decimal import Decimal as D
import sys

GESTIMATOR_REPO = r"C:\Users\HP\Documents\GitHub\GEstimator"
if GESTIMATOR_REPO not in sys.path:
    sys.path.insert(0, GESTIMATOR_REPO)

from estimator.data.schedule import (  # noqa: E402
    ResourceItemModel,
    ScheduleDatabase,
    ScheduleItemModel as M,
)
from estimator.undo import Stack  # noqa: E402

GST_OLD = D("0.2127")
GST_NEW = D("0.18")
SUB_ANA_CAT = "SUB ANALYSIS"


class DSRUpdater:
    """Thin wrapper around ScheduleDatabase with idempotent upsert and rate verification."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.db = ScheduleDatabase(Stack())
        self.db.open_database(db_path)
        self.R = self.db.ResourceTable
        self.RC = self.db.ResourceCategoryTable
        self.T = self.db.ScheduleTable
        self.TC = self.db.ScheduleCategoryTable
        self.log = []

    def close(self):
        self.db.close_database()

    def ensure_resource_category(self, name: str):
        row = self.RC.get_or_none(self.RC.description == name)
        if not row:
            max_order = self.RC.select(self.RC.order).order_by(self.RC.order.desc()).first()
            next_order = (max_order.order + 1) if max_order else 0
            row = self.RC.create(description=name, order=next_order)
        return row

    def ensure_schedule_category(self, name: str):
        row = self.TC.get_or_none(self.TC.description == name)
        if not row:
            max_order = self.TC.select(self.TC.order).order_by(self.TC.order.desc()).first()
            next_order = (max_order.order + 1) if max_order else 0
            row = self.TC.create(description=name, order=next_order)
        return row

    def res(self, code: str) -> ResourceItemModel:
        r = self.R.select(self.R, self.RC).join(self.RC).where(self.R.code == code).first()
        if not r:
            raise KeyError(f"Resource code not found: {code}")
        return ResourceItemModel(
            r.code, r.description, r.unit, D(str(r.rate)), D(str(r.vat or 0)),
            D(str(r.discount or 0)), r.reference or "", r.category.description,
        )

    def ensure_resource(self, code: str, description: str, unit: str, rate,
                        category: str = "MATERIALS", reference: str = "") -> ResourceItemModel:
        rate_d = D(str(rate))
        row = self.R.select(self.R, self.RC).join(self.RC).where(self.R.code == code).first()
        if row:
            # Verify existing rate matches if it's our own amendment resource, otherwise raise
            if abs(D(str(row.rate)) - rate_d) > D("0.01"):
                raise ValueError(
                    f"Resource collision on {code}: DB has rate={row.rate} ({row.description[:40]}), "
                    f"wanted rate={rate_d} ({description[:40]})"
                )
            return self.res(code)
        model = ResourceItemModel(code, description, unit, rate_d, D(0), D(0), reference, category)
        if not self.db.insert_resource_atomic(model):
            raise RuntimeError(f"Failed to insert resource {code}")
        return model

    def ensure_sub_item_resource(self, code: str, description: str, unit: str, rate,
                                 reference: str = "") -> ResourceItemModel:
        """Ensure a schedule-item-as-resource entry exists under SUB ANALYSIS."""
        rate_d = D(str(rate))
        row = self.R.get_or_none(self.R.code == code)
        if row:
            if abs(D(str(row.rate)) - rate_d) > D("0.01"):
                # Dedicated override code should be used instead of mutating an existing item's rate
                raise ValueError(f"Sub-analysis resource {code} exists with rate {row.rate} != {rate_d}")
            return self.res(code)
        model = ResourceItemModel(code, description, unit, rate_d, D(0), D(0), reference, SUB_ANA_CAT)
        if not self.db.insert_resource_atomic(model):
            raise RuntimeError(f"Failed to insert sub-analysis resource {code}")
        return model

    def ensure_heading(self, code: str, description: str, category: str,
                       parent: str = None, remarks: str = ""):
        self.ensure_schedule_category(category)
        existing = self.T.get_or_none(self.T.code == code)
        if existing:
            self.T.update(description=description, remarks=remarks).where(self.T.id == existing.id).execute()
            return existing.code
        m = M(code, description, "", D(0), D(1), category=category, parent=parent, remarks=remarks)
        if not self.db.insert_item_atomic(m, update=False):
            raise RuntimeError(f"Failed to insert heading {code}")
        return code

    @staticmethod
    def _add_overhead_chain(m: M, cascade: str, has_a_rows: bool, water: bool = True):
        """Add DAR 2023 overhead cascade: 'old' (original DAR 2023) or 'new' (OM 02-E)."""
        label = "W-A" if has_a_rows else "W"
        m.add_ana_sum(f"TOTAL ({label})")
        if cascade == "old":
            if water:
                m.add_ana_weight(f'Add 1 % water charges on "{label}"', D("0.01"))
                m.add_ana_sum("TOTAL (X)")
            m.add_ana_weight('Add GST on "X" (multiplying factor 0.2127)', GST_OLD)
            m.add_ana_sum("TOTAL (Y)")
            m.add_ana_weight('Add 15 % CP & OH on "Y"', D("0.15"))
            m.add_ana_sum("TOTAL (Z)")
            m.add_ana_weight('Add cess @ 1 % on "Z"', D("0.01"))
            m.add_ana_sum("TOTAL")
        elif cascade == "new":
            if water:
                m.add_ana_weight(f'Add 1 % water charges on "{label}"', D("0.01"))
                m.add_ana_sum("TOTAL (X)")
            m.add_ana_weight('Add 15 % CP & OH on "X"', D("0.15"))
            m.add_ana_sum("TOTAL (Y)")
            m.add_ana_weight('Add cess @ 1 % on "Y"', D("0.01"))
            m.add_ana_sum("TOTAL (Z)")
            m.add_ana_weight('Add GST @ 18 % on "Z"', GST_NEW)
            m.add_ana_sum("TOTAL")
        else:
            raise ValueError(f"Unknown cascade: {cascade}")

    def upsert_item(
        self,
        code: str,
        description: str,
        unit: str,
        category: str,
        groups: list,
        *,
        parent: str = None,
        cascade: str = "old",
        water: bool = True,
        a_rows: list = (),
        per=None,
        per_text: str = None,
        say=2.5,
        target_rate=None,
        remarks: str = "",
        ana_remarks: str = "",
        extra_resources: dict = None,
        source_tag: str = "",
    ):
        """Insert or update a schedule item with its full DAR rate analysis."""
        self.ensure_schedule_category(category)
        existing_row = self.T.get_or_none(self.T.code == code)
        if existing_row:
            m = self.db.get_item(code, modify_res_code=False)
            m.description = description
            m.unit = unit
            m.remarks = remarks
            m.ana_remarks = ana_remarks
        else:
            m = M(code, description, unit, D(0), D(1), category=category,
                  parent=parent, remarks=remarks, ana_remarks=ana_remarks)

        m.ana_items = []
        resources = dict(extra_resources or {})

        def resolve_rows(lst):
            out = []
            for item in lst:
                rc, q, rem = item[0], item[1], (item[2] if len(item) > 2 else "")
                if rc not in resources:
                    resources[rc] = self.res(rc)
                out.append([rc, D(str(q)), rem or ""])
            return out

        for gname, lst in groups:
            if lst:
                m.add_ana_group(gname, resolve_rows(lst))

        self._add_overhead_chain(m, cascade=cascade, has_a_rows=bool(a_rows), water=water)

        if a_rows:
            m.add_ana_group("ITEMS AT SCHEDULE RATES (A), INCLUSIVE OF OVERHEADS", resolve_rows(a_rows))
            m.add_ana_sum("TOTAL")

        if per is not None and D(str(per)) != D(1):
            m.add_ana_sum(f"Cost for {per} {per_text or unit}")
            m.add_ana_times(f"Cost for 1 {unit}", D(1) / D(str(per)))

        if say is not None:
            m.add_ana_round("Say", say)

        m.resources = resources
        m.evaluate_results()
        calc = D(str(m.get_ana_rate())).quantize(D("0.01"))
        target = D(str(target_rate)).quantize(D("0.01")) if target_rate is not None else calc
        m.rate = target

        if not self.db.insert_item_atomic(m, update=existing_row is not None):
            raise RuntimeError(f"Failed to save item {code}")

        diff = target - calc
        self.log.append((source_tag, code, str(unit), str(target), str(calc), str(diff), cascade))
        return target, calc

    def print_report(self):
        print(f"\n{'SOURCE':8s} {'CODE':12s} {'UNIT':6s} {'BOOK':>10s} {'CALC':>10s} {'DIFF':>7s}  CASCADE")
        print("-" * 70)
        flagged = 0
        for src, code, unit, book, calc, diff, cas in self.log:
            flag = ""
            if abs(D(diff)) > D("0.10"):
                flag = "  <-- CHECK"
                flagged += 1
            print(f"{src:8s} {code:12s} {unit:6s} {book:>10s} {calc:>10s} {diff:>7s}  {cas}{flag}")
        print(f"\nTotal items written: {len(self.log)}  |  Diffs > 0.10: {flagged}")
