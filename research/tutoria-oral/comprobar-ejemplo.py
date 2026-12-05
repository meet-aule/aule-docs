"""Comprueba el anexo del protocolo usando únicamente escolares ficticios."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from random import Random
from statistics import mean
from typing import NamedTuple


class Attempt(NamedTuple):
    dialogue: F | None
    task: F | None
    outcome: int | None
    abstained: bool = False
    stratum: str = "comparación"


# Cada entrada es una oportunidad reservada. El orden conserva el ordinal.
half = F(1, 2)
students = {
    "A": [Attempt(F("0.80"), half, 1), Attempt(F("0.70"), half, 0)],
    "B": [Attempt(F("0.60"), half, 1)],
    "C": [Attempt(F("0.75"), half, None)],          # Pidió ayuda antes de elegir.
    "D": [Attempt(None, half, 1, abstained=True)],  # Abstención prevista.
    "E": [Attempt(None, None, None)],               # Salió durante la práctica.
}


def paired(row):
    return None not in (row.dialogue, row.task, row.outcome)


def mean_or_none(values):
    return mean(values) if values else None


def errors(attempts):
    return [((r.dialogue - r.outcome) ** 2, (r.task - r.outcome) ** 2)
            for r in attempts if paired(r)]


def backup_difference(row):
    if row.task is None or row.outcome is None:
        return None
    if row.abstained:
        return F(0)
    if row.dialogue is None:
        return None  # Fallo técnico u otro pronóstico ausente.
    return (row.dialogue - row.outcome) ** 2 - (row.task - row.outcome) ** 2


def peer_probability(sample, excluded, stratum):
    outcomes = [row.outcome for student in sample if student != excluded
                for row in students[student]
                if row.stratum == stratum and row.outcome is not None]
    return F(sum(outcomes) + 1, len(outcomes) + 2), len(outcomes)


@lru_cache(maxsize=None)
def cluster_estimates(sample):
    differences = []
    pair_count = 0
    reserved = 0
    for student in sample:
        attempts = students[student]
        pairs = errors(attempts)
        if pairs:
            differences.append(mean(d - t for d, t in pairs))
        pair_count += len(pairs)
        reserved += len(attempts)
    return mean_or_none(differences), F(pair_count, reserved) if reserved else None


def percentile(ordered, proportion):
    position = proportion * (len(ordered) - 1)
    i, rest = divmod(position.numerator, position.denominator)
    if not rest:
        return ordered[i]
    return ordered[i] + (position - i) * (ordered[i + 1] - ordered[i])


def interval(values, contributors):
    ordered = sorted(v for v in values if v is not None)
    if contributors < 10 or not ordered or 20 * len(ordered) < 19 * len(values):
        return None
    if ordered[0] == ordered[-1]:
        return None
    return percentile(ordered, F(1, 40)), percentile(ordered, F(39, 40))


def band(p):
    if p < F("0.40"):
        return 0
    if p < F("0.70"):
        return 1
    return 2


if __name__ == "__main__":
    people = tuple(sorted(students))
    pairs = {s: errors(rows) for s, rows in students.items() if errors(rows)}
    briers = [mean(mean(p[i] for p in group) for group in pairs.values())
              for i in range(2)]
    delta, coverage = cluster_estimates(people)
    assert briers == [F("0.2125"), F("0.25")]
    assert (delta, coverage) == (F("-0.0375"), half)
    assert mean(d - t for group in pairs.values() for d, t in group) == F("-0.02")
    first_rows = [rows[0] for rows in students.values()]
    assert F(sum(map(paired, first_rows)), len(first_rows)) == F(2, 5)

    backup = defaultdict(list)
    bands = defaultdict(list)
    peer_by_student = []
    for student, attempts in students.items():
        peers = []
        for row in attempts:
            diff = backup_difference(row)
            if diff is not None:
                backup[student].append(diff)
            if paired(row):
                bands[band(row.dialogue)].append((student, row.dialogue, row.outcome))
                p, _ = peer_probability(people, student, row.stratum)
                peers.append((p - row.outcome) ** 2)
        if peers:
            peer_by_student.append(mean(peers))
    assert mean(mean(vs) for vs in backup.values()) == F("-0.025")
    assert sum(map(len, backup.values())) == 4
    assert backup_difference(Attempt(None, half, 1)) is None
    assert mean(peer_by_student) == F("0.23625")
    assert peer_probability(("A", "A", "B", "B"), "A", "comparación") == (F(3, 4), 2)
    assert peer_probability(("A", "A"), "A", "comparación") == (half, 0)
    assert peer_probability(people, "A", "conteo") == (half, 0)
    assert [band(F(x)) for x in ("0", "0.399", "0.40", "0.699", "0.70", "1")] == [0, 0, 1, 1, 2, 2]
    assert [len(bands[i]) for i in range(3)] == [0, 1, 2]

    rng = Random(451)
    simulations = [cluster_estimates(tuple(sorted(rng.choices(people, k=len(people)))))
                   for _ in range(5000)]
    # El anexo es lo bastante pequeño para enumerar independientemente el universo.
    exact = Counter(cluster_estimates(tuple(sorted(draw))) for draw in product(people, repeat=5))
    assert sum(exact.values()) == 5**5
    assert sum(n for (value, _), n in exact.items() if value is None) == 3**5
    assert all(pair in exact for pair in simulations)
    assert cluster_estimates(()) == (None, None)
    assert cluster_estimates(("C", "D", "E")) == (None, F(0))
    assert interval([None, None], 2) is None
    assert interval([F(0), F(0)], 2) is None
    assert interval([F(0), F(1)], 1) is None
    assert interval([F(0), F(1)], 9) is None
    assert interval([F(0), F(1)], 10) == (F(1, 40), F(39, 40))
    assert interval([F(0)] * 18 + [F(1), None], 10) is not None
    assert interval([F(0)] * 17 + [F(1), None, None], 10) is None
    assert interval([F(0)] * 20, 10) is None
    leave_one_out = {s: cluster_estimates(tuple(t for t in people if t != s))[0] for s in people}
    assert leave_one_out == {"A": F("-0.09"), "B": F("0.015"),
                             "C": delta, "D": delta, "E": delta}

    deltas, coverages = zip(*simulations)
    print("Sesiones ficticias. Brier con diálogo y con ficha:", *(float(b) for b in briers))
    print("Diferencia por escolar:", float(delta), "| Cobertura:", coverage)
    print("Diferencia con respaldo: -0.025 | Brier de la referencia de pares:", float(mean(peer_by_student)))
    print("Cobertura de primera sesión: 2/5 | Pares por banda:", [len(bands[i]) for i in range(3)])
    print("Réplicas aleatorias sin pares:", deltas.count(None), "de", len(deltas))
    print("Remuestreos ordenados sin pares:", 3**5, "de", sum(exact.values()))
    print("Intervalo de comprobación de la diferencia:", interval(deltas, len(pairs)))
    print("Intervalo de comprobación de la cobertura:", interval(coverages, len(people)))
