from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from threading import RLock

from backend.app.memory.brain_memory_store import brain_memory_store


@dataclass(slots=True)
class ProviderPerformanceProfile:
    """
    Persistent performance profile for one provider + task type.
    """

    provider: str
    task_type: str

    model: str = ""

    requests: int = 0
    successes: int = 0
    failures: int = 0

    avg_latency: float = 0.0

    avg_quality: float = 0.0
    avg_factuality: float = 0.0
    avg_completeness: float = 0.0
    avg_consistency: float = 0.0

    success_rate: float = 0.0


class ProviderPerformanceMemory:
    """
    Persistent performance memory for AI providers.

    One profile is maintained for each provider + task type.

    Reliability:
        requests / successes / failures / success_rate

    Quality:
        avg_quality / avg_factuality /
        avg_completeness / avg_consistency

    Failed requests affect reliability, but do not
    overwrite quality metrics with zero values.
    """

    KEY_PREFIX = "provider_performance"

    def __init__(self):
        self._lock = RLock()

    def _key(
        self,
        provider: str,
        task_type: str,
    ) -> str:

        return (
            f"{self.KEY_PREFIX}:"
            f"{provider}:"
            f"{task_type}"
        )

    def _load(
        self,
        provider: str,
        task_type: str,
    ) -> ProviderPerformanceProfile:

        key = self._key(
            provider,
            task_type,
        )

        records = brain_memory_store.search(
            query=key,
            memory_type="provider_performance",
            limit=10,
        )

        record = next(
            (
                item
                for item in records
                if item.title == key
            ),
            None,
        )

        if record is None:

            return ProviderPerformanceProfile(
                provider=provider,
                task_type=task_type,
            )

        raw = record.content

        try:

            data = json.loads(raw)

            return ProviderPerformanceProfile(
                provider=data.get(
                    "provider",
                    provider,
                ),
                task_type=data.get(
                    "task_type",
                    task_type,
                ),
                model=data.get(
                    "model",
                    "",
                ),
                requests=int(
                    data.get(
                        "requests",
                        0,
                    )
                ),
                successes=int(
                    data.get(
                        "successes",
                        0,
                    )
                ),
                failures=int(
                    data.get(
                        "failures",
                        0,
                    )
                ),
                avg_latency=float(
                    data.get(
                        "avg_latency",
                        0.0,
                    )
                ),
                avg_quality=float(
                    data.get(
                        "avg_quality",
                        0.0,
                    )
                ),
                avg_factuality=float(
                    data.get(
                        "avg_factuality",
                        0.0,
                    )
                ),
                avg_completeness=float(
                    data.get(
                        "avg_completeness",
                        0.0,
                    )
                ),
                avg_consistency=float(
                    data.get(
                        "avg_consistency",
                        0.0,
                    )
                ),
                success_rate=float(
                    data.get(
                        "success_rate",
                        0.0,
                    )
                ),
            )

        except (
            TypeError,
            ValueError,
            json.JSONDecodeError,
        ):

            return ProviderPerformanceProfile(
                provider=provider,
                task_type=task_type,
            )

    def _save(
        self,
        profile: ProviderPerformanceProfile,
    ) -> None:

        key = self._key(
            profile.provider,
            profile.task_type,
        )

        serialized = json.dumps(
            asdict(profile),
            ensure_ascii=False,
        )

        records = brain_memory_store.search(
            query=key,
            memory_type="provider_performance",
            limit=10,
        )

        record = next(
            (
                item
                for item in records
                if item.title == key
            ),
            None,
        )

        if record is None:

            brain_memory_store.save(
                memory_type="provider_performance",
                title=key,
                content=serialized,
                source="provider_performance_memory",
                source_type="system",
                confidence=1.0,
                importance=0.8,
            )

        else:

            brain_memory_store.update(
                record.id,
                content=serialized,
                confidence=1.0,
                importance=0.8,
                source="provider_performance_memory",
                source_type="system",
            )

    @staticmethod
    def _average(
        old_average: float,
        count: int,
        value: float,
    ) -> float:

        if count <= 0:
            return value

        return (
            (
                old_average * count
            )
            + value
        ) / (count + 1)

    @staticmethod
    def _clamp(
        value: float,
    ) -> float:

        return max(
            0.0,
            min(
                1.0,
                float(value),
            ),
        )

    def record(
        self,
        provider: str,
        task_type: str,
        model: str,
        success: bool,
        latency: float,
        quality: float = 0.0,
        factuality: float = 0.0,
        completeness: float = 0.0,
        consistency: float = 0.0,
    ) -> ProviderPerformanceProfile:

        with self._lock:

            profile = self._load(
                provider,
                task_type,
            )

            old_requests = profile.requests

            profile.requests += 1

            if success:

                profile.successes += 1

                # ---------------------------------
                # Quality is updated ONLY for
                # successful provider responses.
                # ---------------------------------

                profile.avg_quality = (
                    self._average(
                        profile.avg_quality,
                        profile.successes - 1,
                        self._clamp(
                            quality,
                        ),
                    )
                )

                profile.avg_factuality = (
                    self._average(
                        profile.avg_factuality,
                        profile.successes - 1,
                        self._clamp(
                            factuality,
                        ),
                    )
                )

                profile.avg_completeness = (
                    self._average(
                        profile.avg_completeness,
                        profile.successes - 1,
                        self._clamp(
                            completeness,
                        ),
                    )
                )

                profile.avg_consistency = (
                    self._average(
                        profile.avg_consistency,
                        profile.successes - 1,
                        self._clamp(
                            consistency,
                        ),
                    )
                )

            else:

                profile.failures += 1

            # ---------------------------------
            # Latency belongs to every request.
            # A failed request still consumed
            # time/resources.
            # ---------------------------------

            profile.avg_latency = (
                self._average(
                    profile.avg_latency,
                    old_requests,
                    max(
                        0.0,
                        float(latency),
                    ),
                )
            )

            # ---------------------------------
            # Reliability
            # ---------------------------------

            profile.success_rate = (
                profile.successes
                / profile.requests
            )

            if model:

                profile.model = model

            self._save(
                profile,
            )

            return profile

    def get(
        self,
        provider: str,
        task_type: str,
    ) -> ProviderPerformanceProfile:

        with self._lock:

            return self._load(
                provider,
                task_type,
            )

    def score(
        self,
        provider: str,
        task_type: str,
    ) -> float:

        profile = self.get(
            provider,
            task_type,
        )

        if profile.requests == 0:

            # Neutral prior.
            # Unknown providers remain eligible.
            return 0.50

        latency_score = self._latency_score(
            profile.avg_latency,
        )

        quality_score = (
            profile.avg_quality
        )

        reliability_score = (
            profile.success_rate
        )

        score = (
            quality_score * 0.50
            + reliability_score * 0.25
            + latency_score * 0.25
        )

        return round(
            self._clamp(score),
            3,
        )

    @staticmethod
    def _latency_score(
        latency: float,
    ) -> float:

        if latency <= 0.0:
            return 0.5

        return max(
            0.0,
            min(
                1.0,
                1.0 - (
                    latency / 30.0
                ),
            ),
        )


provider_performance_memory = (
    ProviderPerformanceMemory()
)


