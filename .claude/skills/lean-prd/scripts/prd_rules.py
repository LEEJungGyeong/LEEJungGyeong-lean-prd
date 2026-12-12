"""prd_rules.py — validate_prd.py 자체 규칙 C01~C10 (과제 Part A-3 확장).

원본 기본 규칙(BASE_RULES)은 그대로 두고 CUSTOM_RULES로만 추가한다.
모든 규칙은 Markdown 표·목록의 **형식과 문자열 대조**만 한다. 가설이 정말 위험한지,
지표가 가설을 타당하게 측정하는지 같은 의미 판단은 하지 않는다(사람/AI 평가 몫).

규칙 표 (목적 / 입력 / 실패 조건 / 관련 평가 기준) — 상세는 docs/validator-rules.md

| ID  | 목적 | 실패 조건 요약 | 평가 기준 |
|-----|------|----------------|-----------|
| C01 | 05 §2 지표 표 8열 규격 | 헤더 8열 불일치, 행 8칸 아님, 필수 칸 공란 | 05 템플릿, Q04b |
| C02 | H/M/E/MS/P/T 정의 유일성·참조 무결성 | 중복 정의, 정의 없는 ID 참조 | HF03, Q08a, D04/D05a/D11a |
| C03 | 가설 상태별 참조 규칙 | 상태 표시 없음, 활성 H의 M/E/MS 경로 누락, 기각 H를 현재 In/스토리/진행 MS에 연결 | HF03, Q08a, D05b, REV-04 |
| C04 | 판정 지표 계약 필수 필드·형식 | 계약 블록/필드 누락, 경계 형식·방향·범위 오류 | Q04b, Q04c, D07b, D17(계획 측) |
| C05 | 문서 간 임계값·단위·방향 일치 | 03/05/06/09/10/00 값·단위·연산자 불일치 | HF04, Q04c, D06, D07 |
| C06 | 실험 블록 필수 필드 | 대상/최소 인원/관찰 수/결합/무효 조건 누락, 결합 집합 오류, 세그먼트 불일치 | Q06a, Q06c, D08(계획 측), D20(계획 측) |
| C07 | MVP In/Out = 04 Must/Won't | 집합 불일치, In 행 H# 없음(측정 장치 포함) | Q05b, Q08c, D04a, D10a |
| C08 | 이벤트 ↔ 지표 연결 | 04/05 이벤트 이름·속성 불일치, snake_case 아님, 판정 지표의 수집 경로 없음 | Q08c, D10b |
| C09 | 과거 이력 보존 (--base 지정 시) | 과거 Cycle 블록·검토 메모·요약 행·가설/실험/지표 ID 삭제·변경 | HF08, D22 |
| C10 | Pivot 트리거 구조 (I2.1 IR12) | 대상 M#·연산자·임계값·'N사이클 연속'·연결 P# 중 누락, 정의 없는 M#/P# | Q08a, IR12 |
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

OPTIONS: dict = {"base": None}

FILES = [
    "00-overview.md", "01-problem-and-hypotheses.md", "02-target-customer.md",
    "03-solution-and-mvp.md", "04-requirements.md", "05-metrics.md",
    "06-experiment-plan.md", "07-team.md", "08-tech-stack.md",
    "09-milestones.md", "10-risks-and-pivot.md", "11-bml-log.md",
]

# 원본 \bH\d+\b 는 'H4는'처럼 한글 조사가 붙으면 못 잡는다(파이썬 \w 에 한글 포함).
# 자체 규칙은 ASCII 경계만 쓴다.
def id_re(prefix: str) -> re.Pattern:
    return re.compile(rf"(?<![A-Za-z0-9_]){prefix}(\d+)(?![0-9A-Za-z_])")

ID_PATTERNS = {p: id_re(p) for p in ("MS", "H", "M", "E", "P", "T")}

OPS = {"≥": "gte", ">=": "gte", "≤": "lte", "<=": "lte", "<": "lt", ">": "gt"}
OP_SYM = {"gte": "≥", "lte": "≤", "lt": "<", "gt": ">"}
UNITS = ("%", "분", "초", "시간", "명", "건", "회", "점", "원", "일")
NUM = r"-?\d+(?:\.\d+)?"
THRESH_RE = re.compile(rf"^\s*(≥|>=|≤|<=|<|>)?\s*({NUM})\s*({'|'.join(UNITS)})?")
OP_NUM_RE = re.compile(rf"(≥|>=|≤|<=|<|>)\s*({NUM})\s*({'|'.join(UNITS)})?")

STATUS_RE = re.compile(r"^\[(활성|보류|검증됨: Cycle \d+|기각: Cycle \d+)\]")
CONTRACT_KEYS = [
    "계산식", "단위", "관찰 단위", "대상 세그먼트", "측정 기간", "허용값 범위",
    "중복·결측 처리", "집계 방식", "통과 경계", "실패 경계", "비교 방향",
    "경계 근거", "증거 성격", "수집 방법",
]
OBS_UNITS = {"participant", "review", "item", "session"}
EXPERIMENT_KEYS = ["대상 세그먼트", "최소 참여자", "최소 관찰 수", "결합 규칙", "무효 조건"]
METRIC_HEADER = ["ID", "단계", "지표", "정의 (계산식)", "기준값", "목표 (MVP)", "목표 근거", "검증 가설"]
AARRR = {"Acquisition", "Activation", "Retention", "Revenue", "Referral"}
EMPTY = {"", "—", "-"}


# ---------------------------------------------------------------------------
# 공통 파서
# ---------------------------------------------------------------------------

def read(prd: Path, name: str) -> str:
    p = prd / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def strip_noise(text: str) -> str:
    """HTML 주석과 코드 펜스(mermaid 등)를 제거."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)


