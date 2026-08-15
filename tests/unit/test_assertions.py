import pytest

from test_framework import assertions
from test_framework.assertions import assert_deep_equal


def test_equal_objects_do_not_create_attachments(monkeypatch) -> None:
    attachments = []
    monkeypatch.setattr(assertions.allure, "attach", lambda *args, **kwargs: attachments.append((args, kwargs)))

    assert_deep_equal({"status": "UP"}, {"status": "UP"})

    assert attachments == []


def test_different_objects_are_attached_to_allure(monkeypatch) -> None:
    attachments = []

    def save_attachment(body, *, name, attachment_type) -> None:
        attachments.append({"body": body, "name": name, "attachment_type": attachment_type})

    monkeypatch.setattr(assertions.allure, "attach", save_attachment)

    with pytest.raises(AssertionError, match="Objects differ"):
        assert_deep_equal(
            {"status": "UP", "items": {"one", "two"}},
            {"status": "DOWN", "items": {"one"}},
        )

    assert [attachment["name"] for attachment in attachments] == [
        "Expected result",
        "Actual result",
        "DeepDiff",
    ]
    assert '"UP"' in attachments[0]["body"]
    assert '"DOWN"' in attachments[1]["body"]
    assert "values_changed" in attachments[2]["body"]


def test_serialization_error_does_not_hide_comparison_error(monkeypatch) -> None:
    attachments = []
    monkeypatch.setattr(
        assertions.allure,
        "attach",
        lambda body, **kwargs: attachments.append(body),
    )

    with pytest.raises(AssertionError, match="Objects differ"):
        assert_deep_equal(
            {1: "one", "status": "UP"},
            {1: "one", "status": "DOWN"},
        )

    assert len(attachments) == 3
    assert "serialization_error" in attachments[0]
    assert "serialization_error" in attachments[1]
    assert "values_changed" in attachments[2]
