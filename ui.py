from __future__ import annotations

from models import Record


class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    GRAY   = "\033[90m"


def hr(char: str = "-", width: int = 56) -> str:
    return char * width


def header(title: str) -> None:
    print(f"\n{C.BOLD}{C.CYAN}{hr()}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}  {title}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{hr()}{C.RESET}")


def success(msg: str) -> None:
    print(f"{C.GREEN}[OK]  {msg}{C.RESET}")


def error(msg: str) -> None:
    print(f"{C.RED}[ERR] {msg}{C.RESET}")


def warn(msg: str) -> None:
    print(f"{C.YELLOW}[!]   {msg}{C.RESET}")


def prompt(label: str) -> str:
    return input(f"{C.CYAN}{label}{C.RESET}").strip()


def print_record(r: Record, index: int | None = None) -> None:
    prefix = f"[{index}] " if index is not None else "    "
    print(f"\n{C.BOLD}{prefix}{r.title}{C.RESET}  {C.GRAY}#{r.id}{C.RESET}")
    for key, val in r.fields.items():
        print(f"      {key:<12} {val}")
    if r.tags:
        print(f"      {'태그':<12} {', '.join(r.tags)}")
    print(f"      {C.GRAY}생성 {r.created_at}  수정 {r.updated_at}{C.RESET}")


def print_records(records: list[Record], title: str = "목록") -> None:
    header(title)
    if not records:
        warn("표시할 데이터가 없습니다.")
        return
    for i, r in enumerate(records, 1):
        print_record(r, index=i)
    print(f"\n{C.GRAY}  총 {len(records)}건{C.RESET}")
