# STRATEGY PATTERN
# Think of it like a plug socket — same socket, different plugs.
# Each alert type is a different "plug" that fits the same socket.

class AlertStrategy:
    """Base strategy — all alert types must follow this structure."""
    def send(self, component_id: str, message: str):
        raise NotImplementedError

class P0AlertStrategy(AlertStrategy):
    """P0 = Critical. Used for RDBMS failures. Highest priority."""
    def send(self, component_id: str, message: str):
        print(f"🚨 P0 CRITICAL ALERT for {component_id}: {message}")
        # In production: call PagerDuty, send SMS, wake someone up

class P2AlertStrategy(AlertStrategy):
    """P2 = Warning. Used for Cache failures. Lower priority."""
    def send(self, component_id: str, message: str):
        print(f"⚠️  P2 WARNING ALERT for {component_id}: {message}")
        # In production: send Slack message, create ticket

class Alerter:
    """
    The Alerter picks the right strategy based on component type.
    You never change the Alerter — you just add new strategies.
    """
    STRATEGIES = {
        "RDBMS":  P0AlertStrategy(),
        "CACHE":  P2AlertStrategy(),
    }
    DEFAULT = P2AlertStrategy()

    def alert(self, component_id: str, signal_type: str, message: str):
        # Detect component type from its ID
        # e.g. "CACHE_CLUSTER_01" contains "CACHE"
        for key, strategy in self.STRATEGIES.items():
            if key in component_id.upper():
                strategy.send(component_id, message)
                return
        self.DEFAULT.send(component_id, message)

# Single instance used across the app
alerter = Alerter()