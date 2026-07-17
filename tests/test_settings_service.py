import unittest

from services.settings_service import DEFAULT_INTERVAL_SECONDS, SettingsService


class _FakeSettings:
    def __init__(self, value=None) -> None:
        self.value_to_return = value
        self.saved_values: dict[str, object] = {}

    def value(self, key: str, default=None):
        if self.value_to_return is None:
            return default
        return self.value_to_return

    def setValue(self, key: str, value) -> None:  # noqa: N802
        self.saved_values[key] = value


class SettingsServiceTests(unittest.TestCase):
    def test_get_interval_seconds_returns_default_for_invalid_value(self) -> None:
        service = SettingsService()
        service._settings = _FakeSettings("not-a-number")

        self.assertEqual(service.get_interval_seconds(), DEFAULT_INTERVAL_SECONDS)

    def test_get_interval_seconds_clamps_stored_value_to_ui_range(self) -> None:
        service = SettingsService()
        service._settings = _FakeSettings(999)

        self.assertEqual(service.get_interval_seconds(), 300)

    def test_set_interval_seconds_clamps_saved_value_to_ui_range(self) -> None:
        service = SettingsService()
        fake_settings = _FakeSettings()
        service._settings = fake_settings

        service.set_interval_seconds(-10)

        self.assertEqual(fake_settings.saved_values["print/interval_seconds"], 0)
