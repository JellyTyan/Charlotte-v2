"""Small, bounded Prometheus text registry; no user IDs, URLs or exception text.

All observations and rendering run on the bot event loop (no worker threads).
"""
from collections import defaultdict
from contextlib import contextmanager
from time import monotonic
import math

BUCKETS = (0.01, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30, 60, 120, 300, 900, 1800)


class Metrics:
    def __init__(self):
        self.counters = defaultdict(int)
        self.histograms = {}

    def inc(self, name, **labels):
        self.counters[name, tuple(sorted(labels.items()))] += 1

    def observe(self, name, seconds, **labels):
        key = name, tuple(sorted(labels.items()))
        counts, total = self.histograms.get(key, ([0] * (len(BUCKETS) + 1), 0.0))
        for i, bound in enumerate(BUCKETS):
            if seconds <= bound:
                counts[i] += 1
        counts[-1] += 1
        self.histograms[key] = counts, total + seconds

    @staticmethod
    def _line(name, labels, value):
        def escape(s):
            return str(s).replace('\\', '\\\\').replace('\n', '\\n').replace('"', '\\"')
        fields = ','.join(f'{k}="{escape(v)}"' for k, v in labels)
        return f'{name}' + ('{' + fields + '}' if fields else '') + f' {value}'

    def render(self, gauges=()):
        lines = []
        seen = set()
        for (name, labels), value in sorted(self.counters.items()):
            if name not in seen:
                lines.append(f'# TYPE {name} counter')
                seen.add(name)
            lines.append(self._line(name, labels, value))
        for (name, labels), (counts, total) in sorted(self.histograms.items()):
            if name not in seen:
                lines.append(f'# TYPE {name} histogram')
                seen.add(name)
            for bound, count in zip((*BUCKETS, '+Inf'), counts, strict=True):
                lines.append(self._line(name + '_bucket', (*labels, ('le', bound)), count))
            lines.append(self._line(name + '_count', labels, counts[-1]))
            lines.append(self._line(name + '_sum', labels, total))
        for name, labels, value in sorted(gauges):
            if not math.isfinite(value):
                continue
            if name not in seen:
                lines.append(f'# TYPE {name} gauge')
                seen.add(name)
            lines.append(self._line(name, labels, value))
        return '\n'.join(lines) + '\n'


metrics = Metrics()


@contextmanager
def timed(name, *, classify=None, **labels):
    start = monotonic()
    outcome = 'success'
    try:
        yield
    except BaseException as exc:
        outcome = classify(exc) if classify else 'error'
        raise
    finally:
        metrics.observe(name, monotonic() - start, outcome=outcome, **labels)
