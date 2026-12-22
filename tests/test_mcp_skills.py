"""Estimation skill library discovery, selection and public MCP resources."""

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from estimator import misc
from modern.backend import mcp_skills
from modern.backend.mcp_operations import ToolError, execute
from modern.backend.mcp_server import INSTRUCTIONS
from modern.backend.service import Service
from tests.test_mcp_server import MCPFixture

GENERIC = ("generic/civil-takeoff", "generic/electrical-takeoff")
IN = (
    "in/civil-measurement-estimation",
    "in/electrical-measurement-estimation",
    "in/estimate-basis",
    "in/external-electrical-estimation",
    "in/fire-services-estimation",
    "in/internal-plumbing-estimation",
    "in/preliminary-lighting-design",
    "in/preliminary-lightning-protection-design",
    "in/preliminary-lv-distribution-design",
    "in/preliminary-supply-planning",
    "in/roadworks-estimation",
    "in/site-water-drainage-estimation",
)
SHARED = ("shared/estimate-preparation", "shared/measurement", "shared/rate-analysis")
LINK = re.compile(r"gestimator://skills/[^\s)\]>`'\"]+")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def install(root, folder="office", identity="office", skill="rate-analysis"):
    library = root / folder
    write(library / "library.json", json.dumps(dict(schema_version=1, id=identity, name="Office library")))
    package = library / skill
    write(package / "SKILL.md", f"---\nname: {skill}\ndescription: Office estimates.\n---\n# Office workflow\n")
    return package


def addresses(catalog):
    return [skill["uri"][len(mcp_skills.SCHEME) :] for skill in catalog.skills()]


