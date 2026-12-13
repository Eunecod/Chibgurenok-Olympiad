from collections import deque
from time import monotonic


class RateLimiter:
    """Ограничитель неудачных попыток в памяти процесса (при нескольких воркерах нужен общий стор)."""

    def __init__(self, nMaxAttempts: int, nWindowSeconds: int) -> None:
        self.m_nMax: int = nMaxAttempts
        self.m_nWindow: int = nWindowSeconds
        self.m_Failures: dict[str, deque[float]] = {}

    def _Prune(self, sKey: str) -> deque[float]:
        Queue: deque[float] = self.m_Failures.get(sKey, deque())
        nLimit: float = monotonic() - self.m_nWindow
        while Queue and Queue[0] < nLimit:
            _ = Queue.popleft()
        if not Queue:
            _ = self.m_Failures.pop(sKey, None)
        return Queue

    def IsBlocked(self, sKey: str) -> bool:
        return len(self._Prune(sKey)) >= self.m_nMax

    def Fail(self, sKey: str) -> None:
        if len(self.m_Failures) > 10000:
            for sOld in list(self.m_Failures):
                _ = self._Prune(sOld)
        self.m_Failures.setdefault(sKey, deque()).append(monotonic())

    def Reset(self, sKey: str) -> None:
        _ = self.m_Failures.pop(sKey, None)
