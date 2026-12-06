"""Distribuição conjunta e limitada de peças hipotéticas com restrições públicas."""

from math import inf
from time import perf_counter


class SamplingLimit(Exception):
    """Não foi possível completar uma hipótese válida dentro do orçamento."""


def distribute_tiles(unknown, counts, constraints, rng, deadline=inf):
    def allowed(hand, restrictions):
        return all(sum(bool(numbers.intersection(t)) for t in hand) <= limit
                   for numbers, limit in restrictions)

    def split():
        hands = []
        cursor = 0
        for count in counts:
            hands.append(unknown[cursor:cursor + count])
            cursor += count
        return hands, unknown[cursor:]

    # Rejeição mantém amostras uniformes quando as restrições são leves.
    for _ in range(64):
        if perf_counter() >= deadline:
            raise SamplingLimit
        hands, rest = split()
        if all(allowed(hand, restrictions) for hand, restrictions in zip(hands, constraints)):
            return hands, rest
        rng.shuffle(unknown)

    # Restrições fortes: procura um subconjunto válido com orçamento finito.
    # Essa recuperação não é uma amostragem uniforme da distribuição posterior.
    remaining = 4096
    order = sorted(range(len(counts)),
                   key=lambda i: sum(7 - limit for _, limit in constraints[i]), reverse=True)
    assigned = [[] for _ in counts]

    def assign(position, pool, start=0, hand=None):
        nonlocal remaining
        remaining -= 1
        if remaining < 0 or perf_counter() >= deadline:
            raise SamplingLimit
        if position == len(order):
            return [list(h) for h in assigned], pool
        player = order[position]
        if hand is None:
            hand = []
        count = counts[player]
        if len(hand) == count:
            assigned[player] = hand
            selected = set(hand)
            rest = [tile for tile in pool if tile not in selected]
            return assign(position + 1, rest)
        if len(pool) - start < count - len(hand):
            return None
        for index in range(start, len(pool)):
            candidate = hand + [pool[index]]
            if allowed(candidate, constraints[player]):
                found = assign(position, pool, index + 1, candidate)
                if found is not None:
                    return found
        return None

    result = assign(0, unknown)
    if result is None:
        raise SamplingLimit
    hands, rest = result
    rng.shuffle(rest)
    return hands, rest
