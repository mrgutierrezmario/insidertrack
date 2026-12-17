"""GET /alerts/rules: public list, notify_email only for an admin."""

from unittest.mock import MagicMock, patch

from models.alert import AlertRule
from routers.alerts import list_rules


def _request(cookie: str | None = None):
    req = MagicMock()
    req.cookies.get.side_effect = lambda k, default=None: cookie if cookie else default
    return req


def _seed(db):
    db.add(AlertRule(name="r", alert_type="high_signal", notify_email="a@example.com"))
    db.flush()


def test_list_rules_anonymous_hides_email(db):
    _seed(db)
    with patch("routers.config._valid_admin_token", return_value=False):
        rows = list_rules(request=_request(), x_admin_token=None, limit=200, offset=0, db=db)
    assert rows and all("notify_email" not in r for r in rows)


def test_list_rules_admin_sees_email(db):
    _seed(db)
    with patch("routers.config._valid_admin_token", side_effect=lambda t: t == "good"):
        rows = list_rules(request=_request(cookie="good"), x_admin_token=None, limit=200, offset=0, db=db)
    assert any(r.get("notify_email") == "a@example.com" for r in rows)
