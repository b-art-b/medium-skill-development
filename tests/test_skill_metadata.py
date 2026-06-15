import os
import glob
import pytest


REQUIRED_FIELDS = ["name", "description", "version", "category", "tags"]
SKILLS_DIR = "skills"


def get_all_skills():
    return glob.glob(f"{SKILLS_DIR}/*/SKILL.md")


@pytest.mark.parametrize("skill_path", get_all_skills())
def test_skill_has_frontmatter(skill_path):
    with open(skill_path) as f:
        content = f.read()
    assert content.startswith("---"), f"{skill_path}: must start with --- frontmatter"
    parts = content.split("---")
    assert len(parts) >= 3, f"{skill_path}: must have closing --- for frontmatter"


@pytest.mark.parametrize("skill_path", get_all_skills())
def test_skill_has_required_fields(skill_path):
    with open(skill_path) as f:
        content = f.read()
    frontmatter = content.split("---")[1]
    for field in REQUIRED_FIELDS:
        assert f"{field}:" in frontmatter, \
            f"{skill_path}: missing required field '{field}'"


@pytest.mark.parametrize("skill_path", get_all_skills())
def test_skill_has_instructions(skill_path):
    with open(skill_path) as f:
        content = f.read()
    body = "---".join(content.split("---")[2:])
    assert "# Instructions" in body, \
        f"{skill_path}: must have '# Instructions' section"


@pytest.mark.parametrize("skill_path", get_all_skills())
def test_skill_has_python_script(skill_path):
    skill_dir = os.path.dirname(skill_path)
    py_files = glob.glob(f"{skill_dir}/*.py")
    assert len(py_files) > 0, \
        f"{skill_dir}: must contain at least one .py file"
