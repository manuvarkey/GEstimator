"""Verify the estimation engine remains usable without the application package."""

import ast
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1] / "estimator"


class EngineBoundary(unittest.TestCase):
    def test_engine_has_no_application_imports(self):
        forbidden = {"modern", "backend", "gi"}
        violations = []
        for path in sorted(ENGINE.rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                else:
                    continue
                violations.extend(
                    f"{path.relative_to(ENGINE)}:{node.lineno}: {name}"
                    for name in names
                    if name.partition(".")[0] in forbidden
                )
        self.assertEqual(violations, [])

    def test_isolated_engine_calculates_and_leaves_rollback_to_its_caller(self):
        script = """
import sys
from decimal import Decimal
from importlib.util import find_spec

sys.path.insert(0, sys.argv[1])
assert find_spec("modern") is None

from estimator.data.measurement import MeasurementItemCustom
from estimator.data.rates import recalculate_rates
from estimator.data.schedule import ResourceItemModel, ScheduleDatabase, ScheduleItemModel
from estimator.data.schedule_amounts import schedule_amount
from estimator.undo import Stack

assert MeasurementItemCustom(plugin="_1_NLBH").get_model()
assert schedule_amount(Decimal("1.005"), Decimal("1"), "m") == Decimal("1.01")

db = ScheduleDatabase(Stack())
db.create_new_database()
model = ScheduleItemModel("A", "Work", "m", rate=Decimal("1"))
model.resources["R"] = ResourceItemModel("R", "Material", "kg", Decimal("5"))
model.add_ana_group("Materials", [["R", Decimal("2"), ""]])
db.insert_item(model)
with db.database.atomic() as transaction:
    recalculate_rates(db)
    assert db.get_item("A").rate == Decimal("10")
    transaction.rollback()
assert db.get_item("A").rate == Decimal("1")
db.close_database()
"""
        with tempfile.TemporaryDirectory() as directory:
            shutil.copytree(ENGINE, Path(directory) / ENGINE.name, ignore=shutil.ignore_patterns("__pycache__"))
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-c", script, directory],
                cwd=directory,
                capture_output=True,
                text=True,
                timeout=30,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
