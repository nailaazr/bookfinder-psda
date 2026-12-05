"""Sorting buatan sendiri: merge sort (stabil) + multi-level sort.

Aturan missing value: nilai kosong (None) SELALU di urutan paling akhir,
baik ascending maupun descending, dan tidak pernah dianggap 0.
"""


def _goes_first(a, b, descending):
    """True kalau a boleh tampil sebelum b (atau setara)."""
    if a is None:
        return b is None
    if b is None:
        return True
    if isinstance(a, str):
        a, b = a.lower(), str(b).lower()
    return a >= b if descending else a <= b


def merge_sort(items, field, descending=False):
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], field, descending)
    right = merge_sort(items[mid:], field, descending)

    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if _goes_first(left[i].get(field), right[j].get(field), descending):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def multi_level_sort(items, levels):
    """levels = [(field, descending), ...]; level pertama = prioritas utama.

    Karena merge sort stabil, cukup urutkan dari level TERAKHIR ke PERTAMA.
    """
    result = list(items)
    for field, descending in reversed(levels):
        result = merge_sort(result, field, descending)
    return result
