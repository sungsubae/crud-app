from __future__ import annotations

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stdin.reconfigure(encoding="utf-8")

import handlers
import ui
from models import Record
from ui import C, prompt


# ── Create ─────────────────────────────────────────────────────────────────

def cmd_create() -> None:
    ui.header("새 데이터 추가")

    title = prompt("제목 (필수) > ")
    if not title:
        ui.error("제목은 필수입니다.")
        return

    print(f"\n{C.BOLD}필드 추가{C.RESET} {C.GRAY}(키만 Enter 입력 시 완료){C.RESET}")
    fields: dict[str, str] = {}
    while True:
        key = prompt("  키   > ")
        if not key:
            break
        val = prompt("  값   > ")
        fields[key] = val

    raw  = prompt("\n태그 (쉼표 구분, 선택) > ")
    tags = [t.strip() for t in raw.split(",") if t.strip()] if raw else []

    record = handlers.create(title=title, fields=fields, tags=tags)
    ui.success("추가 완료!")
    ui.print_record(record)


# ── Read ────────────────────────────────────────────────────────────────────

def cmd_list() -> None:
    ui.print_records(handlers.read_all(), "전체 목록")


def cmd_search() -> None:
    query = prompt("검색어 (제목 / 필드값 / 태그) > ")
    if not query:
        return
    ui.print_records(handlers.search(query), f"'{query}' 검색 결과")


# ── 공통: 목록에서 항목 선택 ────────────────────────────────────────────────

def _pick(action: str) -> Record | None:
    records = handlers.read_all()
    if not records:
        ui.warn("데이터가 없습니다.")
        return None
    ui.print_records(records, "목록")

    raw = prompt(f"\n{action}할 번호 또는 ID > ")
    if not raw:
        return None

    if raw.isdigit():
        idx = int(raw) - 1
        if 0 <= idx < len(records):
            return records[idx]
        ui.error("범위를 벗어난 번호입니다.")
        return None

    r = handlers.find_by_id(raw)
    if not r:
        ui.error(f"ID '{raw}'를 찾을 수 없습니다.")
    return r


# ── Update ──────────────────────────────────────────────────────────────────

def cmd_update() -> None:
    ui.header("데이터 수정")
    record = _pick("수정")
    if not record:
        return

    print(f"\n{C.BOLD}수정할 항목을 선택하세요{C.RESET}")
    print(f"  1. 제목   : {record.title}")
    print(f"  2. 필드   : {', '.join(f'{k}={v}' for k, v in record.fields.items()) or '(없음)'}")
    print(f"  3. 태그   : {', '.join(record.tags) or '(없음)'}")

    choice = prompt("\n항목 번호 > ")

    if choice == "1":
        new_title = prompt(f"제목 [{record.title}] > ")
        if not new_title:
            ui.warn("변경 없이 취소합니다.")
            return
        updated = handlers.update(record.id, title=new_title)

    elif choice == "2":
        fields = dict(record.fields)
        while True:
            print(f"\n{C.BOLD}현재 필드{C.RESET}")
            if fields:
                for i, (k, v) in enumerate(fields.items(), 1):
                    print(f"  {i}. {k} = {v}")
            else:
                print(f"  {C.GRAY}(필드 없음){C.RESET}")
            print("  a. 필드 추가")
            print("  d. 필드 삭제")
            print("  Enter. 완료")

            sub = prompt("선택 > ")
            if not sub:
                break
            elif sub == "a":
                k = prompt("  키   > ")
                if k:
                    fields[k] = prompt("  값   > ")
            elif sub == "d":
                k = prompt("  삭제할 키 > ")
                if k in fields:
                    del fields[k]
                    ui.success(f"'{k}' 삭제됨.")
                else:
                    ui.error(f"'{k}' 키를 찾을 수 없습니다.")
            elif sub.isdigit():
                idx = int(sub) - 1
                keys = list(fields.keys())
                if 0 <= idx < len(keys):
                    k = keys[idx]
                    fields[k] = prompt(f"  {k} [{fields[k]}] > ") or fields[k]
                else:
                    ui.error("범위를 벗어난 번호입니다.")
        updated = handlers.update(record.id, fields=fields)

    elif choice == "3":
        raw  = prompt(f"태그 [{', '.join(record.tags)}] > ")
        tags = [t.strip() for t in raw.split(",") if t.strip()] if raw else []
        updated = handlers.update(record.id, tags=tags)

    else:
        ui.error("올바른 번호를 입력하세요.")
        return

    if updated:
        ui.success("수정 완료!")
        ui.print_record(updated)
    else:
        ui.error("수정 중 오류가 발생했습니다.")


# ── Delete ──────────────────────────────────────────────────────────────────

def cmd_delete() -> None:
    ui.header("데이터 삭제")
    record = _pick("삭제")
    if not record:
        return

    ui.print_record(record)
    confirm = prompt(f"\n{C.RED}정말 삭제하시겠습니까? (y/N) > {C.RESET}")
    if confirm.lower() != "y":
        ui.warn("삭제를 취소했습니다.")
        return

    if handlers.delete(record.id):
        ui.success(f"'{record.title}' 삭제 완료.")
    else:
        ui.error("삭제 중 오류가 발생했습니다.")


# ── Main menu ────────────────────────────────────────────────────────────────

_MENU: dict[str, tuple[str, object]] = {
    "1": ("전체 목록 보기", cmd_list),
    "2": ("검색",          cmd_search),
    "3": ("추가",          cmd_create),
    "4": ("수정",          cmd_update),
    "5": ("삭제",          cmd_delete),
    "0": ("종료",          None),
}


def main() -> None:
    print(f"\n{C.BOLD}{C.CYAN}{'=' * 56}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}         JSON 데이터 관리  (powered by json_parser){C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'=' * 56}{C.RESET}")

    while True:
        print(f"\n{C.BOLD}[ 메뉴 ]{C.RESET}")
        for key, (label, _) in _MENU.items():
            print(f"  {key}. {label}")

        choice = prompt("\n선택 > ")

        if choice not in _MENU:
            ui.error("올바른 번호를 입력하세요.")
            continue

        label, cmd = _MENU[choice]
        if cmd is None:
            print(f"\n{C.CYAN}종료합니다.{C.RESET}\n")
            break

        try:
            cmd()
        except KeyboardInterrupt:
            print()


if __name__ == "__main__":
    main()
