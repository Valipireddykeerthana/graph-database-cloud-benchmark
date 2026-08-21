import gzip
import csv
from pathlib import Path

INPUT_FILE = Path("data/raw/soc-Epinions1.txt.gz")
OUTPUT_FILE = Path("data/processed/edges.csv")


def prepare_dataset():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    edge_count = 0
    nodes = set()

    with gzip.open(INPUT_FILE, "rt", encoding="utf-8") as file:
        with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)

            writer.writerow(["source", "target"])

            for line in file:
                line = line.strip()

                # Ignore SNAP comments and empty lines
                if not line or line.startswith("#"):
                    continue

                source, target = line.split()

                writer.writerow([source, target])

                nodes.add(source)
                nodes.add(target)
                edge_count += 1

    print("Dataset preparation complete!")
    print(f"Nodes: {len(nodes):,}")
    print(f"Relationships: {edge_count:,}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    prepare_dataset()