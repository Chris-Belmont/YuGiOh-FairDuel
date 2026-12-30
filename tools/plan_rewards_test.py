from pathlib import Path
import struct
import hashlib
import json

WA = Path("extracted/DATA/WA_MRG.MRG")
EXE = Path("extracted/SLUS_014.11")

wa = WA.read_bytes()
exe = EXE.read_bytes()

N = 722
TOTAL = 2048

stats = {}

for c in range(1, N+1):
    v = struct.unpack_from(
        "<I", exe, 0x1C4A44+(c-1)*4
    )[0]

    stats[c] = (
        (v & 511)*10,
        ((v >> 9) & 511)*10,
        (v >> 26) & 31
    )

# Verificar cartas importantes.

assert stats[531][:2] == (2100, 1700)
assert stats[529][:2] == (2100, 1800)
assert stats[613][:2] == (2800, 2100)
assert stats[713][:2] == (3500, 2000)

decks = {}
original = {}
priority = {d: {} for d in range(1, 40)}

for d in range(1, 40):
    base = 0xE9B000+(d-1)*0x1800

    tables = [
        struct.unpack_from("<722H", wa, base+off)
        for off in (0, 0x5B4, 0xB68, 0x111C)
    ]

    assert all(sum(t) == TOTAL for t in tables)

    decks[d] = tables[0]

    original[d] = [
        sum(t[i] for t in tables[1:])
        for i in range(N)
    ]

def boost(duelists, cards):
    for d in duelists:
        for c, weight in cards.items():
            priority[d][c] = max(
                priority[d].get(c, 0), weight
            )

# Inicio.

boost(range(1, 5), {
    638:144, 627:96, 531:72, 529:72,
})

boost(range(5, 8), {
    638:64, 627:112, 531:96,
    529:96, 367:48, 613:32,
})

# Rex: preparar o jogador para Weevil.

boost([9], {
    638:64, 627:96, 531:144,
    529:144, 367:96, 613:128,
    69:48, 336:24, 337:24,
})

# Weevil.

boost([10], {
    627:72, 531:96, 529:96,
    367:80, 613:144, 69:72,
    336:24, 337:24,
})

# Mai e Keith.

boost([11, 12], {
    613:160, 69:96, 37:64,
    531:64, 529:64, 22:48,
    367:48, 303:40, 315:40,
    337:24, 686:16, 336:16,
})

# Preparacao para Pegasus.

boost([13, 14], {
    613:160, 69:96, 37:80,
    22:64, 217:72, 1:40,
    303:56, 315:56,
    337:36, 686:32, 657:12,
    336:24,
})

# Pegasus, Isis e Kaiba.

boost([15, 16, 17], {
    613:112, 217:128, 1:72,
    713:48, 37:48, 22:48,
    337:48, 686:48, 657:20,
    315:40, 303:40,
})

# Retorno ao Egito.

boost([18, 19, 20], {
    613:128, 217:112, 713:48,
    1:72, 303:48, 315:48,
    337:48, 686:48, 657:24,
    332:24, 334:24,
})

# Low Mages.

boost([21, 23, 25, 27, 29], {
    613:96, 217:112, 1:64,
    713:64, 337:48, 686:48,
    657:24, 303:48, 315:48,
    332:24, 334:24,
})

# Preparacao para os High Mages mais fortes.

boost([23, 25, 29], {
    713:128, 217:128, 657:40,
})

# High Mages.

boost([22, 24, 26, 28, 30], {
    713:128, 217:112, 1:72,
    613:80, 374:48, 337:48,
    686:48, 657:40,
})

boost([26, 30], {380:8})

# Fase final.

boost(range(31, 39), {
    713:128, 374:64, 380:16,
    337:48, 686:48, 657:48,
})

# Guardar os objetivos de progressao.

curated = {
    d: set(cards)
    for d, cards in priority.items()
}

# Conjunto principal da campanha.

core = list(range(9, 19))+list(range(21, 31))

covered = {
    c for d in core
    for c in range(1, N+1)
    if original[d][c-1] or c in priority[d]
}

missing = set(range(1, N+1))-covered
extra = {d: 0 for d in core}
assignments = []

def power(c):
    atk, defense, typ = stats[c]
    return max(atk, defense-300)

