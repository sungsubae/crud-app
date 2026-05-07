# crud-app

`json_parser` 라이브러리를 활용한 JSON 기반 데이터 관리 콘솔 애플리케이션.

## 실행

```bash
python main.py
```

## 기능

| 메뉴 | 기능 |
|------|------|
| 1. 전체 목록 보기 | 저장된 모든 데이터 출력 |
| 2. 검색 | 제목 / 필드값 / 태그로 검색 |
| 3. 추가 | 제목 + 자유 키-값 필드 + 태그 입력 |
| 4. 수정 | 제목 / 필드 / 태그 수정 |
| 5. 삭제 | 번호 또는 ID 선택 후 확인 삭제 |

## 데이터 구조

```json
{
  "records": [
    {
      "id": "a1b2c3d4",
      "title": "제목",
      "fields": {
        "url": "https://example.com",
        "author": "Alice"
      },
      "tags": ["tag1", "tag2"],
      "created_at": "2026-05-07T10:00:00",
      "updated_at": "2026-05-07T10:00:00"
    }
  ]
}
```

데이터는 `data/records.json`에 저장됩니다.

## 구조

```
crud-app/
├── main.py        # 진입점 & 메뉴 루프
├── models.py      # Record 데이터 모델
├── storage.py     # JSON I/O (json_parser 래핑)
├── handlers.py    # CRUD 비즈니스 로직
├── ui.py          # 콘솔 출력 & 입력 헬퍼
├── json_parser/   # 의존 라이브러리
└── data/
    └── records.json
```

## 의존성

- Python 3.11+
- [`json_parser`](https://github.com/sungsubae/json-parser) — 동봉된 `json_parser/` 폴더 사용
