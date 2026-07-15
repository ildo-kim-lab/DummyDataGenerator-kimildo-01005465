"""테스트용 더미 시료/주문 데이터를 생성해 data/samples.json, data/orders.json에 저장한다.

저장소 루트 어디서 실행하든 동작하도록 프로젝트 루트를 sys.path에 추가한다.

사용 예:
    python scripts/generate_dummy_data.py
    python scripts/generate_dummy_data.py --samples 30 --orders 100
    python scripts/generate_dummy_data.py --reset
"""
import argparse
import os
import random
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from model.enums import OrderStatus
from model.order import Order
from model.repository import OrderRepository, SampleRepository
from model.sample import Sample

DATA_DIR = os.path.join(_PROJECT_ROOT, "data")
SAMPLES_FILE = os.path.join(DATA_DIR, "samples.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")

SAMPLE_NAME_POOL = [
    "12인치 실리콘 웨이퍼", "SiC 파워소자 시료", "GaN 에피 웨이퍼", "테스트 다이 A형",
    "패키징 검증 시료", "고온 신뢰성 시료", "저전력 로직 시료", "이미지센서 시료",
    "메모리 셀 시료", "RF 소자 시료", "MEMS 센서 시료", "파워모듈 시료",
]

CUSTOMER_NAME_POOL = [
    "삼성전자", "SK하이닉스", "LG이노텍", "DB하이텍", "네패스", "리노공업",
    "한미반도체", "테스트고객 A", "테스트고객 B", "글로벌파운드리",
]

# (status, weight) — CONFIRMED/RELEASE는 재고 차감을 시도하고, 재고가 부족하면 PRODUCING으로 대체된다.
STATUS_WEIGHTS = [
    (OrderStatus.RESERVED, 0.30),
    (OrderStatus.PRODUCING, 0.15),
    (OrderStatus.CONFIRMED, 0.20),
    (OrderStatus.RELEASE, 0.25),
    (OrderStatus.REJECTED, 0.10),
]

STOCK_DEDUCTING_STATUSES = (OrderStatus.CONFIRMED, OrderStatus.RELEASE)


def _unique_sample_id(existing_ids, start_index):
    index = start_index
    while True:
        sample_id = f"SMP-{index:03d}"
        if sample_id not in existing_ids:
            return sample_id, index + 1
        index += 1


def generate_samples(sample_repository, count):
    existing_ids = {s.sample_id for s in sample_repository.list_all()}
    created = []
    next_index = len(existing_ids) + 1
    for _ in range(count):
        sample_id, next_index = _unique_sample_id(existing_ids, next_index)
        existing_ids.add(sample_id)
        sample = Sample(
            sample_id=sample_id,
            name=random.choice(SAMPLE_NAME_POOL),
            avg_production_time=round(random.uniform(0.5, 5.0), 2),
            yield_rate=round(random.uniform(0.5, 0.95), 2),
            stock=random.randint(0, 50),
        )
        sample_repository.add(sample)
        created.append(sample)
    return created


def _pick_status():
    statuses, weights = zip(*STATUS_WEIGHTS)
    return random.choices(statuses, weights=weights, k=1)[0]


def generate_orders(order_repository, samples, count):
    created = []
    for _ in range(count):
        sample = random.choice(samples)
        quantity = random.randint(1, 20)
        status = _pick_status()

        if status in STOCK_DEDUCTING_STATUSES and sample.stock < quantity:
            status = OrderStatus.PRODUCING

        order = Order(sample.sample_id, random.choice(CUSTOMER_NAME_POOL), quantity)
        order.status = status
        if status in STOCK_DEDUCTING_STATUSES:
            sample.stock -= quantity

        order_repository.add(order)
        created.append(order)
    return created


def reset_data_files():
    for path in (SAMPLES_FILE, ORDERS_FILE):
        if os.path.exists(path):
            os.remove(path)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=10, help="생성할 시료 개수 (기본 10)")
    parser.add_argument("--orders", type=int, default=20, help="생성할 주문 개수 (기본 20)")
    parser.add_argument("--reset", action="store_true", help="생성 전 기존 data/*.json을 비운다")
    args = parser.parse_args()

    if args.reset:
        reset_data_files()

    sample_repository = SampleRepository(SAMPLES_FILE)
    order_repository = OrderRepository(ORDERS_FILE)

    samples = generate_samples(sample_repository, args.samples)
    orders = generate_orders(order_repository, samples, args.orders)

    # 재고 차감 결과를 반영해 시료 데이터를 다시 저장한다.
    sample_repository.save()

    print(f"시료 {len(samples)}개 생성 -> {SAMPLES_FILE}")
    print(f"주문 {len(orders)}건 생성 -> {ORDERS_FILE}")


if __name__ == "__main__":
    main()
