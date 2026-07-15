S-semi 반도체 회사의 시료 생산/주문 데이터를 콘솔에서 실시간으로 조회·관리하는
모니터링 도구입니다.

## 더미 데이터 생성

테스트용 시료/주문 더미 데이터를 `data/samples.json`, `data/orders.json`에 생성하는
스크립트를 제공합니다.

```bash
python scripts/generate_dummy_data.py                  # 시료 10개, 주문 20건 생성(기본)
python scripts/generate_dummy_data.py --samples 30 --orders 100
python scripts/generate_dummy_data.py --reset           # 기존 데이터를 비우고 새로 생성
```

기존 데이터가 있으면 이어서 추가되며(ID 중복 없음), 주문 상태는 RESERVED/PRODUCING/
CONFIRMED/RELEASE/REJECTED 비율로 무작위 분포되고 재고 차감도 함께 반영됩니다.

## 실행 방법

```bash
python main.py
```

## 주요 기능

- 시료관리: 등록 / 목록 조회 / 이름 검색 / 수정 / 삭제
- 주문(접수/승인/거절): 주문 예약, 재고 상황에 따른 자동 승인 처리(즉시 출고 대기 또는 생산 요청), 거절
- 생산 라인: 현재 생산 현황 및 대기 큐 확인, 생산 완료 처리
- 출고 처리: 출고 대기(CONFIRMED) 주문에 대한 출고 실행
- 모니터링: 상태별 주문 건수, 시료별 재고 현황(여유/부족/고갈)

## 모니터링 출력 예시

모니터링 메뉴는 상태별 주문량과 시료별 재고 현황을 표 형식으로 보여줍니다.

상태별 주문량 확인:

```
상태        | 건수
----------+---
RESERVED  | 2
PRODUCING | 1
CONFIRMED | 3
RELEASE   | 5
```

시료별 재고량 확인:

```
시료           | 재고 | 주문대비 수요 | 상태
-------------+----+---------+---
sample-alpha | 10 | 5       | 여유
sample-beta  | 0  | 3       | 고갈
```

## 구조

Model / View / Controller 3계층으로 분리되어 있습니다. 자세한 아키텍처 설명은
[CLAUDE.md](CLAUDE.md)를 참고하세요.
