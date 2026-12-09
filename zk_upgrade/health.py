from time import monotonic, sleep

from .models import Node


def check_health(node: Node, timeout: int = 30) -> bool:
    # Simulated 'mntr' health — in reality, call zk_mntr and parse response.
    deadline = monotonic() + timeout
    while not node.healthy:
        remaining = deadline - monotonic()
        if remaining <= 0:
            return False
        sleep(min(2, remaining))
    return True