def section(text: str, heading: str) -> str:
    level = heading.split(" ")[0]
    out, inside = [], False
    for line in text.splitlines():
        if line.strip() == heading:
            inside = True
            continue
        if inside and line.startswith(level + " "):
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def split_cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(text: str) -> list[dict]:
    """연속된 '|' 줄을 하나의 표로 묶는다. 원본 table_rows는 섹션의 모든 표를 하나로 합쳐 두 번째 표의 헤더를 데이터로 읽는다."""
    out, cur = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            cur.append(line)
            continue
        if cur:
            rows = [split_cells(l) for l in cur]
            body = [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c)]
            out.append({"header": rows[0], "rows": body})
            cur = []
    return out


def ids(prefix: str, text: str) -> list[str]:
    return [prefix + m.group(1) for m in ID_PATTERNS[prefix].finditer(text)]


def clean(cell: str) -> str:
    return re.sub(r"[`*]", "", cell).strip()


def parse_threshold(cell: str, default_op: str | None):
    """'≥ 70%' / '70%' / '≤ 10분' → (op, Decimal, unit) 또는 None."""
    m = THRESH_RE.match(clean(cell))
    if not m:
        return None
    op = OPS.get(m.group(1)) if m.group(1) else default_op
    if op is None:
        return None
    try:
        return (op, Decimal(m.group(2)), m.group(3) or "")
    except InvalidOperation:
        return None


def fmt(t) -> str:
    return f"{OP_SYM[t[0]]} {t[1]}{t[2]}" if t else "(해석 불가)"


def metric_mentions(text: str):
    """줄 단위로 'M# … op 값단위' 언급을 찾는다. 사이에 다른 M#가 끼면 뒤 것에 귀속."""
    out = []
    for line in strip_noise(text).splitlines():
        hits = list(ID_PATTERNS["M"].finditer(line))
        for i, h in enumerate(hits):
            end = hits[i + 1].start() if i + 1 < len(hits) else len(line)
            seg = line[h.end():end]
            seg = seg.split("|")[0]
            m = OP_NUM_RE.search(seg)
            if not m or m.start() > 30:
                continue
            out.append(("M" + h.group(1), (OPS[m.group(1)], Decimal(m.group(2)), m.group(3) or ""), line.strip()))
    return out


def parse_trigger(cond: str) -> dict:
    """10 §2 트리거 조건 'M1 < 50% 이 2사이클 연속' / 'M1 회색 이 2사이클 연속' → 구조 (I2.1 IR08·IR12).
    키: metric, op(lt/gt/…), value(Decimal), unit, grey(bool), consecutive(int). 읽지 못한 키는 없음."""
    out: dict = {}
    c = strip_noise(clean(cond))
    mids = [m.group(0) for m in ID_PATTERNS["M"].finditer(c)]
    if mids:
        out["metric"] = mids[0]
    ms = metric_mentions(c)
    if ms:
        out["op"], out["value"], out["unit"] = ms[0][1]
    out["grey"] = "회색" in c
    m = re.search(r"(\d+)\s*사이클\s*연속", c)
    if m:
        out["consecutive"] = int(m.group(1))
    return out


def kv_lines(text: str) -> dict[str, str]:
    """'- 키: 값' 목록을 dict로 (키의 ** 제거)."""
    out = {}
    for line in text.splitlines():
        m = re.match(r"^\s*-\s*\**([^:*]+?)\**\s*:\s*(.*)$", line)
        if m:
            out.setdefault(m.group(1).strip(), m.group(2).strip())
    return out


