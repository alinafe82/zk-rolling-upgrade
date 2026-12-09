from unittest.mock import patch

import pytest

from zk_upgrade.health import check_health
from zk_upgrade.models import Node


@pytest.mark.parametrize("timeout", [0, 1, 2, 30])
def test_healthy_node_is_checked_immediately(timeout):
    with patch("zk_upgrade.health.sleep") as sleep:
        assert check_health(Node(name="zk-1"), timeout=timeout)
    sleep.assert_not_called()


def test_short_timeout_observes_recovery_at_deadline():
    node = Node(name="zk-1", healthy=False)
    now = [0.0]

    def recover(seconds):
        now[0] += seconds
        node.healthy = True

    with (
        patch("zk_upgrade.health.monotonic", side_effect=lambda: now[0]),
        patch("zk_upgrade.health.sleep", side_effect=recover) as sleep,
    ):
        assert check_health(node, timeout=1)
    sleep.assert_called_once_with(1)


def test_polling_respects_odd_timeout_without_oversleeping():
    now = [0.0]

    def advance(seconds):
        now[0] += seconds

    with (
        patch("zk_upgrade.health.monotonic", side_effect=lambda: now[0]),
        patch("zk_upgrade.health.sleep", side_effect=advance) as sleep,
    ):
        assert not check_health(Node(name="zk-1", healthy=False), timeout=3)
    assert now[0] == 3
    assert [call.args[0] for call in sleep.call_args_list] == [2, 1]
