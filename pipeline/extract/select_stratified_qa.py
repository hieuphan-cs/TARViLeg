import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

IN_PATH = Path("data/QA1.json")
OUT_PATH = Path("data/QA1_stratified.json")

TARGET_YEARS = ("2021", "2022", "2023", "2024", "2025", "2026")
PER_YEAR = 160
SEED = 42

RE_CIT = re.compile(
    r"\b\d+/\d{4}/[A-ZĐa-zđ0-9\-]+|\b(?:Bộ\s+luật|Luật|Nghị\s+định|Thông\s+tư|Quyết\s+định)\s+[A-ZĐ]",
    re.IGNORECASE,
)


def select_stratified():
    with open(IN_PATH, encoding="utf-8") as f:
        raw = json.load(f)

    buckets = defaultdict(list)
    for item in raw:
        pub = str(item.get("published_at") or "")
        year = pub[:4]
        ans = str(item.get("answer") or "")
        if year in TARGET_YEARS and ans and RE_CIT.search(ans):
            domain = (item.get("category") or "").strip() or "Lĩnh vực khác"
            buckets[(year, domain)].append(item)

    rng = random.Random(SEED)
    selected = []
    year_totals = Counter()
    domain_totals = Counter()

    for year in TARGET_YEARS:
        year_domains = sorted(d for (y, d) in buckets if y == year)
        year_pool = sum(len(buckets[(year, d)]) for d in year_domains)
        if not year_pool:
            continue

        year_picked = []
        leftovers = []
        for d in year_domains:
            items = list(buckets[(year, d)])
            rng.shuffle(items)
            quota = max(1, round(PER_YEAR * len(items) / year_pool))
            take = min(len(items), quota)
            year_picked.extend(items[:take])
            leftovers.extend(items[take:])

        if len(year_picked) < PER_YEAR and leftovers:
            rng.shuffle(leftovers)
            year_picked.extend(leftovers[: PER_YEAR - len(year_picked)])
        elif len(year_picked) > PER_YEAR:
            rng.shuffle(year_picked)
            year_picked = year_picked[:PER_YEAR]

        for x in year_picked:
            selected.append(x)
            year_totals[year] += 1
            domain_totals[(x.get("category") or "").strip() or "Lĩnh vực khác"] += 1

    tmp = OUT_PATH.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)
    tmp.replace(OUT_PATH)

    print(f"Selected {len(selected)} year x domain stratified QA items -> {OUT_PATH}")
    print("  By year:", dict(sorted(year_totals.items())))
    print("  By domain:", dict(domain_totals.most_common()))


if __name__ == "__main__":
    select_stratified()
