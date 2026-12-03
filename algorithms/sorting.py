# SELECTION SORT
def selection_sort(data, column, descending=False):
    """
    Mengurutkan data dengan Selection Sort.
    Default: ascending (kecil ke besar).
    """

    arr = data.copy()
    n = len(arr)

    for i in range(n):
        selected = i

        for j in range(i + 1, n):

            if descending:
                if arr[j][column] > arr[selected][column]:
                    selected = j
            else:
                if arr[j][column] < arr[selected][column]:
                    selected = j

        # Menukar posisi data
        arr[i], arr[selected] = arr[selected], arr[i]

    return arr


# MERGE SORT
def merge_sort(data, column, descending=False):
    """
    Mengurutkan data dengan Merge Sort.
    Default: ascending (kecil ke besar).
    """

    if len(data) <= 1:
        return data.copy()

    mid = len(data) // 2

    left = merge_sort(data[:mid], column, descending)
    right = merge_sort(data[mid:], column, descending)

    return merge(left, right, column, descending)


def merge(left, right, column, descending):
    """Menggabungkan dua bagian data yang sudah terurut."""

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):

        if descending:
            condition = left[i][column] >= right[j][column]
        else:
            condition = left[i][column] <= right[j][column]

        if condition:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # Memasukkan sisa data
    result.extend(left[i:])
    result.extend(right[j:])

    return result