def eligible(c):
    atk, defense, typ = stats[c]
    p = power(c)

    if typ >= 20:
        if typ == 23:
            return list(range(10, 19))
        return [14,15,16,17,18,21,23,25,27,29]

    if p <= 1400:
        return [9,10,11,12]

    if p <= 1900:
        return list(range(9, 15))

    if p <= 2200:
        return list(range(10, 16))

    if p <= 2600:
        return list(range(12, 19))+[21,23,25,27,29]

    if p <= 3000:
        return [15,16,17,18,21,23,25,27,29]

    if p <= 3500:
        return [18,22,23,24,25,26,28,29,30]

    return [22,24,26,28,30]

def extra_weight(c):
    atk, defense, typ = stats[c]

    if typ >= 20:
        return 24

    p = power(c)

    if p <= 1500:
        return 32
    if p <= 2200:
        return 28
    if p <= 2800:
        return 20
    if p <= 3500:
        return 16
    return 8

def affinity(d, c):
    typ = stats[c][2]

    return sum(
        decks[d][i-1]
        for i in range(1, N+1)
        if stats[i][2] == typ
    )

def reserved(d):
    return sum(
        max(
            int(original[d][c-1] > 0),
            priority[d].get(c, 0)
        )
        for c in range(1, N+1)
    )

# Completar a cobertura das 722 cartas.

for c in sorted(missing, key=lambda x: (-power(x), x)):
    w = extra_weight(c)

    candidates = [
        d for d in eligible(c)
        if reserved(d)+w <= 1650
    ]

    assert candidates, f"Sem espaco para carta {c}"

    d = min(
        candidates,
        key=lambda d: (
            decks[d][c-1] == 0,
            extra[d],
            -affinity(d, c),
            d,
        )
    )

    priority[d][c] = w
    extra[d] += w

    assignments.append({
        "card": c,
        "duelist": d,
        "minimum_weight": w,
    })

# Normalizar cada tabela para exatamente 2048.
# Preservar pelo menos um ponto para todo drop original.

final = {}

for d in range(1, 40):
    raw = original[d]

    mins = [
        max(int(raw[i] > 0), priority[d].get(i+1, 0))
        for i in range(N)
    ]

    remaining = TOTAL-sum(mins)

    assert remaining >= 0

    denominator = sum(raw)

    divisions = [
        divmod(remaining*w, denominator)
        for w in raw
    ]

    weights = [
        mins[i]+divisions[i][0]
        for i in range(N)
    ]

    leftover = TOTAL-sum(weights)

    order = sorted(
        range(N),
        key=lambda i: (
            -divisions[i][1],
            -raw[i],
            i
        )
    )

    for i in order[:leftover]:
        weights[i] += 1

    assert sum(weights) == TOTAL

    assert all(
        weights[i] > 0
        for i in range(N)
        if raw[i] > 0
    )

    final[d] = weights

coverage = {
    i+1
    for d in core
    for i,w in enumerate(final[d])
    if w
}

assert len(coverage) == N

def chance(weight):
    return 100*(1-(1-weight/TOTAL)**5)

print("===== FAIR DUEL - PLANO DE RECOMPENSAS =====")
print("Duelistas:", len(final))
print("Tabelas normalizadas:", len(final)*3)
print("Cartas acessiveis:", len(coverage))
print("Novas alocacoes:", len(assignments))

print("\n===== PROGRESSAO =====")

for d in (9,10,11,14,15,18,23,25,29,30):
    weights = final[d]

    group = sum(
        weights[c-1]
        for c in curated[d]
        if stats[c][2] < 20 and stats[c][0] >= 1800
    )

    print(
        f"Duelista {d:02d} | "
        f"Drops {sum(w>0 for w in weights):3d} | "
        f"Progressao {chance(group):5.1f}% | "
        f"Twin-headed {chance(weights[612]):5.1f}% | "
        f"Meteor B. {chance(weights[712]):5.1f}%"
    )

output = Path("analysis/reward_plan.json")

output.write_text(
    json.dumps({
        "version": "fairduel-reward-plan-v1",
        "wa_sha256": hashlib.sha256(wa).hexdigest(),
        "exe_sha256": hashlib.sha256(exe).hexdigest(),
        "tables": final,
        "assignments": assignments,
    }, indent=2)
)

print("\nPlano criado:", output)
print("Nenhum arquivo do jogo foi modificado.")
