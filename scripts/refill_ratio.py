"""保有割合が空欄の過去データを EDINET から取り直す（手動実行用）。

0%の報告が「値なし」扱いになっていた不具合の後始末。値が取れたものだけを書き換える。
"""
import glob
import json
import os
import time

from fetch import DATA_DIR, xbrl_parse

filled = zero = failed = 0
for path in sorted(glob.glob(os.path.join(str(DATA_DIR), "20??-??-??.json"))):
    with open(path, encoding="utf-8") as f:
        day = json.load(f)
    changed = False
    for e in day.get("new", []) + day.get("chg", []):
        if e.get("ratio") is not None:
            continue
        ratio = xbrl_parse(e["docId"])[0]
        time.sleep(0.3)
        if ratio is None:
            failed += 1
            continue
        e["ratio"] = ratio
        changed = True
        filled += 1
        zero += ratio == 0
    if changed:
        with open(path, "w", encoding="utf-8", newline="") as f:
            json.dump(day, f, ensure_ascii=False, indent=2)
    print(f"{os.path.basename(path)}: filled={filled} zero={zero} failed={failed}", flush=True)
print(f"TOTAL filled={filled} (0%={zero}) failed={failed}")
