import ast
import glob
import pytest


SKILLS_DIR = "skills"


def get_all_scripts():
    return glob.glob(f"{SKILLS_DIR}/*/*.py")


@pytest.mark.parametrize("script_path", get_all_scripts())
def test_script_is_valid_python(script_path):
    with open(script_path) as f:
        source = f.read()
    try:
        ast.parse(source)
    except SyntaxError as e:
        pytest.fail(f"{script_path}: syntax error at line {e.lineno}: {e.msg}")


@pytest.mark.parametrize("script_path", get_all_scripts())
def test_script_has_main_guard(script_path):
    with open(script_path) as f:
        source = f.read()
    assert 'if __name__ == "__main__"' in source, \
        f"{script_path}: must have if __name__ == '__main__' guard"
