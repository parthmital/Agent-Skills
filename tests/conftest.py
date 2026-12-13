"""Load the skills' helper scripts as modules: they live in skill folders, not in a package."""

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Skill folders are linked into agent harnesses. Keep __pycache__ out of them.
sys.dont_write_bytecode = True


def load_script(relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def notebook_doctor():
    return load_script("kaggle-jupyter-notebooks/scripts/notebook_doctor.py")


@pytest.fixture(scope="session")
def check_paper():
    return load_script("latex-research-papers/scripts/check_paper.py")


@pytest.fixture(scope="session")
def check_title_case():
    return load_script("frontend-design/scripts/check_title_case.py")


@pytest.fixture(scope="session")
def check_repo():
    return load_script("scripts/check_repo.py")


@pytest.fixture(scope="session")
def check_all():
    return load_script("scripts/check_all.py")


@pytest.fixture(scope="session")
def check_commit_message():
    return load_script("git-commit-and-push/scripts/check_commit_message.py")


@pytest.fixture(scope="session")
def check_docs():
    return load_script("project-docs/scripts/check_docs.py")


@pytest.fixture(scope="session")
def count_name_styles():
    return load_script("naming-conventions/scripts/count_name_styles.py")


@pytest.fixture(scope="session")
def check_career_text():
    return load_script("resume-and-linkedin/scripts/check_career_text.py")
