"""
face_scan — train the AI on anyone's photos, then find them on dusit.ac.th.

Typical run:

    # 1. put photos of the person in backend/training_data/<person_id>/
    # 2. teach the AI that face
    python scripts/face_scan.py train somchai --name "ดร.สมชาย ใจดี"

    # 3. collect activity pages from the whole site (once; shared by everyone)
    python scripts/face_scan.py discover

    # 4. find them
    python scripts/face_scan.py scan somchai --limit 1000

    # 5. what activity, what date, what year
    python scripts/face_scan.py report somchai

Other commands:
    python scripts/face_scan.py persons        # who is trained
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from facescan import discover, persons, report
from facescan.engine import DEFAULT_MATCH_THRESHOLD, FaceEmbedder, YOLOFaceDetector
from facescan.paths import PERSONS_ROOT, person_dir, training_dir
from facescan.scanner import Scanner

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("face_scan")


def cmd_persons(args):
    people = persons.list_persons()
    if not people:
        print("ยังไม่มีบุคคลในระบบ")
        print(f"เริ่มด้วยการสร้างโฟลเดอร์ {training_dir('<person_id>')} แล้วใส่รูป")
        return

    print(f"{'person_id':<24} {'ชื่อ':<28} {'สถานะ':<10} {'ภาพเทรน':>8} {'อ้างอิง':>8} {'กลมกลืน':>8}")
    print("-" * 92)
    for p in sorted(people, key=lambda x: x["person_id"]):
        status = "เทรนแล้ว" if p.get("trained") else "ยังไม่เทรน"
        coh = p.get("cohesion")
        print(
            f"{p['person_id']:<24} {str(p.get('name',''))[:26]:<28} {status:<10} "
            f"{p.get('source_images',0):>8} {p.get('embedding_count',0):>8} "
            f"{(f'{coh:.3f}' if coh else '-'):>8}"
        )


def cmd_train(args):
    embedder = FaceEmbedder()
    try:
        _, profile = persons.train_person(
            person_id=args.person_id,
            embedder=embedder,
            name=args.name or args.person_id,
            role=args.role or "",
            images_dir=Path(args.images) if args.images else None,
            threshold=args.cluster_threshold,
        )
    except (FileNotFoundError, ValueError) as e:
        log.error(str(e))
        sys.exit(1)

    print()
    print(f"เทรนเสร็จแล้ว: {profile.name}")
    print(f"  ใบหน้าอ้างอิง : {profile.embedding_count}")
    print(f"  จากภาพ        : {profile.source_images}")
    print(f"  ความกลมกลืน   : {profile.cohesion}")
    if profile.cohesion < persons.MIN_HEALTHY_COHESION:
        print()
        print("  คำเตือน: ความกลมกลืนต่ำ แปลว่าโฟลเดอร์อาจมีคนมากกว่าหนึ่งคน")
        print("  ควรตรวจรูปในโฟลเดอร์ก่อนนำผลไปใช้")


def cmd_discover(args):
    years = None
    if args.years:
        if "-" in args.years:
            a, b = args.years.split("-", 1)
            years = list(range(int(a), int(b) + 1))
        else:
            years = [int(y) for y in args.years.split(",")]

    if args.source == "urlfile":
        acts = discover.from_url_file(Path(args.url_file) if args.url_file else None)
    elif args.source == "search" or args.search:
        if not args.search:
            log.error("--source search ต้องระบุ --search \"<คำค้น>\" ด้วย")
            sys.exit(1)
        acts = discover.from_search(args.search, years=years, max_pages=args.max_pages)
    else:
        acts = discover.from_sitemap(limit=args.limit, years=years)

    if not acts:
        log.error("ไม่พบหน้ากิจกรรมเลย")
        sys.exit(1)

    discover.save_pool(acts)
    yrs = sorted({a["year"] for a in acts})
    print()
    print(f"เก็บหน้ากิจกรรมได้ {len(acts):,} หน้า (ปี {min(yrs)}-{max(yrs)})")


def cmd_scan(args):
    try:
        reference, profile = persons.load_profile(args.person_id)
    except FileNotFoundError as e:
        log.error(str(e))
        sys.exit(1)

    if args.source == "urlfile":
        activities = discover.from_url_file(Path(args.url_file) if args.url_file else None)
    else:
        activities = discover.load_pool()
        if not activities:
            log.error("ยังไม่มีรายการหน้ากิจกรรม — รัน 'discover' ก่อน "
                      "หรือใช้ --source urlfile")
            sys.exit(1)

    if args.max_activities:
        activities = activities[: args.max_activities]

    log.info(f"เป้าหมาย: {profile.name} ({profile.embedding_count} ใบหน้าอ้างอิง)")
    log.info(f"หน้ากิจกรรมที่จะสแกน: {len(activities):,}")

    scanner = Scanner(
        person_id=args.person_id,
        profile=profile,
        reference=reference,
        embedder=FaceEmbedder(),
        detector=YOLOFaceDetector(),
        threshold=args.threshold,
        save_images=not args.no_save_images,
        download_workers=args.workers,
    )
    results = scanner.run(activities, max_matches=args.limit, probe=args.probe)

    print()
    print(f"พบ {profile.name} ทั้งหมด {len(results):,} ภาพ")
    print(f"ผลลัพธ์: {person_dir(args.person_id)}")
    print(f"ดูรายงาน: python scripts/face_scan.py report {args.person_id}")


def cmd_report(args):
    report.build(args.person_id)
    print("\n".join(report.summary_lines(args.person_id)))


def main():
    ap = argparse.ArgumentParser(
        prog="face_scan",
        description="เทรน AI ด้วยรูปของใครก็ได้ แล้วค้นหาคนนั้นจาก dusit.ac.th",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("persons", help="แสดงรายชื่อบุคคลในระบบ").set_defaults(func=cmd_persons)

    t = sub.add_parser("train", help="เทรน AI จากรูปในโฟลเดอร์ของบุคคลนั้น")
    t.add_argument("person_id")
    t.add_argument("--name", help="ชื่อที่จะแสดงในรายงาน")
    t.add_argument("--role", help="ตำแหน่ง")
    t.add_argument("--images", help="โฟลเดอร์รูป (ค่าเริ่มต้น backend/training_data/<person_id>)")
    t.add_argument("--cluster-threshold", type=float,
                   default=persons.IDENTITY_CLUSTER_THRESHOLD,
                   help="เกณฑ์จัดกลุ่มใบหน้าตอนเทรน")
    t.set_defaults(func=cmd_train)

    d = sub.add_parser("discover", help="เก็บ URL หน้ากิจกรรมจาก dusit.ac.th")
    d.add_argument("--source", choices=["sitemap", "search", "urlfile"], default="sitemap")
    d.add_argument("--search", help='ค้นด้วยชื่อ เช่น "ฉิมพลี" (ได้หน้าที่เกี่ยวข้องจริง เร็วกว่ามาก)')
    d.add_argument("--limit", type=int, help="จำกัดจำนวนหน้า")
    d.add_argument("--years", help="เช่น 2020-2026 หรือ 2023,2024")
    d.add_argument("--max-pages", type=int, default=60, help="จำนวนหน้าผลค้นหาสูงสุด")
    d.add_argument("--url-file", help="ไฟล์ URL (ใช้กับ --source urlfile)")
    d.set_defaults(func=cmd_discover)

    s = sub.add_parser("scan", help="ค้นหาบุคคลนั้นในภาพจาก dusit.ac.th")
    s.add_argument("person_id")
    s.add_argument("--limit", type=int, default=1000, help="จำนวนภาพสูงสุดที่จะเก็บ")
    s.add_argument("--threshold", type=float, default=DEFAULT_MATCH_THRESHOLD,
                   help="เกณฑ์ความคล้ายในการยืนยันตัวบุคคล")
    s.add_argument("--source", choices=["pool", "urlfile"], default="pool")
    s.add_argument("--url-file")
    s.add_argument("--max-activities", type=int, help="จำกัดจำนวนกิจกรรมที่สแกน")
    s.add_argument("--probe", type=int, default=0,
                   help="ดูภาพแรก N ใบก่อน ถ้าเจอค่อยสแกนทั้งกิจกรรม (0 = สแกนทุกใบ)")
    s.add_argument("--workers", type=int, default=8, help="จำนวนการดาวน์โหลดพร้อมกัน")
    s.add_argument("--no-save-images", action="store_true",
                   help="บันทึกเฉพาะข้อมูล ไม่เซฟไฟล์ภาพ")
    s.set_defaults(func=cmd_scan)

    r = sub.add_parser("report", help="สรุปว่าภาพที่พบคือกิจกรรมอะไร วันไหน ปีไหน")
    r.add_argument("person_id")
    r.set_defaults(func=cmd_report)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
