"""Check compact MCP reads against the full discovery and item definitions."""

import unittest
from unittest.mock import patch

from modern.backend.mcp_operations import ToolError, execute
from modern.backend.service import Service


class CompactDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.service = Service()
        self.addCleanup(self.service.close)

    def read(self, tool, **args):
        return execute(self.service, tool, args)["data"]

    def test_compact_state_skips_catalogs_and_keeps_live_project_status(self):
        self.assertFalse(self.read("get_state", fields="compact")["project_open"])
        self.service.call("project.new", {})
        self.service.mcp.skill_libraries.select("in")
        self.service.mcp.access = "read-write"
        self.read("upsert_items", kind="schedule", items=[dict(code="A", category="Example")])
        full = self.read("get_state")
        self.assertEqual(full, self.read("get_state", fields="full"))
        with (
            patch("modern.backend.program_settings.library_catalog", side_effect=AssertionError),
            patch("modern.backend.mcp_skills.SkillCatalog.skills", side_effect=AssertionError),
        ):
            compact = self.read("get_state", fields="compact")
        expected = {
            k: full[k] for k in ("project_open", "path", "analysis_dirty", "records_dirty", "project_dirty", "counts")
        }
        self.assertEqual(compact, dict(expected, estimation_skill_library="in"))
        self.assertEqual(compact["counts"]["schedule"], 1)

    def test_template_choices_and_exact_lookup_without_a_project(self):
        full = self.read("get_measurements", section="templates")
        compact = self.read("get_measurements", section="templates", fields="compact")
        self.assertEqual(compact["expressions"], full["expressions"])
        self.assertEqual(
            compact["templates"], [{k: t[k] for k in ("code", "label", "group", "outputs")} for t in full["templates"]]
        )
        for template in full["templates"]:
            item = self.read("get_measurements", section="templates", template=template["code"])
            self.assertEqual(item["templates"], [template])
        with self.assertRaises(ToolError) as error:
            self.read("get_measurements", section="templates", template="../_1_NLBH")
        self.assertEqual(error.exception.detail["code"], "not_found")
        with self.assertRaises(ToolError) as error:
            self.read("get_measurements", template="_1_NLBH")
        self.assertEqual(error.exception.detail["field"], "template")

    def test_search_defaults_to_five_and_rate_details_are_opt_in(self):
        source = dict(source="bundled:DSREM2025.eproj", kind="schedule")
        query = dict(source, query="light point")
        first = self.read("search_items", **query)["items"]
        expanded = self.read("search_items", **query, limit=10)["items"]
        self.assertEqual(len(expanded), 10)
        self.assertEqual(first, expanded[:5])
        item = dict(source, codes=["1.10.3"])
        definition = self.read("get_items", **item, include=["parent"])["items"][0]
        self.assertEqual(definition["parent"]["code"], "1.10")
        for row in [*first, definition, definition["parent"]]:
            self.assertTrue({"analysis", "resources"}.isdisjoint(row))
        for requested, omitted in (("analysis", "resources"), ("resources", "analysis")):
            details = self.read("get_items", **item, include=[requested])["items"][0]
            self.assertTrue(details[requested])
            self.assertNotIn(omitted, details)
