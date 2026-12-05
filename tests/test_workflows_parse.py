"""Every workflow file must be valid YAML. In derek/diplo a colon followed by a space inside an unquoted step name
made release-please.yml invalid from 5 Dec 2026 14:06Z: GitHub would not start it, so no release pull request
opened for hours and nothing said why."""
import pathlib

import pytest

yaml = pytest.importorskip("yaml")

FILES = sorted((pathlib.Path(__file__).resolve().parents[1] / ".github" / "workflows").glob("*.y*ml"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_workflow_is_valid_yaml(path):
    doc = yaml.safe_load(path.read_text())
    assert isinstance(doc, dict) and "jobs" in doc
