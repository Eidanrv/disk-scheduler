import random
import math
from statistics import pstdev

ALGORITHMS = {"FCFS", "SSTF", "SCAN", "C-SCAN", "N-STEP"}

def _scan_batch(batch, head, tracks, direction):
    """Atiende un lote con barrido SCAN. Devuelve orden y nueva cabeza."""
    left = sorted((x for x in batch if x < head), reverse=True)
    right = sorted(x for x in batch if x >= head)
    order = []
    current = head

    if direction == "right":
        order.extend(right)
        if right:
            current = right[-1]
        # SCAN llega al extremo físico antes de invertir, si quedan solicitudes al otro lado.
        if left:
            current = tracks - 1
            order.extend(left)
            current = left[-1]
    else:
        order.extend(left)
        if left:
            current = left[-1]
        if right:
            current = 0
            order.extend(right)
            current = right[-1]
    return order, current

def _service(algorithm, requests, head, tracks, n_step, direction):
    pending = list(requests)
    order = []
    current = head
    wrap_points = []

    if algorithm == "FCFS":
        order = pending
    elif algorithm == "SSTF":
        while pending:
            # El desempate es determinista: menor número de pista.
            nxt = min(pending, key=lambda x: (abs(x - current), x))
            pending.remove(nxt)
            order.append(nxt)
            current = nxt
    elif algorithm == "SCAN":
        order, _ = _scan_batch(pending, head, tracks, direction)
    elif algorithm == "C-SCAN":
        left = sorted((x for x in pending if x < head))
        right = sorted(x for x in pending if x >= head)
        if direction == "right":
            order = right
            if left:
                # El retorno del extremo al inicio se cuenta como movimiento.
                wrap_points.append(len(order))
                order = order + left
        else:
            order = list(reversed(left))
            if right:
                wrap_points.append(len(order))
                order = order + list(reversed(right))
    elif algorithm == "N-STEP":
        # Los lotes se congelan en orden de llegada; cada lote se atiende con SCAN.
        for start in range(0, len(pending), n_step):
            batch = pending[start:start + n_step]
            batch_order, current = _scan_batch(batch, current, tracks, direction)
            order.extend(batch_order)
    return order, wrap_points

def simulate(algorithm, tracks, head, count, n_step, seek_ms, direction):
    if algorithm not in ALGORITHMS:
        raise ValueError("Algoritmo no reconocido.")

    requests = [random.randrange(tracks) for _ in range(count)]
    order, wrap_points = _service(algorithm, requests, head, tracks, n_step, direction)

    positions = [head]
    distances = []
    current = head
    total = 0
    for index, track in enumerate(order):
        # En C-SCAN, modelamos el salto físico entre extremos como un movimiento.
        if index in wrap_points:
            boundary = tracks - 1 if direction == "right" else 0
            d_to_edge = abs(boundary - current)
            if d_to_edge:
                positions.append(boundary)
                distances.append(d_to_edge)
                total += d_to_edge
            opposite = 0 if direction == "right" else tracks - 1
            wrap_distance = abs(boundary - opposite)
            positions.append(opposite)
            distances.append(wrap_distance)
            total += wrap_distance
            current = opposite

        distance = abs(track - current)
        positions.append(track)
        distances.append(distance)
        total += distance
        current = track

    # Para SCAN, el salto al extremo se incorpora cuando se cambia de lado.
    # Se reconstruye el costo de SCAN/N-STEP de forma explícita en el recorrido.
    # La secuencia del cabezal incluye los extremos visitados cuando corresponde.
    if algorithm in ("SCAN", "N-STEP"):
        order, positions, distances, total = _build_scan_path(
            algorithm, requests, head, tracks, n_step, direction
        )

    mean = total / count if count else 0
    variance = pstdev(distances) if distances else 0
    complexity = {
        "FCFS": "O(n)",
        "SSTF": "O(n²) con búsqueda lineal del mínimo en cada iteración",
        "SCAN": "O(n log n) por la ordenación de las peticiones",
        "C-SCAN": "O(n log n) por la ordenación de las peticiones",
        "N-STEP": "O(n log N) aproximadamente, al ordenar lotes de tamaño N",
    }[algorithm]

    return {
        "algorithm": algorithm,
        "tracks": tracks,
        "head": head,
        "requests": requests,
        "order": order,
        "positions": positions,
        "distances": distances,
        "cost": total,
        "average": round(mean, 4),
        "total_time_ms": round(total * seek_ms, 4),
        "std_dev": round(variance, 4),
        "complexity": complexity,
        "seek_ms": seek_ms,
        "direction": direction,
        "n_step": n_step if algorithm == "N-STEP" else None,
    }

def _build_scan_path(algorithm, requests, head, tracks, n_step, direction):
    current = head
    positions = [head]
    order = []
    distances = []
    total = 0

    def move(target):
        nonlocal current, total
        d = abs(target - current)
        positions.append(target)
        distances.append(d)
        total += d
        current = target

    batches = [requests] if algorithm == "SCAN" else [
        requests[i:i+n_step] for i in range(0, len(requests), n_step)
    ]
    for batch in batches:
        left = sorted((x for x in batch if x < current), reverse=True)
        right = sorted(x for x in batch if x >= current)
        if direction == "right":
            for x in right:
                order.append(x); move(x)
            if left:
                if current != tracks - 1:
                    move(tracks - 1)
                for x in left:
                    order.append(x); move(x)
        else:
            for x in left:
                order.append(x); move(x)
            if right:
                if current != 0:
                    move(0)
                for x in right:
                    order.append(x); move(x)
    return order, positions, distances, total
