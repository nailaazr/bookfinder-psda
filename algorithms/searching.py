# LINEAR SEARCH
def linear_search(data, keyword, column):
    """
    Mencari data berdasarkan kata kunci.
    Bisa digunakan untuk mencari judul buku atau nama penulis.
    """
    results = []

    keyword = str(keyword).lower()

    for book in data:
        value = str(book[column]).lower()

        if keyword in value:
            results.append(book)

    return results

# BINARY SEARCH
def binary_search(data, target, column="Year"):
    """
    Mencari data berdasarkan nilai tertentu.
    Data HARUS sudah diurutkan secara ascending
    berdasarkan kolom yang digunakan.
    """

    left = 0
    right = len(data) - 1
    first_index = -1

    # Mencari posisi pertama dari target
    while left <= right:
        mid = (left + right) // 2

        if data[mid][column] == target:
            first_index = mid
            right = mid - 1

        elif data[mid][column] < target:
            left = mid + 1

        else:
            right = mid - 1

    # Jika target tidak ditemukan
    if first_index == -1:
        return []

    # Mengambil semua data yang memiliki target sama
    results = []
    i = first_index

    while i < len(data) and data[i][column] == target:
        results.append(data[i])
        i += 1

    return results
