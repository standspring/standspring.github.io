from pathlib import Path
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq


def main():
    table = pa.table({
        "id": [1, 2, 3, 4, 5, 6],
        "city": ["Seoul", "Busan", "Seoul", "Busan", "Seoul", "Busan"],
        "amount": [100, 200, 300, 400, 500, 600],
    })
    # TemporaryDirectory avoids overwriting an existing data file.
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "sales.parquet"
        pq.write_table(table, path, compression="snappy", row_group_size=3)
        metadata = pq.ParquetFile(path).metadata
        print("rows:", metadata.num_rows)
        print("row_groups:", metadata.num_row_groups)
        selected = pq.read_table(
            path, columns=["id", "amount"], filters=[("amount", ">=", 400)]
        )
        print(selected.to_pydict())
        assert pq.read_table(path).equals(table)
        assert selected.to_pydict() == {"id": [4, 5, 6], "amount": [400, 500, 600]}
        for i in range(metadata.num_row_groups):
            statistics = metadata.row_group(i).column(2).statistics
            print(f"group {i}: amount min={statistics.min}, max={statistics.max}")


if __name__ == "__main__":
    main()
