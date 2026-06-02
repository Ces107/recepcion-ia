"""Tests de la configuración por vertical."""

from __future__ import annotations

from recepcion_ia.config import Vertical, available_verticals, get_vertical_config


def test_all_verticals_have_config() -> None:
    for vertical in Vertical:
        config = get_vertical_config(vertical)
        assert config.vertical is vertical
        assert config.greeting_role
        assert config.reason_prompt


def test_with_business_name_overrides() -> None:
    config = get_vertical_config(Vertical.DENTAL, "Clínica Dental Sonríe")
    assert config.business_name == "Clínica Dental Sonríe"
    assert "Clínica Dental Sonríe" in config.greeting_role


def test_config_is_frozen() -> None:
    config = get_vertical_config(Vertical.FISIO)
    try:
        config.business_name = "otro"  # type: ignore[misc]
    except AttributeError:
        return
    raise AssertionError("VerticalConfig debería ser inmutable")


def test_available_verticals_non_empty() -> None:
    verticals = available_verticals()
    assert Vertical.DENTAL in verticals
    assert len(verticals) == len(list(Vertical))
