"""
Abstract base class for all Goldbach agents.
"""

from __future__ import annotations

import abc
import logging
from typing import Any

from goldbach.shared_state import Message, MessageType, SharedState

logger = logging.getLogger(__name__)


class BaseAgent(abc.ABC):
    """
    Every specialised agent inherits from this class.

    Subclasses must implement:
      * ``name``  — unique string identifier
      * ``run``   — the agent's main work method

    Agents communicate exclusively through the :class:`SharedState` bus.
    """

    def __init__(self, state: SharedState) -> None:
        self.state = state
        self._log = logging.getLogger(self.__class__.__name__)

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Unique agent name."""

    @abc.abstractmethod
    def run(self) -> Any:
        """Execute the agent's main task and return a result summary."""

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def post(self, msg_type: MessageType, payload: Any, target: str | None = None) -> None:
        """Post a message to the shared bus."""
        msg = Message(sender=self.name, msg_type=msg_type, payload=payload, target=target)
        self.state.post(msg)
        self._log.debug("Posted %s: %s", msg_type.name, payload)

    def store(self, key: str, value: Any) -> None:
        """Store a named result in shared state."""
        self.state.store_result(key, value)

    def fetch(self, key: str, default: Any = None) -> Any:
        """Read a result from shared state."""
        return self.state.get_result(key, default)

    def set_status(self, status: str) -> None:
        self.state.set_agent_status(self.name, status)
        self._log.info("[%s] %s", self.name, status)
