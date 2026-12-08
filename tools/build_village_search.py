import argparse
import json
from collections import defaultdict
from pathlib import Path


def bucket_for(prefix, buckets):
    value = 2166136261
    for char in prefix:
        value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
    return value % buckets


def build(source, output):
    index = json.loads((source / "index.json").read_text(encoding="utf-8"))
    shards = defaultdict(list)
    indexed = 0

    for item in index["provinces"]:
        data = json.loads((source / item["file"]).read_text(encoding="utf-8"))
        for point in data["points"]:
            name = str(point[1]).strip()
            if len(name) < 2:
                continue
            shards[name[:2]].append([name, point[2] or "", point[3], point[4]])
            indexed += 1

    output.mkdir(parents=True, exist_ok=True)
    for path in output.glob("*.json"):
        path.unlink()

    buckets = 1024
    grouped = defaultdict(dict)
    for prefix, points in shards.items():
        points.sort(key=lambda point: (point[0], point[1], point[2], point[3]))
        grouped[bucket_for(prefix, buckets)][prefix] = points

    for bucket, prefixes in grouped.items():
        payload = {"v": 1, "prefixes": prefixes}
        (output / f"{bucket:03x}.json").write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    config = {
        "v": 1,
        "mode": "prefix",
        "minChars": 2,
        "count": index["count"],
        "indexed": indexed,
        "prefixes": len(shards),
        "buckets": buckets,
    }
    (output / "index.json").write_text(
        json.dumps(config, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    size = sum(path.stat().st_size for path in output.glob("*.json"))
    print(f"Indexed {indexed} points / {len(shards)} prefixes into {len(grouped)} buckets ({size / 1048576:.1f} MB)")


def main():
    project = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Build two-character village-name search shards")
    parser.add_argument("--source", type=Path, default=project / "src/assets/data/village")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    build(args.source, args.output or args.source / "search")


if __name__ == "__main__":
    main()
