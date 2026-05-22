"""rag-sample-1 샘플 데이터 생성기.

공개 저장소용 샘플 데이터를 만든다. 실재하는 세계 주요 도시 48곳을 사용하되,
**순위는 특정 기관의 지수가 아니라 데모용으로 임의 구성한 예시(illustrative)**다.
도시 이름은 공개된 사실 정보이고, 순위는 이 프로젝트가 자체 생성한 것이라
저작권·재배포 문제가 없다.

실제 데이터와 **동일한 스키마**라서, 실데이터 JSON 4개를 base-data/에 덮어쓰면
그대로 동작한다.

생성 파일 (base-data/):
  summary_ko.json   [{cityKR, cityEN, Summary1~5}]
  summary_en.json   [{cityKR, cityEN, Summary1~5}]
  simillar_2024.json / simillar_2025.json
                    [{cityKR, cityEN, top1~5 KR/EN/Rank}]

실행: python scripts/generate_sample_data.py
"""

import json
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "base-data"

CITY_KR = {
    "Seoul": "서울", "Tokyo": "도쿄", "London": "런던", "New York": "뉴욕",
    "Paris": "파리", "Singapore": "싱가포르", "Osaka": "오사카",
    "Fukuoka": "후쿠오카", "Sydney": "시드니", "Vancouver": "밴쿠버",
    "Amsterdam": "암스테르담", "Copenhagen": "코펜하겐", "Barcelona": "바르셀로나",
    "Vienna": "빈", "Berlin": "베를린", "Melbourne": "멜버른", "Taipei": "타이베이",
    "Hong Kong": "홍콩", "Zurich": "취리히", "Stockholm": "스톡홀름",
    "Helsinki": "헬싱키", "Dublin": "더블린", "Toronto": "토론토",
    "San Francisco": "샌프란시스코", "Boston": "보스턴", "Chicago": "시카고",
    "Los Angeles": "로스앤젤레스", "Shanghai": "상하이", "Beijing": "베이징",
    "Madrid": "마드리드", "Milan": "밀라노", "Brussels": "브뤼셀",
    "Geneva": "제네바", "Frankfurt": "프랑크푸르트", "Dubai": "두바이",
    "Bangkok": "방콕", "Kuala Lumpur": "쿠알라룸푸르", "Washington DC": "워싱턴 D.C.",
    "Istanbul": "이스탄불", "Tel Aviv": "텔아비브", "Moscow": "모스크바",
    "Sao Paulo": "상파울루", "Buenos Aires": "부에노스아이레스",
    "Mexico City": "멕시코시티", "Jakarta": "자카르타", "Mumbai": "뭄바이",
    "Cairo": "카이로", "Johannesburg": "요하네스버그",
}

# 2025 예시 순위 = 아래 등장 순서(1..N). 특정 지수가 아닌 임의 구성이다.
ORDER_2025 = [
    "Seoul", "Tokyo", "London", "New York", "Paris", "Singapore", "Osaka",
    "Fukuoka", "Sydney", "Vancouver", "Amsterdam", "Copenhagen", "Barcelona",
    "Vienna", "Berlin", "Melbourne", "Taipei", "Hong Kong", "Zurich",
    "Stockholm", "Helsinki", "Dublin", "Toronto", "San Francisco", "Boston",
    "Chicago", "Los Angeles", "Shanghai", "Beijing", "Madrid", "Milan",
    "Brussels", "Geneva", "Frankfurt", "Dubai", "Bangkok", "Kuala Lumpur",
    "Washington DC", "Istanbul", "Tel Aviv", "Moscow", "Sao Paulo",
    "Buenos Aires", "Mexico City", "Jakarta", "Mumbai", "Cairo", "Johannesburg",
]
RANK_2025 = {en: i + 1 for i, en in enumerate(ORDER_2025)}

# 2024 순위: 인접 쌍을 스왑해 각 도시가 ±1 이동하는 연도별 변동을 만든다.
RANK_2024 = dict(RANK_2025)
for i in range(0, len(ORDER_2025) - 1, 2):
    a, b = ORDER_2025[i], ORDER_2025[i + 1]
    RANK_2024[a], RANK_2024[b] = RANK_2025[b], RANK_2025[a]

TOTAL = len(ORDER_2025)


def _has_batchim(word: str) -> bool:
    """한글 단어의 마지막 글자에 받침이 있는지 판별한다(비한글은 받침 없음 처리)."""
    last = word[-1]
    if "가" <= last <= "힣":
        return (ord(last) - 0xAC00) % 28 != 0
    return False


def _neun(word: str) -> str:
    return "은" if _has_batchim(word) else "는"


def _i(word: str) -> str:
    return "이" if _has_batchim(word) else "가"


