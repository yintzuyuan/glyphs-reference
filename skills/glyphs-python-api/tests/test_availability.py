"""Tests for Glyphs 3 / Glyphs 4 availability marking.

The bundled SDK documents the Glyphs 4 API. These tests pin down the guarantee
that a Glyphs 3 user is never offered a Glyphs 4-only symbol unmarked.
"""

import json
import subprocess
import sys

import _availability
import _parse_rst
import read_class
import search_api

from conftest import SCRIPTS_DIR


class TestBaseline:
    def test_baseline_is_bundled(self):
        baseline = _availability.load_baseline()
        assert baseline is not None
        assert baseline["source"]["branch"] == "Glyphs3"
        assert "GSFont" in baseline["classes"]
        assert "masters" in baseline["classes"]["GSFont"]

    def test_missing_baseline_reports_unknown(self, monkeypatch, tmp_path):
        monkeypatch.setattr(_availability, "BASELINE_PATH", tmp_path / "missing.json")
        _availability.load_baseline.cache_clear()
        try:
            assert _availability.member_availability("GSFont", "masters") == "unknown"
            # Unknown must not be filtered out: better to show than to hide silently
            assert _availability.allowed("unknown", 3)
        finally:
            _availability.load_baseline.cache_clear()

    def test_allowed(self):
        assert _availability.allowed("glyphs4-only", 4)
        assert _availability.allowed("glyphs4-only", None)
        assert not _availability.allowed("glyphs4-only", 3)
        assert _availability.allowed("glyphs3+4", 3)


class TestDocSource:
    def test_docs_are_built_from_wrapper_source(self, sphinx_rst_path):
        assert _parse_rst.doc_source(sphinx_rst_path) == "wrapper-source"

    def test_falls_back_to_plain_rst(self, tmp_path):
        rst = tmp_path / "index.rst"
        rst.write_text(".. class:: Demo()\n\n\t.. attribute:: value\n\n\t\t:type: int\n")
        assert _parse_rst.doc_source(rst) == "index.rst"
        classes = _parse_rst.parse_classes(rst)
        assert [c["name"] for c in classes] == ["Demo"]

    def test_version_directives_are_kept(self, tmp_path):
        rst = tmp_path / "index.rst"
        rst.write_text(
            ".. class:: Demo()\n\n"
            "\t.. attribute:: fresh\n\n\t\tNew thing.\n\n\t\t:type: int\n\t\t.. versionadded:: 4.1\n\n"
            "\t.. function:: old()\n\n\t\tOld thing.\n\n\t\t.. deprecated:: 3.2\n"
        )
        cls = _parse_rst.parse_classes(rst)[0]
        assert cls["properties"][0]["version_added"] == "4.1"
        assert "versionadded" not in cls["properties"][0]["description"]
        assert cls["methods"][0]["deprecated"] == "3.2"


class TestGlyphs4OnlyMarking:
    """Uses GSFontMaster.gridMainHorizontal, added in Glyphs 4.1."""

    def test_member_is_marked(self, sphinx_rst_path, env_sdk_path):
        member = read_class.read_member("GSFontMaster", "gridMainHorizontal", sphinx_rst_path)
        if member is None:
            import pytest
            pytest.skip("SDK checkout predates Glyphs 4")
        assert member["availability"] == "glyphs4-only"

    def test_member_refused_for_glyphs_3(self, sphinx_rst_path, env_sdk_path):
        member = read_class.read_member(
            "GSFontMaster", "gridMainHorizontal", sphinx_rst_path, glyphs_version=3
        )
        if member is None:
            import pytest
            pytest.skip("SDK checkout predates Glyphs 4")
        assert "error" in member
        assert "Glyphs 4-only" in member["error"]

    def test_summary_for_glyphs_3_has_no_glyphs4_members(self, sphinx_rst_path, env_sdk_path):
        full = read_class.read_class_summary("GSFontMaster", sphinx_rst_path)
        g3 = read_class.read_class_summary("GSFontMaster", sphinx_rst_path, glyphs_version=3)
        for name in full.get("glyphs4_only_members", []):
            assert name not in g3["properties"] + g3["methods"]
        assert "glyphs4_only_members" not in g3

    def test_every_member_shown_to_glyphs_3_exists_in_glyphs_3(self, sphinx_rst_path, env_sdk_path):
        baseline = _availability.load_baseline()["classes"]
        for entry in search_api.list_classes(sphinx_rst_path, glyphs_version=3):
            assert entry["name"] in baseline
            info = read_class.read_class_info(entry["name"], sphinx_rst_path, glyphs_version=3)
            for member in info["properties"] + info["methods"]:
                assert member["name"] in baseline[entry["name"]], (entry["name"], member["name"])

    def test_search_marks_and_filters(self, sphinx_rst_path, init_py_path, env_sdk_path):
        hits = search_api.search("gridMain", sphinx_rst_path, init_py_path)
        assert all("availability" in h for h in hits)
        g3_hits = search_api.search("gridMain", sphinx_rst_path, init_py_path, glyphs_version=3)
        assert all(h["availability"] != "glyphs4-only" for h in g3_hits)

    def test_stable_member_available_everywhere(self, sphinx_rst_path, env_sdk_path):
        member = read_class.read_member("GSFont", "masters", sphinx_rst_path, glyphs_version=3)
        assert member["availability"] == "glyphs3+4"

    def test_glyphs3_only_member_is_reported(self, sphinx_rst_path, env_sdk_path):
        summary = read_class.read_class_summary("GSNode", sphinx_rst_path)
        if "glyphs3_only_members" not in summary:
            import pytest
            pytest.skip("No Glyphs 3-only members on GSNode in this SDK checkout")
        name = summary["glyphs3_only_members"][0]
        member = read_class.read_member("GSNode", name, sphinx_rst_path)
        assert member["availability"] == "glyphs3-only"


class TestUndocumentedOwner:
    def test_notification_members_do_not_leak_into_gsapplication(self, sphinx_rst_path, env_sdk_path):
        classes = {c["name"]: c for c in _parse_rst.parse_classes(sphinx_rst_path)}
        if "GSUserNotification" not in classes:
            import pytest
            pytest.skip("SDK checkout has no GSUserNotification")
        app_members = {m["name"] for m in classes["GSApplication"]["properties"]}
        assert "actionButtonTitle" not in app_members
        assert "actionButtonTitle" in {
            m["name"] for m in classes["GSUserNotification"]["properties"]
        }


class TestCLI:
    def _run(self, script, *args, env_sdk_path):
        import os

        env = dict(os.environ, GLYPHS_SDK_PATH=str(env_sdk_path))
        return subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / script), *args],
            capture_output=True, text=True, env=env,
        )

    def test_glyphs3_diff(self, env_sdk_path):
        result = self._run("search_api.py", "--glyphs3-diff", env_sdk_path=env_sdk_path)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert set(data) >= {"baseline", "classes", "members", "functions", "constants"}

    def test_glyphs_version_flag_exits_nonzero_for_glyphs4_only(self, env_sdk_path):
        result = self._run(
            "read_class.py", "GSFontMaster", "--member", "gridMainHorizontal",
            "--glyphs-version", "3", env_sdk_path=env_sdk_path,
        )
        data = json.loads(result.stdout)
        if "Member not found" in data.get("error", ""):
            import pytest
            pytest.skip("SDK checkout predates Glyphs 4")
        assert result.returncode == 1
        assert data["availability"] == "glyphs4-only"