def blocks(text: str, pattern: str) -> list[tuple[str, str, str]]:
    """'### ' 헤딩 블록 → [(id, heading_line, body)]."""
    parts = re.split(r"^(### .*)$", text, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        m = re.match(pattern, parts[i])
        if m:
            out.append((m.group(1), parts[i], parts[i + 1]))
    return out


# ---------------------------------------------------------------------------
# PRD 모델 (Markdown에서 읽은 최소 구조)
# ---------------------------------------------------------------------------

class Prd:
    def __init__(self, prd: Path):
        self.dir = prd
        self.t = {n: read(prd, n) for n in FILES}
        t01 = section(self.t["01-problem-and-hypotheses.md"], "## 3. 가설 목록")
        self.h_rows = []
        for tb in tables(t01):
            for row in tb["rows"]:
                if row and re.fullmatch(r"H\d+", row[0]):
                    self.h_rows.append(row)
        self.status = {}
        for row in self.h_rows:
            m = STATUS_RE.match(row[2]) if len(row) > 2 else None
            self.status.setdefault(row[0], (m.group(1).split(":")[0] if m else None))
        self.active = {h for h, s in self.status.items() if s == "활성"}
        self.rejected = {h for h, s in self.status.items() if s == "기각"}

        t05 = section(self.t["05-metrics.md"], "## 2. AARRR 지표")
        tbs = tables(t05)
        self.metric_table = tbs[0] if tbs else {"header": [], "rows": []}
        self.m_rows = [r for r in self.metric_table["rows"] if r and re.fullmatch(r"M\d+", r[0])]
        self.contracts = {}
        for mid, _h, body in blocks(t05, r"^### (M\d+) 판정 지표 계약\s*$"):
            self.contracts.setdefault(mid, kv_lines(body))
        # 활성 가설에 연결된 판정 지표
        self.decision = []
        for r in self.m_rows:
            if len(r) >= 8 and set(ids("H", r[7])) & self.active:
                self.decision.append(r[0])

        t06 = self.t["06-experiment-plan.md"]
        self.e_blocks = blocks(section(t06, "## 2. 실험 설계"), r"^### (E\d+(?:-r\d+)?)\b")
        self.e_prio = []
        for tb in tables(section(t06, "## 1. 실험 우선순위")):
            self.e_prio += [r for r in tb["rows"] if r and re.fullmatch(r"E\d+(?:-r\d+)?", r[0])]
        self.judge = []
        for tb in tables(section(t06, "## 3. 판단 기준")):
            self.judge += [r for r in tb["rows"] if len(r) >= 4 and re.fullmatch(r"E\d+(?:-r\d+)?", r[0])]

        self.schedule = []
        for tb in tables(section(t06, "## 4. 일정과 샘플")):
            self.schedule += [r for r in tb["rows"] if len(r) >= 3 and re.fullmatch(r"E\d+(?:-r\d+)?", r[0])]
        self.ms_blocks = blocks(section(self.t["09-milestones.md"], "## 2. 마일스톤 상세"), r"^### (MS\d+)\b")
        t10 = self.t["10-risks-and-pivot.md"]
        self.t_rows = [r for tb in tables(section(t10, "## 2. Pivot 트리거")) for r in tb["rows"] if r and re.fullmatch(r"T\d+", r[0])]
        self.p_rows = [r for tb in tables(section(t10, "## 3. 사전 정의된 Pivot 옵션")) for r in tb["rows"] if r and re.fullmatch(r"P\d+", r[0])]

    def contract_thresholds(self, mid: str):
        c = self.contracts.get(mid, {})
        return parse_threshold(c.get("통과 경계", ""), None), parse_threshold(c.get("실패 경계", ""), None)


def needs(prd: Path, r, tag: str, names: list[str]) -> bool:
    missing = [n for n in names if not (prd / n).exists()]
    if missing:
        r.warn(f"[{tag}] 입력 파일 없음({', '.join(missing)}) → 이 규칙 생략")
        return False
    return True


# ---------------------------------------------------------------------------
# 규칙
# ---------------------------------------------------------------------------

def rule_c01_metric_table(prd: Path, r) -> None:
    """05 §2 AARRR 지표 표가 템플릿의 8열 규격을 지키는지."""
    if not needs(prd, r, "C01", ["05-metrics.md"]):
        return
    p = Prd(prd)
    hdr = [clean(c) for c in p.metric_table["header"]]
    if hdr != METRIC_HEADER:
        r.fail(f"[C01] 05 §2 지표 표 헤더가 8열 규격과 다름 → {hdr} (기대 {METRIC_HEADER})")
    for row in p.metric_table["rows"]:
        if len(row) != 8:
            r.fail(f"[C01] 05 §2 '{row[0] if row else '?'}' 행이 {len(row)}칸 — 8칸이어야 함")
            continue
        if not re.fullmatch(r"M\d+", row[0]):
            r.fail(f"[C01] 05 §2 ID 칸이 M# 형식이 아님 → '{row[0]}'")
        for i in (1, 2, 3, 5):
            if row[i] in EMPTY:
                r.fail(f"[C01] 05 §2 {row[0]}: '{METRIC_HEADER[i]}' 칸이 비어 있음")
        if row[1] not in AARRR:
            r.warn(f"[C01] 05 §2 {row[0]}: 단계 '{row[1]}'가 AARRR 이름이 아님")
    r.ok("[C01] 지표 표 8열 규격 검사 완료")


def rule_c02_id_integrity(prd: Path, r) -> None:
    """ID 정의 유일성과 정의 없는 ID 참조."""
    if not needs(prd, r, "C02", ["01-problem-and-hypotheses.md", "05-metrics.md", "06-experiment-plan.md", "09-milestones.md", "10-risks-and-pivot.md"]):
        return
    p = Prd(prd)
    defs = {
        "H": [row[0] for row in p.h_rows],
        "M": [row[0] for row in p.m_rows],
        "E": [re.sub(r"-r\d+$", "", e) for e, _h, _b in p.e_blocks],
        "MS": [m for m, _h, _b in p.ms_blocks],
        "P": [row[0] for row in p.p_rows],
        "T": [row[0] for row in p.t_rows],
    }
    where = {"H": "01 §3", "M": "05 §2", "E": "06 §2", "MS": "09 §2", "P": "10 §3", "T": "10 §2"}
    for k, lst in defs.items():
        dup = sorted({x for x in lst if lst.count(x) > 1})
        if dup:
            r.fail(f"[C02] {where[k]}: {k}# 중복 정의 → {', '.join(dup)}")
        if not lst:
            r.fail(f"[C02] {where[k]}: {k}# 정의를 찾지 못함")
    for name in FILES:
        text = strip_noise(p.t[name])
        for k in defs:
            unknown = sorted(set(ids(k, text)) - set(defs[k]), key=lambda x: int(re.sub(r"\D", "", x)))
            if unknown:
                r.fail(f"[C02] {name}: 정의되지 않은 {k}# 참조 → {', '.join(unknown)} (정의 위치 {where[k]})")
    for row in p.e_prio:
        if re.sub(r"-r\d+$", "", row[0]) not in defs["E"]:
            r.fail(f"[C02] 06 §1: {row[0]} 실험 블록(06 §2)이 없음")
    r.ok("[C02] ID 정의·참조 무결성 검사 완료")


def rule_c03_hypothesis_status(prd: Path, r) -> None:
    """상태 표시와 상태별 참조 규칙. 활성 H는 M/E/MS 경로 필수, 기각 H는 현재 범위에 연결 금지(이력은 허용)."""
    if not needs(prd, r, "C03", ["01-problem-and-hypotheses.md", "03-solution-and-mvp.md", "04-requirements.md", "05-metrics.md", "06-experiment-plan.md", "09-milestones.md"]):
        return
    p = Prd(prd)
    for row in p.h_rows:
        if len(row) < 3 or not STATUS_RE.match(row[2]):
            r.fail(f"[C03] 01 §3 {row[0]}: 가설 문장 앞 상태 표시 없음 — [활성]/[검증됨: Cycle N]/[기각: Cycle N]/[보류] 중 하나")
    if not p.active:
        r.fail("[C03] 01 §3: [활성] 가설이 없음")
    dec_h = {h for row in p.m_rows if len(row) >= 8 and any(ch.isdigit() for ch in row[5]) for h in ids("H", row[7])}
    e_h = {h for _e, head, _b in p.e_blocks for h in ids("H", head)}
    ms_h = {}
    for mid, _h, body in p.ms_blocks:
        kv = kv_lines(body)
        done = bool(re.search(r"완료|종료", kv.get("상태", "")))
        for h in ids("H", kv.get("검증 가설", "")):
            ms_h.setdefault(h, []).append((mid, done))
    for h in sorted(p.active):
        if h not in dec_h:
            r.fail(f"[C03] 활성 {h}: 05 §2에 숫자 목표가 있는 판정 지표가 없음")
        if h not in e_h:
            r.fail(f"[C03] 활성 {h}: 06 §2에 '### E# — {h} 검증' 실험 블록이 없음")
        if h not in ms_h:
            r.fail(f"[C03] 활성 {h}: 09 §2 마일스톤의 '검증 가설'에 없음")
    t03 = [row for tb in tables(section(p.t["03-solution-and-mvp.md"], "## 3. MVP 범위 (In / Out)")) for row in tb["rows"]]
    t04 = [row for tb in tables(section(p.t["04-requirements.md"], "## 1. 사용자 스토리")) for row in tb["rows"]]
    for h in sorted(p.rejected):
        for row in t03:
            if len(row) >= 3 and row[1].lower().startswith("in") and h in ids("H", row[2]):
                r.fail(f"[C03] 기각 {h}: 03 §3 In 항목 '{row[0]}'의 검증 가설로 연결됨")
        for row in t04:
            if len(row) >= 4 and h in ids("H", row[3]):
                r.fail(f"[C03] 기각 {h}: 04 §1 스토리 {row[0]}의 검증 가설로 연결됨")
        for mid, done in ms_h.get(h, []):
            if not done:
                r.fail(f"[C03] 기각 {h}: 09 {mid}의 검증 가설로 연결됨 (완료된 마일스톤이면 '- 상태: 완료' 표시)")
        for row in p.e_prio:
            if len(row) >= 5 and h in ids("H", row[1]) and not re.search(r"완료|중단|기각|종료", row[4]):
                r.fail(f"[C03] 기각 {h}: 06 §1 {row[0]} 상태가 '{row[4]}' — 완료/중단/기각/종료여야 함")
    r.ok(f"[C03] 가설 상태 검사 완료 (활성 {len(p.active)} · 기각 {len(p.rejected)})")


def rule_c04_metric_contract(prd: Path, r) -> None:
    """활성 가설의 판정 지표마다 05 §2 '### M# 판정 지표 계약' 블록과 필수 필드·형식."""
    if not needs(prd, r, "C04", ["01-problem-and-hypotheses.md", "05-metrics.md"]):
        return
    p = Prd(prd)
    for mid in p.decision:
        c = p.contracts.get(mid)
        if c is None:
            r.fail(f"[C04] {mid}: 05 §2 아래 '### {mid} 판정 지표 계약' 블록 없음")
            continue
        missing = [k for k in CONTRACT_KEYS if c.get(k, "") in EMPTY]
        if missing:
            r.fail(f"[C04] {mid} 계약: 필수 필드 누락·공란 → {', '.join(missing)}")
        unit = clean(c.get("단위", ""))
        ps, fl = p.contract_thresholds(mid)
        if not ps or not fl:
            r.fail(f"[C04] {mid} 계약: 통과/실패 경계 형식 오류 → 통과 '{c.get('통과 경계', '')}', 실패 '{c.get('실패 경계', '')}' (예: '≥ 70%', '< 50%')")
            continue
        for label, t in (("통과", ps), ("실패", fl)):
            if t[2] != unit:
                r.fail(f"[C04] {mid} 계약: {label} 경계 단위 '{t[2] or '없음'}' ≠ 단위 '{unit or '없음'}'")
        direction = c.get("비교 방향", "")
        if "높을수록" in direction:
            want = ("gte", "lt")
        elif "낮을수록" in direction:
            want = ("lte", "gt")
        else:
            want = None
            r.fail(f"[C04] {mid} 계약: 비교 방향은 '높을수록 좋음' 또는 '낮을수록 좋음' → '{direction}'")
        if want and (ps[0], fl[0]) != want:
            r.fail(f"[C04] {mid} 계약: 비교 방향 '{direction}'과 연산자 불일치 → 통과 {fmt(ps)}, 실패 {fmt(fl)} (기대 {OP_SYM[want[0]]} / {OP_SYM[want[1]]})")
        if ps[0] in ("gte", "lte") and fl[0] in ("lt", "gt"):
            if (ps[0] == "gte" and ps[1] < fl[1]) or (ps[0] == "lte" and ps[1] > fl[1]):
                r.fail(f"[C04] {mid} 계약: 통과·실패 경계가 겹침 → 통과 {fmt(ps)}, 실패 {fmt(fl)}")
            elif ps[1] == fl[1]:
                r.warn(f"[C04] {mid} 계약: 통과·실패 경계가 같아 회색 지대 없음 — 의도한 설계인지 확인")
        rng = re.match(rf"^\s*({NUM})\s*~\s*({NUM})", c.get("허용값 범위", ""))
        if not rng:
            r.fail(f"[C04] {mid} 계약: 허용값 범위 형식 오류 → '{c.get('허용값 범위', '')}' (예: 0~100)")
        else:
            lo, hi = Decimal(rng.group(1)), Decimal(rng.group(2))
            if lo >= hi:
                r.fail(f"[C04] {mid} 계약: 허용값 범위 최소 ≥ 최대")
            for label, t in (("통과", ps), ("실패", fl)):
                if not lo <= t[1] <= hi:
                    r.fail(f"[C04] {mid} 계약: {label} 경계 {t[1]}가 허용값 범위 {lo}~{hi} 밖")
        agg = c.get("집계 방식", "")
        if "manual_verified" in agg:
            r.warn(f"[C04] {mid} 계약: manual_verified — 분석기가 자동 계산하지 않음, 사람 대조 필요")
        elif not re.search(r"\b(proportion|mean|count)\b", agg):
            r.fail(f"[C04] {mid} 계약: 집계 방식은 proportion/mean/count 중 하나 → '{agg}'")
        elif re.search(r"\b(proportion|mean)\b", agg) and not re.search(r"\bper_(observation|participant)\b", agg):
            r.fail(f"[C04] {mid} 계약: proportion/mean은 가중 방식(per_observation/per_participant) 필요 → '{agg}'")
        ou = clean(c.get("관찰 단위", ""))
        if ou not in OBS_UNITS and not ou.startswith("custom:"):
            r.fail(f"[C04] {mid} 계약: 관찰 단위는 participant/review/item/session 또는 custom:<키> → '{ou}'")
    r.ok(f"[C04] 판정 지표 계약 검사 완료 ({len(p.decision)}개)")


def rule_c05_threshold_consistency(prd: Path, r) -> None:
    """같은 M#의 값·단위·비교 방향이 05 계약 = 05 표 목표 = 06 §3 = 03 §4 = 09 = 10 §2 = 00 인지."""
    if not needs(prd, r, "C05", ["05-metrics.md", "06-experiment-plan.md"]):
        return
    p = Prd(prd)
    checked = 0
    for mid in p.decision:
        ps, fl = p.contract_thresholds(mid)
        if not ps or not fl:
            continue  # C04가 보고
        row = next((x for x in p.m_rows if x[0] == mid), None)
        if row and len(row) >= 6:
            t = parse_threshold(row[5], "gte")
            if t != ps:
                r.fail(f"[C05] {mid}: 05 §2 목표 '{row[5]}' ≠ 계약 통과 경계 {fmt(ps)}" + (" (단위 불일치)" if t and t[2] != ps[2] else ""))
        rows06 = [x for x in p.judge if clean(x[1]) == mid]
        if not rows06:
            r.fail(f"[C05] {mid}: 06 §3 판단 기준 표에 행이 없음")
        for x in rows06:
            for label, cell, default, want in (("통과", x[2], "gte", ps), ("실패", x[3], "lt", fl)):
                t = parse_threshold(cell, default)
                if t != want:
                    why = " (단위 불일치)" if t and t[2] != want[2] else (" (비교 방향 불일치)" if t and t[0] != want[0] else "")
                    r.fail(f"[C05] {mid}: 06 §3 {x[0]} {label} '{cell}' → {fmt(t)} ≠ 05 계약 {fmt(want)}{why}")
        checked += 1
    scan = {
        "00-overview.md": p.t["00-overview.md"],
        "03-solution-and-mvp.md §4": section(p.t["03-solution-and-mvp.md"], "## 4. MVP 성공 기준"),
        "09-milestones.md": p.t["09-milestones.md"],
        "10-risks-and-pivot.md §2": section(p.t["10-risks-and-pivot.md"], "## 2. Pivot 트리거"),
    }
    for where, text in scan.items():
        for mid, t, line in metric_mentions(text):
            if mid not in p.decision:
                continue
            ps, fl = p.contract_thresholds(mid)
            if not ps or not fl:
                continue
            target = ps if t[0] == ps[0] else fl if t[0] == fl[0] else None
            if target is None:
                r.fail(f"[C05] {where}: {mid} {fmt(t)} — 계약의 비교 방향({fmt(ps)} / {fmt(fl)})과 연산자가 다름 → '{line[:60]}'")
            elif t != target:
                why = " (단위 불일치)" if t[2] != target[2] else ""
                r.fail(f"[C05] {where}: {mid} {fmt(t)} ≠ 05 계약 {fmt(target)}{why} → '{line[:60]}'")
    # 원본 rule_milestones의 숫자 검사는 'M2'의 2로도 통과한다(I2-F02) → 'M# 연산자 값'을 직접 요구
    for mid, _h, body in p.ms_blocks:
        cond = kv_lines(body).get("종료 조건", "")
        if not metric_mentions(cond):
            r.fail(f"[C05] 09 {mid}: 종료 조건에 'M# 연산자 값' 형식의 수치 기준이 없음 → '{cond[:50]}'")
    for row in p.t_rows:
        if len(row) < 2:
            continue
        ms = [m for m in metric_mentions(row[1]) if m[0] in p.decision]
        for mid, t, _line in ms:
            _ps, fl = p.contract_thresholds(mid)
            if fl and t[0] != fl[0]:
                r.fail(f"[C05] 10 §2 {row[0]}: 트리거 연산자 {OP_SYM[t[0]]}가 {mid} 실패 경계 {fmt(fl)}와 방향이 다름")
    r.ok(f"[C05] 문서 간 임계값·단위·방향 일치 검사 완료 ({checked}개 지표)")


def rule_c06_experiment_fields(prd: Path, r) -> None:
    """활성 가설 실험 블록의 대상·최소 인원·관찰 수·결합·무효 조건."""
    if not needs(prd, r, "C06", ["01-problem-and-hypotheses.md", "05-metrics.md", "06-experiment-plan.md"]):
        return
    p = Prd(prd)
    for eid, head, body in p.e_blocks:
        if not set(ids("H", head)) & p.active:
            continue
        kv = kv_lines(body)
        missing = [k for k in EXPERIMENT_KEYS if kv.get(k, "") in EMPTY]
        if missing:
            r.fail(f"[C06] 06 {eid}: 필수 줄 누락·공란 → {', '.join(missing)}")
        mp = kv.get("최소 참여자", "")
        if mp and not re.fullmatch(r"\d+", clean(mp).split()[0] if clean(mp) else ""):
            r.fail(f"[C06] 06 {eid}: 최소 참여자는 정수 → '{mp}'")
        elif mp and int(clean(mp).split()[0]) < 5:
            r.warn(f"[C06] 06 {eid}: 최소 참여자 {mp} < 5 — 분석기는 max(5, 계획 최소)를 적용")
        decision_ms = [clean(x[1]) for x in p.judge if re.sub(r"-r\d+$", "", x[0]) == re.sub(r"-r\d+$", "", eid) and clean(x[1]) in p.decision]
        if not decision_ms:
            r.fail(f"[C06] 06 {eid}: 06 §3에 이 실험의 판정 지표 행이 없음")
        mo = dict(re.findall(r"(M\d+)\s*=\s*(\d+)", kv.get("최소 관찰 수", "")))
        for mid in decision_ms:
            if mid not in mo:
                r.fail(f"[C06] 06 {eid}: 최소 관찰 수에 {mid}=<정수> 없음")
        comb = kv.get("결합 규칙", "")
        kind = re.search(r"\b(primary_guardrails|all|any)\b", comb)
        if not kind:
            r.fail(f"[C06] 06 {eid}: 결합 규칙은 all / any / primary_guardrails 중 하나 → '{comb}'")
        elif kind.group(1) == "primary_guardrails":
            pm = re.search(r"주지표\s*([^,)]*)", comb)
            gm = re.search(r"가드레일\s*([^)]*)", comb)
            pri = ids("M", pm.group(1)) if pm else []
            gua = ids("M", gm.group(1)) if gm else []
            if len(pri) != 1 or not gua or set(pri) & set(gua) or set(pri) | set(gua) != set(decision_ms):
                r.fail(f"[C06] 06 {eid}: primary_guardrails는 주지표 1개 + 가드레일 1개 이상이 판정 지표 {sorted(set(decision_ms))}를 중복 없이 정확히 구성해야 함 → '{comb}'")
        segs = set(re.findall(r"(?<![A-Za-z0-9_])C\d+(?!\d)", kv.get("대상 세그먼트", "")))
        for mid in decision_ms:
            cseg = set(re.findall(r"(?<![A-Za-z0-9_])C\d+(?!\d)", p.contracts.get(mid, {}).get("대상 세그먼트", "")))
            if segs and cseg and segs != cseg:
                r.fail(f"[C06] 06 {eid}: 대상 세그먼트 {sorted(segs)} ≠ 05 {mid} 계약 {sorted(cseg)}")
    r.ok("[C06] 실험 블록 필수 필드 검사 완료")


def _names(cell: str) -> set[str]:
    return {clean(x) for x in re.split(r"[,、]", cell) if clean(x) and clean(x) not in EMPTY}


def rule_c07_mvp_requirements(prd: Path, r) -> None:
    """03 In = 04 Must, 03 Out = 04 Won't, 모든 In 행에 H#(측정 장치·최소 동작 조건 포함)."""
    if not needs(prd, r, "C07", ["03-solution-and-mvp.md", "04-requirements.md"]):
        return
    p = Prd(prd)
    rows = [row for tb in tables(section(p.t["03-solution-and-mvp.md"], "## 3. MVP 범위 (In / Out)")) for row in tb["rows"] if len(row) >= 3]
    ins = {clean(x[0]) for x in rows if x[1].lower().startswith("in")}
    outs = {clean(x[0]) for x in rows if x[1].lower().startswith("out")}
    for x in rows:
        if x[1].lower().startswith("in") and not ids("H", x[2]):
            r.fail(f"[C07] 03 §3 In '{clean(x[0])}': 검증 가설 칸에 H# 없음 — 측정 장치·최소 동작 조건도 지원 H#를 적음")
    must, wont, found = set(), set(), False
    for tb in tables(section(p.t["04-requirements.md"], "## 4. 우선순위 (MoSCoW)")):
        for row in tb["rows"]:
            if len(row) < 2:
                continue
            found = True
            if clean(row[0]).startswith("Must"):
                must |= _names(row[1])
            elif clean(row[0]).startswith("Won"):
                wont |= _names(row[1])
    if not found:
        r.fail("[C07] 04 §4 MoSCoW 표를 찾지 못함")
    if ins != must:
        r.fail(f"[C07] 03 In ≠ 04 Must: 03에만 {sorted(ins - must)}, 04에만 {sorted(must - ins)}")
    if outs != wont:
        r.fail(f"[C07] 03 Out ≠ 04 Won't: 03에만 {sorted(outs - wont)}, 04에만 {sorted(wont - outs)}")
    r.ok("[C07] MVP ↔ 요구사항 일치 검사 완료")


def _events(text: str, name_col: int, prop_col: int, metric_col: int | None):
    out = {}
    for tb in tables(text):
        if not tb["header"] or "이벤트 이름" not in tb["header"][0]:
            continue
        for row in tb["rows"]:
            if len(row) <= max(prop_col, metric_col or 0):
                continue
            name = clean(row[name_col])
            props = {clean(x) for x in row[prop_col].split(",") if clean(x)}
            out[name] = (props, ids("M", row[metric_col]) if metric_col is not None else [])
    return out


def rule_c08_events_metrics(prd: Path, r) -> None:
    """04 §3 ↔ 05 §4 이벤트 이름·속성 일치, snake_case, 판정 지표의 수집 경로."""
    if not needs(prd, r, "C08", ["04-requirements.md", "05-metrics.md"]):
        return
    p = Prd(prd)
    e04 = _events(section(p.t["04-requirements.md"], "## 3. 비기능 요구사항"), 0, 2, None)
    e05 = _events(section(p.t["05-metrics.md"], "## 4. 측정 방법과 이벤트"), 0, 3, 1)
    if not e05:
        r.fail("[C08] 05 §4 이벤트 표를 찾지 못함")
    if set(e04) != set(e05):
        r.fail(f"[C08] 04/05 이벤트 이름 불일치: 04에만 {sorted(set(e04) - set(e05))}, 05에만 {sorted(set(e05) - set(e04))}")
    for n in sorted(set(e04) & set(e05)):
        if e04[n][0] != e05[n][0]:
            r.fail(f"[C08] 이벤트 {n}: 속성 불일치 04 {sorted(e04[n][0])} / 05 {sorted(e05[n][0])}")
    for n in sorted(set(e04) | set(e05)):
        if not re.fullmatch(r"[a-z][a-z0-9_]*", n):
            r.fail(f"[C08] 이벤트 이름 '{n}'이 snake_case가 아님")
    covered = {m for _props, ms in e05.values() for m in ms}
    for mid in p.decision:
        how = p.contracts.get(mid, {}).get("수집 방법", "")
        if mid not in covered and "수동" not in how:
            r.fail(f"[C08] {mid}: 05 §4 이벤트 표에 연결된 이벤트가 없고 계약 수집 방법에 '수동' 기록도 없음")
        for ev in re.findall(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b", how):
            if ev not in e05:
                r.fail(f"[C08] {mid} 계약 수집 방법의 이벤트 '{ev}'가 05 §4에 없음")
    r.ok("[C08] 이벤트 ↔ 지표 연결 검사 완료")


def _cycle_blocks(t11: str) -> dict[str, list[str]]:
    out, cur = {}, None
    for line in t11.splitlines():
        if line.startswith("## "):
            cur = line.strip() if line.startswith("## Cycle ") else None
            if cur:
                out[cur] = []
            continue
        if cur:
            out[cur].append(line.rstrip())
    for k in out:
        while out[k] and not out[k][-1].strip():
            out[k].pop()
    return out


def rule_c09_history(prd: Path, r) -> None:
    """--base <이전 PRD> 와 비교해 과거 기록이 삭제·변경되지 않았는지. 추가(정정 줄 포함)는 허용."""
    base = OPTIONS.get("base")
    if not base:
        r.ok("[C09] 이력 보존 검사 생략 — --base 미지정 (NOT_RUN)")
        return
    b, c = Prd(Path(base)), Prd(prd)
    bt, ct = _cycle_blocks(b.t["11-bml-log.md"]), _cycle_blocks(c.t["11-bml-log.md"])
    for head, lines in bt.items():
        if head not in ct:
            r.fail(f"[C09] 11: 과거 블록 삭제 또는 헤딩 변경 → '{head}'")
        elif ct[head][: len(lines)] != lines:
            first = next((i for i, (x, y) in enumerate(zip(lines, ct[head])) if x != y), min(len(lines), len(ct[head])))
            r.fail(f"[C09] 11 '{head}': 기존 줄 변경·삭제 (줄 {first + 1}) — 정정은 블록 끝에 새 줄로 추가")
    for label, heading in (("검토 메모", "## 검토 메모"), ("사이클 요약", "## 사이클 요약")):
        brows = [tuple(x) for tb in tables(section(b.t["11-bml-log.md"], heading)) for x in tb["rows"]]
        crows = {tuple(x) for tb in tables(section(c.t["11-bml-log.md"], heading)) for x in tb["rows"]}
        lost = [x for x in brows if x not in crows]
        if lost:
            r.fail(f"[C09] 11 {label}: 기존 행 {len(lost)}개 삭제·변경 → {' | '.join(lost[0])[:60]}")
    crow = {row[0]: row for row in c.h_rows}
    for row in b.h_rows:
        if row[0] not in crow:
            r.fail(f"[C09] 01 §3: 기존 가설 {row[0]} 삭제 — 기각돼도 행을 보존")
        elif b.status.get(row[0]) in ("기각", "검증됨") and crow[row[0]] != row:
            r.fail(f"[C09] 01 §3: 종결된 가설 {row[0]} 행이 변경됨")
    for label, bset, cset in (
        ("06 §2 실험", {e for e, _h, _b in b.e_blocks}, {e for e, _h, _b in c.e_blocks}),
        ("05 §2 지표", {x[0] for x in b.m_rows}, {x[0] for x in c.m_rows}),
    ):
        lost = sorted(bset - cset)
        if lost:
            r.fail(f"[C09] {label}: 기존 ID 삭제 → {', '.join(lost)}")
    r.ok(f"[C09] 이력 보존 검사 완료 (기준: {base})")


def rule_c10_pivot_triggers(prd: Path, r) -> None:
    """원본 rule_pivot_triggers_numeric는 'M2'의 숫자 2로도 통과한다(IR12) → 조건을 구조로 읽는다."""
    if not needs(prd, r, "C10", ["10-risks-and-pivot.md", "05-metrics.md"]):
        return
    p = Prd(prd)
    defined_p = {row[0] for row in p.p_rows}
    for row in p.t_rows:
        tid, cond = row[0], row[1] if len(row) > 1 else ""
        tr = parse_trigger(cond)
        miss = []
        if "metric" not in tr:
            miss.append("대상 지표 M#")
        if not tr["grey"] and "op" not in tr:
            miss.append("비교 연산자와 임계값(예 'M1 < 50%')")
        if "consecutive" not in tr:
            miss.append("연속 횟수('N사이클 연속')")
        pid = ids("P", row[2]) if len(row) > 2 else []
        if len(pid) != 1:
            miss.append("연결 옵션 P# 1개")
        if miss:
            r.fail(f"[C10] 10 §2 {tid}: 트리거 조건 '{cond[:40]}'에 {', '.join(miss)} 없음")
            continue
        if tr["metric"] not in {m[0] for m in p.m_rows}:  # 가설 상태와의 연결은 C03 담당(중복 보고 방지)
            r.fail(f"[C10] 10 §2 {tid}: {tr['metric']}가 05 §2에 정의되지 않음")
        if tr["consecutive"] < 1:
            r.fail(f"[C10] 10 §2 {tid}: 연속 횟수는 1 이상")
        if pid[0] not in defined_p:
            r.fail(f"[C10] 10 §2 {tid}: 연결 옵션 {pid[0]}가 §3에 없음")
    r.ok(f"[C10] Pivot 트리거 구조 검사 완료 ({len(p.t_rows)}개)")


CUSTOM_RULES = [
    rule_c01_metric_table,
    rule_c02_id_integrity,
    rule_c03_hypothesis_status,
    rule_c04_metric_contract,
    rule_c05_threshold_consistency,
    rule_c06_experiment_fields,
    rule_c07_mvp_requirements,
    rule_c08_events_metrics,
    rule_c09_history,
    rule_c10_pivot_triggers,
]