def tier_ko(rank: int) -> str:
    return ["최상위권", "상위권", "중위권", "중하위권"][min((rank - 1) // 12, 3)]


def tier_en(rank: int) -> str:
    return ["top tier", "upper tier", "mid tier", "lower-mid tier"][
        min((rank - 1) // 12, 3)
    ]


def neighbors(en: str, ranks: dict) -> tuple:
    """순위 기준 바로 위/아래 도시의 영어명을 반환한다."""
    r = ranks[en]
    above = next((o for o in ranks if ranks[o] == r - 1), None)
    below = next((o for o in ranks if ranks[o] == r + 1), None)
    return above, below


def summary_ko(en: str) -> dict:
    kr, r, p = CITY_KR[en], RANK_2025[en], RANK_2024[en]
    d = p - r
    if d > 0:
        s3 = f"전년도 {p}위에서 {d}계단 상승했습니다."
    elif d < 0:
        s3 = f"전년도 {p}위에서 {abs(d)}계단 하락했습니다."
    else:
        s3 = f"전년과 동일하게 {r}위를 유지했습니다."
    above, below = neighbors(en, RANK_2025)
    if above and below:
        bk = CITY_KR[below]
        s4 = f"순위가 인접한 도시로는 바로 위 {CITY_KR[above]}, 바로 아래 {bk}{_i(bk)} 있습니다."
    elif below:
        s4 = f"{kr}{_neun(kr)} 평가 도시 가운데 1위이며, 바로 아래 순위는 {CITY_KR[below]}입니다."
    else:
        s4 = f"{kr}{_neun(kr)} 평가 도시 가운데 가장 낮은 순위로, 바로 위는 {CITY_KR[above]}입니다."
    return {
        "cityKR": kr,
        "cityEN": en,
        "Summary1": f"이 도시 리포트 샘플에서 {kr}의 2025년 종합 순위는 {r}위입니다.",
        "Summary2": f"{kr}{_neun(kr)} 세계 주요 도시 가운데 하나로, 이 샘플 리포트의 평가 대상입니다.",
        "Summary3": s3,
        "Summary4": s4,
        "Summary5": f"종합적으로 {kr}{_neun(kr)} 평가 대상 {TOTAL}개 도시 가운데 {tier_ko(r)}에 속합니다.",
    }


def summary_en(en: str) -> dict:
    r, p = RANK_2025[en], RANK_2024[en]
    d = p - r
    if d > 0:
        s3 = f"It rose {d} place(s) from {p} the previous year."
    elif d < 0:
        s3 = f"It fell {abs(d)} place(s) from {p} the previous year."
    else:
        s3 = f"It held the same rank of {r} as the previous year."
    above, below = neighbors(en, RANK_2025)
    if above and below:
        s4 = f"Its rank neighbours are {above} just above and {below} just below."
    elif below:
        s4 = f"{en} ranks 1st overall; the city just below it is {below}."
    else:
        s4 = f"{en} holds the lowest rank; the city just above it is {above}."
    return {
        "cityKR": CITY_KR[en],
        "cityEN": en,
        "Summary1": f"In this sample city report, {en} holds overall rank {r} for 2025.",
        "Summary2": f"{en} is one of the world's major cities and a subject of this sample report.",
        "Summary3": s3,
        "Summary4": s4,
        "Summary5": f"Overall, {en} sits in the {tier_en(r)} among the {TOTAL} evaluated cities.",
    }


def similar_record(en: str, ranks: dict) -> dict:
    """해당 연도 순위에서 가장 가까운 5개 도시(순위가 비슷한 도시)를 만든다."""
    me = ranks[en]
    others = sorted(
        (o for o in ranks if o != en),
        key=lambda o: (abs(ranks[o] - me), ranks[o]),
    )[:5]
    rec = {"cityKR": CITY_KR[en], "cityEN": en}
    for i, o in enumerate(others, start=1):
        rec[f"top{i}KR"] = CITY_KR[o]
        rec[f"top{i}EN"] = o
        rec[f"top{i}Rank"] = ranks[o]
    return rec


def write(name: str, data: list) -> None:
    path = OUT_DIR / name
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  {name}: {len(data)} records")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"샘플 데이터 생성 → {OUT_DIR}")
    write("summary_ko.json", [summary_ko(en) for en in ORDER_2025])
    write("summary_en.json", [summary_en(en) for en in ORDER_2025])
    write(
        "simillar_2024.json",
        [similar_record(en, RANK_2024) for en in sorted(RANK_2024, key=RANK_2024.get)],
    )
    write(
        "simillar_2025.json",
        [similar_record(en, RANK_2025) for en in ORDER_2025],
    )
    print("완료.")


if __name__ == "__main__":
    main()
