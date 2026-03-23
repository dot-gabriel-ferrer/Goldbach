"""
Shared state bus used by all agents to exchange messages and results.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Dict, List, Optional


class MessageType(Enum):
    """Typed messages exchanged on the bus."""
    TASK = auto()
    RESULT = auto()
    STATUS = auto()
    PLAN_UPDATE = auto()
    ALERT = auto()
    RESURRECTION = auto()


@dataclass
class Message:
    """A single message on the shared bus."""
    sender: str
    msg_type: MessageType
    payload: Any
    target: Optional[str] = None  # None means broadcast


class SharedState:
    """
    Thread-safe shared state for the multi-agent system.

    Agents post messages, store findings and read the global plan from this
    single object, avoiding tight coupling between agents.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._messages: List[Message] = []
        self._results: Dict[str, Any] = {}
        self._plan: List[str] = []
        self._status: Dict[str, str] = {}
        self._halt = threading.Event()

    # ------------------------------------------------------------------
    # Messaging
    # ------------------------------------------------------------------

    def post(self, message: Message) -> None:
        """Broadcast (or target) a message on the bus."""
        with self._lock:
            self._messages.append(message)

    def read_messages(
        self,
        recipient: Optional[str] = None,
        msg_type: Optional[MessageType] = None,
    ) -> List[Message]:
        """
        Return messages addressed to *recipient* (or broadcasts) optionally
        filtered by *msg_type*.  Non-destructive — messages remain on the bus.
        """
        with self._lock:
            msgs = [
                m
                for m in self._messages
                if (recipient is None or m.target is None or m.target == recipient)
                and (msg_type is None or m.msg_type == msg_type)
            ]
        return msgs

    # ------------------------------------------------------------------
    # Results store
    # ------------------------------------------------------------------

    def store_result(self, key: str, value: Any) -> None:
        with self._lock:
            self._results[key] = value

    def get_result(self, key: str, default: Any = None) -> Any:
        with self._lock:
            return self._results.get(key, default)

    def all_results(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._results)

    # ------------------------------------------------------------------
    # Plan
    # ------------------------------------------------------------------

    def set_plan(self, steps: List[str]) -> None:
        with self._lock:
            self._plan = list(steps)

    def get_plan(self) -> List[str]:
        with self._lock:
            return list(self._plan)

    def append_plan_step(self, step: str) -> None:
        with self._lock:
            self._plan.append(step)

    # ------------------------------------------------------------------
    # Agent status
    # ------------------------------------------------------------------

    def set_agent_status(self, agent_name: str, status: str) -> None:
        with self._lock:
            self._status[agent_name] = status

    def get_all_statuses(self) -> Dict[str, str]:
        with self._lock:
            return dict(self._status)

    # ------------------------------------------------------------------
    # Halt signal
    # ------------------------------------------------------------------

    def request_halt(self) -> None:
        """Signal all agents that a halt was requested."""
        self._halt.set()

    def should_halt(self) -> bool:
        return self._halt.is_set()
