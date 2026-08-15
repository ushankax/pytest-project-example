import json
from typing import Any

import allure
from deepdiff import DeepDiff


def assert_deep_equal(expected: object, actual: object, **options: Any) -> None:
    diff = DeepDiff(expected, actual, **options)
    if not diff:
        return

    allure.attach(
        _to_json(expected),
        name="Expected result",
        attachment_type=allure.attachment_type.JSON,
    )
    allure.attach(
        _to_json(actual),
        name="Actual result",
        attachment_type=allure.attachment_type.JSON,
    )
    allure.attach(
        _to_json(diff.to_dict()),
        name="DeepDiff",
        attachment_type=allure.attachment_type.JSON,
    )

    raise AssertionError(f"Objects differ:\n{diff.pretty()}")


def _to_json(value: object) -> str:
    try:
        return json.dumps(
            value,
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
            default=_json_default,
        )
    except (TypeError, ValueError) as error:
        return json.dumps(
            {
                "serialization_error": str(error),
                "representation": _safe_repr(value),
            },
            indent=2,
            ensure_ascii=False,
        )


def _json_default(value: object) -> object:
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=repr)
    return _safe_repr(value)


def _safe_repr(value: object) -> str:
    try:
        return repr(value)
    except Exception as error:
        return f"<{type(value).__name__}: repr failed: {error}>"
