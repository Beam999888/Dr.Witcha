"""Render the matched-image report: which activity, what date, what year."""

import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from .paths import person_dir

THAI_MONTHS = [
    "", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
    "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม",
]


def thai_date(iso: str) -> str:
    """2023-11-22 -> '22 พฤศจิกายน 2566'."""
    try:
        y, m, d = (int(x) for x in iso.split("-"))
        return f"{d} {THAI_MONTHS[m]} {y + 543}"
    except Exception:
        return iso


def build(person_id: str) -> str:
    d = person_dir(person_id)
    results_json = d / "results.json"
    if not results_json.exists():
        return f"ยังไม่มีผลการสแกนสำหรับ '{person_id}'"

    data = json.loads(results_json.read_text(encoding="utf-8"))
    matches: List[Dict] = data.get("matched_images", [])
    person = data.get("person", {})
    stats = data.get("statistics", {})
    name = person.get("name", person_id)

    if not matches:
        return f"ยังไม่พบภาพของ {name}"

    by_activity = defaultdict(list)
    for m in matches:
        by_activity[m["article_id"]].append(m)
    activities = sorted(by_activity.values(), key=lambda ms: ms[0].get("activity_date", ""))

    by_year = defaultdict(int)
    for m in matches:
        by_year[m.get("activity_year", 0)] += 1

    L = []
    L.append(f"# ภาพที่พบ {name} จาก dusit.ac.th")
    L.append("")
    L.append(f"- สแกน **{stats.get('images_scanned', 0):,}** ภาพ")
    L.append(f"- พบใบหน้า **{stats.get('faces_detected', 0):,}** ใบหน้า")
    L.append(f"- **พบ {name} จำนวน {len(matches):,} ภาพ** จาก {len(activities)} กิจกรรม")
    L.append(f"- อัตราการพบ {stats.get('match_rate_pct', 0)}%")
    L.append("")
    L.append(
        "ตรวจจับใบหน้าด้วย YOLOv8 · ยืนยันตัวบุคคลด้วย ArcFace 512 มิติ "
        f"(เกณฑ์ {data.get('config', {}).get('match_threshold', 0.4)})"
    )
    if person.get("cohesion"):
        L.append(
            f"เทรนจาก {person.get('source_images', 0)} ภาพ · "
            f"{person.get('embedding_count', 0)} ใบหน้าอ้างอิง · "
            f"ความกลมกลืน {person['cohesion']}"
        )
    L.append("")
    L.append("## สรุปตามปี")
    L.append("")
    L.append("| ปี ค.ศ. | ปี พ.ศ. | จำนวนภาพ |")
    L.append("|---:|---:|---:|")
    for y in sorted(by_year):
        L.append(f"| {y} | {y + 543} | {by_year[y]} |")
    L.append("")
    L.append("## รายละเอียดแต่ละกิจกรรม")
    L.append("")

    for i, ms in enumerate(activities, 1):
        f = ms[0]
        best = max(m.get("similarity", 0) for m in ms)
        L.append(f"### {i}. {f.get('activity_title')}")
        L.append("")
        L.append(f"- **วันที่:** {thai_date(f.get('activity_date',''))} (`{f.get('activity_date')}`)")
        L.append(f"- **ปี:** {f.get('activity_year')} / พ.ศ. {f.get('thai_year')}")
        L.append(f"- **พบ {len(ms)} ภาพ** · ความคล้ายสูงสุด {best:.3f}")
        L.append(f"- **หน้าข่าว:** {f.get('source_page')}")
        L.append("")
        L.append("| ไฟล์ | ความคล้าย | ใบหน้าในภาพ |")
        L.append("|---|---:|---:|")
        for m in sorted(ms, key=lambda x: -x.get("similarity", 0)):
            L.append(f"| `{m['filename']}` | {m.get('similarity',0):.3f} | {m.get('faces_in_image',0)} |")
        L.append("")

    md = "\n".join(L)
    (d / "REPORT.md").write_text(md, encoding="utf-8")
    return md


def summary_lines(person_id: str) -> List[str]:
    """Compact console summary."""
    d = person_dir(person_id)
    rj = d / "results.json"
    if not rj.exists():
        return [f"ยังไม่มีผลการสแกนสำหรับ '{person_id}'"]

    data = json.loads(rj.read_text(encoding="utf-8"))
    matches = data.get("matched_images", [])
    name = data.get("person", {}).get("name", person_id)
    if not matches:
        return [f"ยังไม่พบภาพของ {name}"]

    by_activity = defaultdict(list)
    for m in matches:
        by_activity[m["article_id"]].append(m)
    activities = sorted(by_activity.values(), key=lambda ms: ms[0].get("activity_date", ""))

    out = [f"พบ {name} จำนวน {len(matches):,} ภาพ จาก {len(activities)} กิจกรรม", ""]
    for i, ms in enumerate(activities, 1):
        f = ms[0]
        out.append(f"{i:3d}. [{thai_date(f.get('activity_date',''))}] {len(ms):3d} ภาพ")
        out.append(f"     {(f.get('activity_title') or '')[:60]}")
    out.append("")
    out.append(f"รายงานฉบับเต็ม: {d / 'REPORT.md'}")
    return out
