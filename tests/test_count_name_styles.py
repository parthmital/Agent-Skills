import pytest


@pytest.mark.parametrize(
    ("name", "style"),
    [
        ("orders", "word"),
        ("order-list", "kebab-case"),
        ("order_list", "snake_case"),
        ("__init__", "snake_case"),
        ("orderList", "camelCase"),
        ("OrderList", "PascalCase"),
        ("README", "UPPERCASE"),
        ("Final_Report-v2", "other"),
    ],
)
def test_name_style(count_name_styles, name, style):
    assert count_name_styles.name_style(name) == style


def test_counts_by_kind_and_skips_dot_files(count_name_styles):
    files = [".github/ci.yml", "src/order-list/a_b.py", "src/c-d.test.ts", "Makefile"]
    assert count_name_styles.count_styles(files) == {
        ".py": {"snake_case": ["src/order-list/a_b.py"]},
        ".ts": {"kebab-case": ["src/c-d.test.ts"]},
        ".yml": {"word": [".github/ci.yml"]},
        "folders": {"word": ["src"], "kebab-case": ["src/order-list"]},
        "no extension": {"PascalCase": ["Makefile"]},
    }