class PackagedSkills(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.libraries = mcp_skills.SkillLibraries(user=Path(root.name))

    def test_packaged_manifests_and_resources(self):
        self.assertEqual(self.libraries.status()["issues"], [])
        self.assertEqual([entry["id"] for entry in self.libraries.status()["libraries"]], ["generic", "in"])
        self.assertEqual(addresses(self.libraries.active), list(GENERIC + SHARED))
        self.libraries.select("in")
        catalog = self.libraries.active
        self.assertEqual(addresses(catalog), list(IN + SHARED))
        for resource in catalog.list_resources():
            self.assertEqual(resource["mimeType"], "text/markdown")
            self.assertTrue(20 <= len(resource["description"]) <= 400, resource["uri"])
            self.assertGreater(resource["size"], 0)
        for key in ("in/civil-measurement-estimation", "in/electrical-measurement-estimation"):
            text = catalog.read_resource(mcp_skills.SCHEME + key)["contents"][0]["text"]
            self.assertIn("## 3. Design inputs and checks", text)
            self.assertIn("Present, then apply on request", text)

        example = catalog.read_resource(
            mcp_skills.SCHEME + "in/preliminary-lighting-design/references/worked-example.md"
        )["contents"][0]["text"]
        for text in ("## Draft measurement", "## Proposed schedule item matches", "8.7.4", "1.10.3", "1.55.3"):
            self.assertIn(text, example)

    def test_every_bundled_link_resolves_and_every_reference_is_linked(self):
        self.libraries.select("in")
        catalog = self.libraries.active
        resources = {resource["uri"] for resource in catalog.list_resources()}
        linked = set()
        for uri in resources:
            for link in LINK.findall(catalog.read_resource(uri)["contents"][0]["text"]):
                self.assertIn(link, resources, f"{uri} links to {link}")
                linked.add(link)
        references = {uri for uri in resources if uri.count("/") > 4}
        self.assertGreaterEqual(len(references), 10)
        self.assertEqual(references - linked, set())

    def test_only_documents_in_the_selected_library_and_shared_are_readable(self):
        self.libraries.select("in")
        for relative in (
            GENERIC[0],
            "unknown",
            "../mcp_skills.py",
            "in/../shared/rate-analysis",
            IN[0] + "/%2e%2e/secret.md",
            IN[0] + "/SKILL.md",
            IN[0] + "/references/masonry.md?x=1",
            "a" * 400,
        ):
            with self.assertRaises(mcp_skills.ResourceNotFound):
                self.libraries.active.read_resource(mcp_skills.SCHEME + relative)


class UserLibraries(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.libraries = mcp_skills.SkillLibraries(user=self.root / "libraries")

    def test_refresh_publishes_documents_together_and_keeps_sets_independent(self):
        self.assertFalse(self.libraries.user.exists())
        self.assertEqual(self.libraries.open_directory(), str(self.libraries.user))
        package = install(self.libraries.user)
        uri = mcp_skills.SCHEME + "office/rate-analysis"
        reference = uri + "/references/rules.md"
        write(package / "references/rules.md", "---\ndescription: Office rules.\n---\n# Rules\n")
        write(package / "references/draft.MD", "---\ndescription: Draft.\n---\n")
        self.libraries.select("office")
        self.assertEqual(self.libraries.status()["active_library"], "generic")
        self.libraries.refresh()
        previous = self.libraries.active
        self.assertEqual(addresses(previous), ["office/rate-analysis", *SHARED])
        self.assertEqual(len(previous.list_resources()), 2 + len(SHARED))
        self.assertIn("# Rules", previous.read_resource(reference)["contents"][0]["text"])

        # Content and metadata change together at refresh, including for readers
        # holding the previous snapshot after the on-disk library was removed.
        (package / "references/rules.md").unlink()
        self.assertIn("# Rules", previous.read_resource(reference)["contents"][0]["text"])
        self.libraries.refresh()
        with self.assertRaises(mcp_skills.ResourceNotFound):
            self.libraries.active.read_resource(reference)
        (package / "SKILL.md").unlink()
        status = self.libraries.refresh()
        self.assertEqual((status["active_library"], status["requested_library"]), ("generic", "office"))
        self.assertIn("no readable skill packages", "\n".join(status["issues"]))
        install(self.libraries.user)
        self.assertEqual(self.libraries.refresh()["active_library"], "office")

    def test_invalid_manifests_and_duplicate_ids_are_reported(self):
        install(self.libraries.user, folder="valid")
        install(self.libraries.user, folder="z-copy")
        install(self.libraries.user, folder="overrides-in", identity="in")
        install(self.libraries.user, folder="overrides-shared", identity="shared")
        write(self.libraries.user / "bad/library.json", "{oops")
        write(self.libraries.user / "wrong-version/library.json", '{"schema_version":2}')
        write(self.libraries.user / "malformed/library.json", "[" * 10000)
        status = self.libraries.refresh()
        self.assertEqual([entry["id"] for entry in status["libraries"]], ["generic", "in", "office"])
        issues = "\n".join(status["issues"])
        for name in ("bad", "wrong-version", "malformed", "z-copy", "overrides-in", "overrides-shared"):
            self.assertIn(name + ":", issues)
        self.assertIn("Duplicate or reserved library ID", issues)
        with self.assertRaises(ValueError):
            self.libraries.select("shared")

    def test_symlinked_libraries_packages_and_files_are_skipped(self):
        package = install(self.libraries.user)
        outside = install(self.root / "outside", identity="outside")
        try:
            (self.libraries.user / "linked").symlink_to(outside.parent, target_is_directory=True)
            (package.parent / "linked-skill").symlink_to(outside, target_is_directory=True)
            (package / "leak.md").symlink_to(outside / "SKILL.md")
        except OSError:
            self.skipTest("symlinks not permitted")
        status = self.libraries.refresh()
        self.assertNotIn("outside", [library["id"] for library in status["libraries"]])
        self.assertIn("symbolic link", "\n".join(status["issues"]))
        self.libraries.select("office")
        expected = ["office/rate-analysis", *SHARED]
        self.assertEqual(addresses(self.libraries.active), expected)
        # Check every resource because a linked reference would not appear in the skill list.
        self.assertCountEqual(
            [entry["uri"] for entry in self.libraries.active.list_resources()],
            [mcp_skills.SCHEME + name for name in expected],
        )


class SkillsThroughTools(unittest.TestCase):
    """Clients that ignore server instructions and resources still meet the
    skills: get_state lists them and describe_source reads them."""

    def setUp(self):
        self.s = Service()
        self.addCleanup(self.s.close)

    def test_get_state_lists_skills_and_start_here_without_a_project(self):
        state = execute(self.s, "get_state", {})["data"]
        self.assertFalse(state["project_open"])
        self.assertEqual(list(state)[:2], ["start_here", "skills"])
        self.assertIn("measurements", state["start_here"])
        for guide in SHARED:
            self.assertIn(guide, state["start_here"])
        self.assertEqual(state["program_settings"]["estimation_skill_library"], "generic")
        self.assertEqual([s["skill"] for s in state["skills"]], [name.split("/")[1] for name in GENERIC + SHARED])
        self.assertEqual(
            state["skills"][0]["read"], "describe_source section=gestimator://skills/generic/civil-takeoff"
        )

    def test_shared_measurement_guide_covers_installed_templates(self):
        self.s.call("project.new", {})
        guide = execute(self.s, "describe_source", dict(section="skill:shared/measurement"))["data"]["text"]
        response = execute(self.s, "get_measurements", dict(section="templates"))["data"]
        for example in ("2*(1.5+6+1.5)", "pi*0.3**2/4", "sqrt(3**2+4**2)", "6/cos(radians(30))"):
            self.assertIn(example, guide)
            self.assertIn(example, response["expressions"])
        templates = response["templates"]
        self.assertTrue(templates)
        for template in templates:
            self.assertIn(f"`{template['code']}`", guide)

    def test_batch_warns_once_per_unread_skill_without_blocking_or_changing_undo(self):
        self.s.mcp.access = "read-write"
        execute(self.s, "project", dict(action="new"))
        execute(self.s, "describe_source", dict(section="skills"))
        execute(self.s, "describe_source", dict(section="skill:generic/civil-takeoff"))
        ops = [
            dict(tool="upsert_items", args=dict(kind="schedule", items=[dict(code="A", category="Work", unit="m")])),
            dict(tool="edit_measurements", args=dict(ops=[dict(action="create", template="_1_NLBH")])),
            dict(tool="edit_measurements", args=dict(ops=[dict(action="create", template="_2_LLLLL")])),
            dict(tool="edit_analysis", args=dict(code="A", ops=[])),
        ]
        result = execute(self.s, "batch", dict(ops=ops))
        self.assertEqual(
            [w["uri"] for w in result["warnings"] if w["code"] == "skill_not_read"],
            [mcp_skills.SCHEME + key for key in SHARED],
        )
        self.assertEqual(execute(self.s, "get_measurements", {})["data"]["total"], 2)
        self.assertFalse(execute(self.s, "history", dict(action="undo"))["warnings"])
        self.assertEqual(execute(self.s, "get_measurements", {})["data"]["total"], 0)
        for guide in SHARED:
            execute(self.s, "describe_source", dict(section="skill:" + guide))
        self.assertFalse(execute(self.s, "batch", dict(ops=ops))["warnings"])

    def test_describe_source_reads_skills_and_references_without_a_project(self):
        with self.assertRaises(ToolError):
            execute(self.s, "describe_source", dict(section="skill:in/civil-measurement-estimation"))
        self.s.call("mcp.enable", dict(enabled=False, estimation_skill_library="in"))
        listing = execute(self.s, "describe_source", dict(section="skills"))["data"]["skills"]
        self.assertEqual([s["skill"] for s in listing], [name.split("/")[1] for name in IN + SHARED])
        self.assertIn("references/masonry.md", [r["path"] for r in listing[0]["references"]])
        skill = execute(self.s, "describe_source", dict(section="skill:in/civil-measurement-estimation"))["data"]
        self.assertIn("name: civil-measurement-estimation", skill["text"])
        self.assertIn(
            "gestimator://skills/in/civil-measurement-estimation/references/masonry.md",
            [r["section"] for r in skill["references"]],
        )
        for section in (
            "skill:in/civil-measurement-estimation/references/masonry.md",
            "gestimator://skills/in/civil-measurement-estimation/references/masonry.md",
        ):
            data = execute(self.s, "describe_source", dict(section=section))["data"]
            self.assertIn("IS 1200 (Part 3)", data["text"])
            self.assertNotIn("references", data)
        for section in ("skill:nope", "skill:../x", "gestimator://skills/in/civil-measurement-estimation/../../x.md"):
            with self.assertRaises(ToolError) as error:
                execute(self.s, "describe_source", dict(section=section))
            self.assertEqual(error.exception.detail["code"], "not_found")
        with self.assertRaises(ToolError):
            execute(self.s, "describe_source", dict(section="overview"))  # project source still needs a project

    def test_import_checks_parent_and_reference_after_collision_handling(self):
        self.s.mcp.access = "read-write"
        execute(self.s, "project", dict(action="new"))
        args = dict(source="bundled:DSREM2025.eproj", kind="schedule", codes=["1.3.1"])
        result = execute(self.s, "import_items", dict(args, include_parents=False))
        issues = {w["code"] for w in result["warnings"]}
        self.assertIn("schedule_parent_mismatch", issues)
        self.assertNotIn("missing_source_reference", issues)

        # A skipped code retains its project data. A similar reference is not an exact match.
        row = execute(self.s, "get_items", dict(kind="schedule", codes=args["codes"]))["data"]["items"][0]
        item = dict(code=row["code"], remarks=row["remarks"] + "0")
        execute(self.s, "upsert_items", dict(kind="schedule", items=[item]))
        skipped = execute(self.s, "import_items", dict(args, on_conflict="skip"))
        warning = next(w for w in skipped["warnings"] if w["code"] == "missing_source_reference")
        self.assertEqual(warning["reference"], row["remarks"].strip())
        self.assertIn("schedule_parent_mismatch", [w["code"] for w in skipped["warnings"]])

        # Renamed imports retain original references and link to the renamed heading.
        renamed = execute(self.s, "import_items", args)
        self.assertNotEqual(renamed["data"]["code_map"]["1.3"], "1.3")
        self.assertFalse(
            {"schedule_parent_mismatch", "missing_source_reference"} & {w["code"] for w in renamed["warnings"]}
        )

    def test_import_warns_about_unread_notes_and_overview_puts_notes_first(self):
        self.s.mcp.access = "read-write"
        execute(self.s, "project", dict(action="new"))
        source = "bundled:DSREM2025.eproj"
        result = execute(self.s, "import_items", dict(source=source, kind="schedule", codes=["1.10.3"]))
        warning = next(w for w in result["warnings"] if w.get("code") == "notes_not_read")
        self.assertEqual(warning["sections"], ["overview", "category:WIRING"])
        overview = execute(self.s, "describe_source", dict(source=source))["data"]
        self.assertEqual(list(overview)[0], "metadata")
        execute(self.s, "describe_source", dict(source=source, section="category:WIRING"))
        result = execute(self.s, "import_items", dict(source=source, kind="schedule", codes=["1.55.3"]))
        self.assertFalse([w for w in result["warnings"] if w.get("code") == "notes_not_read"])

    def test_same_named_snapshots_have_independent_notes(self):
        self.s.mcp.access = "read-write"
        execute(self.s, "project", dict(action="new"))
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "DSREM2025.eproj"
            shutil.copyfile(misc.abs_path("database", copy.name), copy)
            for section in ("overview", "category:WIRING"):
                execute(self.s, "describe_source", dict(source="bundled:" + copy.name, section=section))
            result = execute(self.s, "import_items", dict(source=str(copy), kind="schedule", codes=["1.10.3"]))
            warning = next(w for w in result["warnings"] if w["code"] == "notes_not_read")
            self.assertEqual(warning["sections"], ["overview", "category:WIRING"])


class SkillResourcesOverHTTP(MCPFixture):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.user = Path(directory.name) / "skills"
        directory_patch = patch.object(mcp_skills, "user_directory", return_value=self.user)
        directory_patch.start()
        self.addCleanup(directory_patch.stop)
        super().setUp()

    def rpc(self, method, params=None):
        status, message = self.http(message=dict(jsonrpc="2.0", id=9, method=method, params=params or {}))
        self.assertEqual(status, 200)
        return message

    def test_local_sizing_examples_through_read_only_query(self):
        """Run the published examples so card edits cannot silently break the offline checks."""
        self.start()
        self.runtime.call("mcp.enable", dict(enabled=True, estimation_skill_library="in"))
        self.runtime.call("project.new")
        uri = "gestimator://skills/in/preliminary-lv-distribution-design/references/local-checks.md"
        card = self.rpc("resources/read", dict(uri=uri))["result"]["contents"][0]["text"]
        counts, conduit, feeder = re.findall(r"```sql\n(.*?)\n```", card, re.DOTALL)
        cases = [
            (counts, [2, 3, 2], [["office", 6, 12]]),
            (conduit, [3], [["A-P", 25, 5]]),
            (conduit, [8], [["A-P", 32, 8]]),
            (conduit, [9], []),
            (feeder, [90, 100, 130, 0.93], [["annex", 70, 120.9], ["annex", 95, 143.22], ["annex", 120, 161.82]]),
            (feeder, [90, 100, 130, None], []),
        ]
        for sql, params, expected in cases:
            with self.subTest(params=params):
                result = self.tool("query", dict(sql=sql, params=params))
                self.assertEqual(result["structuredContent"]["data"]["rows"], expected)

    def test_listing_and_reading_without_a_project_in_read_only_mode(self):
        self.start()
        self.assertEqual(self.runtime.call("mcp.status")["access"], "read")
        self.assertFalse(self.tool("get_state")["structuredContent"]["data"]["project_open"])
        initialized = self.rpc(
            "initialize", dict(protocolVersion="2025-11-25", capabilities={}, clientInfo=dict(name="test", version="1"))
        )["result"]
        self.assertEqual(initialized["capabilities"]["resources"], dict(listChanged=False))
        self.assertIn("gestimator://skills/", initialized["instructions"])
        instructions = initialized["instructions"]
        self.assertLess(instructions.index("contractual requirements"), instructions.index("library-specific guidance"))
        self.assertLess(instructions.index("library-specific guidance"), instructions.index("shared defaults"))
        self.assertIn("Flag conflicts", instructions)
        for guide in SHARED:
            self.assertIn(guide, initialized["instructions"])
        self.assertLess(len(INSTRUCTIONS.split()), 230)

        def resources():
            return self.rpc("resources/list")["result"]["resources"]

        self.assertIn(mcp_skills.SCHEME + GENERIC[0], [resource["uri"] for resource in resources()])
        with self.assertRaises(ValueError):
            self.runtime.call("mcp.enable", dict(enabled=True, estimation_skill_library="../invalid"))
        self.assertIn(mcp_skills.SCHEME + GENERIC[0], [resource["uri"] for resource in resources()])
        self.runtime.call("mcp.enable", dict(enabled=True, estimation_skill_library="in"))
        self.assertEqual(
            self.tool("get_state")["structuredContent"]["data"]["program_settings"]["estimation_skill_library"], "in"
        )
        self.assertEqual(
            self.rpc("resources/read", dict(uri="gestimator://skills/generic/civil-takeoff"))["error"]["code"], -32002
        )
        self.assertIn(mcp_skills.SCHEME + IN[0], [resource["uri"] for resource in resources()])
        self.assertEqual(self.rpc("resources/templates/list")["result"], dict(resourceTemplates=[]))
        for name in IN + SHARED:
            contents = self.rpc("resources/read", dict(uri="gestimator://skills/" + name))["result"]["contents"]
            self.assertEqual(contents[0]["uri"], "gestimator://skills/" + name)
            self.assertEqual(contents[0]["mimeType"], "text/markdown")
            self.assertIn(f"name: {name.split('/')[1]}", contents[0]["text"])
        reference = "gestimator://skills/in/civil-measurement-estimation/references/masonry.md"
        self.assertIn(
            "IS 1200 (Part 3)", self.rpc("resources/read", dict(uri=reference))["result"]["contents"][0]["text"]
        )
        self.assertEqual(self.runtime.call("mcp.status")["last_activity"], "Resource: " + reference)
        self.assertFalse(self.tool("get_state")["structuredContent"]["data"]["project_open"])

    def start_clients(self):
        """Start a writable project with two independent MCP sessions."""
        self.runtime.call("mcp.configure", dict(access="read-write"))
        self.start()
        self.runtime.call("project.new")

        def initialize():
            self.rpc("initialize")
            return self.response_headers["Mcp-Session-Id"]

        first, second = initialize(), initialize()
        self.assertTrue(first and second)
        self.assertNotEqual(first, second)
        return first, second

    def request(self, session, method, **params):
        """Return the RPC result for one client without sharing headers across requests."""
        status, response = self.http(
            message=dict(jsonrpc="2.0", id=8, method=method, params=params), headers={"Mcp-Session-Id": session}
        )
        self.assertEqual(status, 200)
        return response["result"]

    def test_database_notes_are_independent_by_client_and_section(self):
        first, second = self.start_clients()
        source = "bundled:DSREM2025.eproj"

        def call(session, name, **kwargs):
            reply = self.request(session, "tools/call", name=name, arguments=dict(source=source, **kwargs))
            self.assertFalse(reply["isError"], reply)
            return reply["structuredContent"]

        def missing(session):
            result = call(session, "import_items", kind="schedule", codes=["1.10.3"], on_conflict="skip")
            return [w["sections"] for w in result["warnings"] if w["code"] == "notes_not_read"]

        call(first, "describe_source", section="overview")
        call(second, "describe_source", section="category:WIRING")
        self.assertEqual(missing(first), [["category:WIRING"]])
        self.assertEqual(missing(second), [["overview"]])
        call(first, "describe_source", section="category:WIRING")
        self.runtime.call("mcp.refresh_skill_libraries")
        self.assertEqual(missing(first), [])
        self.assertEqual(missing(second), [["overview"]])
        call("", "describe_source", section="overview")
        self.assertEqual(missing(""), [["overview", "category:WIRING"]])

    def test_reads_are_per_client_and_expire_when_the_snapshot_changes(self):
        def reminders(session):
            reply = self.request(
                session,
                "tools/call",
                name="edit_measurements",
                arguments=dict(ops=[dict(action="create", template="_1_NLBH")]),
            )
            self.assertFalse(reply["isError"])
            self.assertEqual(json.loads(reply["content"][0]["text"]), reply["structuredContent"])
            return [w["uri"] for w in reply["structuredContent"]["warnings"] if w["code"] == "skill_not_read"]

        first, second = self.start_clients()
        uri = mcp_skills.SCHEME + "shared/measurement"
        self.request(first, "resources/read", uri=uri)
        self.assertEqual(reminders(first), [])
        self.assertEqual(reminders(second), [uri])
        self.request(second, "tools/call", name="describe_source", arguments=dict(section=uri))
        self.assertEqual(reminders(second), [])
        self.assertEqual(reminders(""), [uri])
        self.runtime.call("mcp.refresh_skill_libraries")
        self.assertEqual(reminders(first), [uri])
        self.assertEqual(reminders(second), [uri])

    def test_live_refresh_serves_user_library_in_both_discovery_paths(self):
        self.start()
        self.runtime.call("mcp.enable", dict(enabled=True, estimation_skill_library="office"))
        package = install(self.user)
        self.assertEqual(
            self.tool("describe_source", {"section": "skills"})["structuredContent"]["data"]["library"], "generic"
        )
        self.assertEqual(self.runtime.call("mcp.refresh_skill_libraries")["active_library"], "office")
        uri = mcp_skills.SCHEME + "office/rate-analysis"
        resources = self.rpc("resources/list")["result"]["resources"]
        self.assertEqual(
            [resource["uri"] for resource in resources], [uri, *(mcp_skills.SCHEME + key for key in SHARED)]
        )
        from_tool = self.tool("describe_source", {"section": uri})["structuredContent"]["data"]
        from_resource = self.rpc("resources/read", {"uri": uri})["result"]["contents"][0]
        self.assertEqual(from_tool["text"], from_resource["text"])
        self.assertIn("Office workflow", from_resource["text"])
        (package / "SKILL.md").unlink()
        self.assertEqual(self.runtime.call("mcp.refresh_skill_libraries")["active_library"], "generic")
        self.assertEqual(self.rpc("resources/read", {"uri": uri})["error"]["code"], -32002)
        self.assertTrue(self.runtime.call("mcp.status")["running"])

    def test_invalid_reads_return_protocol_errors(self):
        self.start()
        missing = self.rpc("resources/read", dict(uri="gestimator://skills/../../etc/passwd"))["error"]
        self.assertEqual((missing["code"], missing["data"]["uri"]), (-32002, "gestimator://skills/../../etc/passwd"))
        self.assertEqual(self.rpc("resources/read", dict(uri="gestimator://skills/nope"))["error"]["code"], -32002)
        self.assertEqual(self.rpc("resources/read", {})["error"]["code"], -32602)
        self.assertEqual(self.rpc("resources/read", dict(uri=["x"]))["error"]["code"], -32602)
        self.assertEqual(
            self.http(
                message=dict(jsonrpc="2.0", id=1, method="resources/list"), headers={"Authorization": "Bearer wrong"}
            )[0],
            401,
        )


if __name__ == "__main__":
    unittest.main()
