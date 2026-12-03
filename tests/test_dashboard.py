import pytest

from src import dashboard


class DashboardStopped(Exception):
    pass


class FakeSidebar:
    def header(self, _label):
        pass

    def subheader(self, _label):
        pass

    def button(self, _label, **_kwargs):
        return False

    def slider(self, _label, *, value, **_kwargs):
        return value

    def checkbox(self, _label, *, value, **_kwargs):
        return value

    def selectbox(self, _label, *, options, **_kwargs):
        return options[0]


class FakeStreamlit:
    def __init__(self):
        self.sidebar = FakeSidebar()
        self.warnings = []
        self.columns_called = False

    def title(self, _text):
        pass

    def write(self, _text):
        pass

    def caption(self, _text):
        pass

    def warning(self, text):
        self.warnings.append(text)

    def stop(self):
        raise DashboardStopped

    def columns(self, _count):
        self.columns_called = True
        raise AssertionError("Metrics must not render when no collisions match")


def test_dashboard_warns_and_stops_when_no_collisions_match(monkeypatch):
    fake_streamlit = FakeStreamlit()
    received_filters = []

    monkeypatch.setattr(dashboard, "st", fake_streamlit)
    monkeypatch.setattr(
        dashboard,
        "filter_options",
        lambda: {"location": [], "pcf": [], "weather": []},
    )

    def empty_summary(filters):
        received_filters.append(filters)
        return {
            "total_collisions": 0,
            "total_fatalities": 0,
            "total_injuries": 0,
        }

    def unexpected_analytics_call(*_args, **_kwargs):
        raise AssertionError("Charts must not query data after a zero result")

    monkeypatch.setattr(dashboard, "summary_statistics", empty_summary)
    monkeypatch.setattr(dashboard, "temporal_trends", unexpected_analytics_call)
    monkeypatch.setattr(dashboard, "severity_distribution", unexpected_analytics_call)
    monkeypatch.setattr(dashboard, "dashboard_hotspots", unexpected_analytics_call)

    with pytest.raises(DashboardStopped):
        dashboard.render_dashboard()

    assert received_filters == [
        {
            "start_year": 2014,
            "end_year": 2023,
            "highway_type": [
                "State Highway",
                "Not State Highway",
                "Not Stated",
            ],
        }
    ]
    assert len(fake_streamlit.warnings) == 1
    assert "no documented collisions" in fake_streamlit.warnings[0].lower()
    assert not fake_streamlit.columns_called
