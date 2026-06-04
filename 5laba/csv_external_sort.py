import csv
import heapq
import os
import time


CHUNK_SIZE = 100000
NUMBER_KEYS = {2, 3}


def get_key(row, key_index):
    if key_index in NUMBER_KEYS:
        return int(row[key_index])
    return row[key_index]


def split_file(input_file, key_index):
    temp_files = []
    start_time = time.time()

    with open(input_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        chunk = []

        for row in reader:
            chunk.append(row)

            if len(chunk) >= CHUNK_SIZE:
                chunk.sort(key=lambda x: get_key(x, key_index))
                temp_name = f"temp_{len(temp_files)}.csv"

                with open(temp_name, "w", newline="", encoding="utf-8") as temp:
                    writer = csv.writer(temp)
                    writer.writerows(chunk)

                temp_files.append(temp_name)
                chunk = []

        if chunk:
            chunk.sort(key=lambda x: get_key(x, key_index))
            temp_name = f"temp_{len(temp_files)}.csv"

            with open(temp_name, "w", newline="", encoding="utf-8") as temp:
                writer = csv.writer(temp)
                writer.writerows(chunk)

            temp_files.append(temp_name)

    split_time = time.time() - start_time
    return temp_files, header, split_time


def merge_files(temp_files, output_file, header, key_index):
    start_time = time.time()
    files = [open(name, "r", encoding="utf-8", newline="") for name in temp_files]
    readers = [csv.reader(file) for file in files]
    heap = []

    for i, reader in enumerate(readers):
        try:
            row = next(reader)
            heapq.heappush(heap, (get_key(row, key_index), row, i))
        except StopIteration:
            pass

    with open(output_file, "w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(header)

        while heap:
            key, row, file_index = heapq.heappop(heap)
            writer.writerow(row)

            try:
                next_row = next(readers[file_index])
                heapq.heappush(
                    heap,
                    (get_key(next_row, key_index), next_row, file_index)
                )
            except StopIteration:
                pass

    for file in files:
        file.close()

    merge_time = time.time() - start_time
    return merge_time


def cleanup(temp_files):
    for name in temp_files:
        if os.path.exists(name):
            os.remove(name)


def sort_csv(input_file, output_file, key_index):
    temp_files, header, split_time = split_file(input_file, key_index)
    merge_time = merge_files(temp_files, output_file, header, key_index)
    cleanup(temp_files)
    total_time = split_time + merge_time

    return {
        "split_time": split_time,
        "merge_time": merge_time,
        "total_time": total_time
    }
