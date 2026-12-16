# 08. 기술 스택

| 제품 | 버전 | 최종 수정 | 관련 가설 |
|---|---|---|---|
| DemandLab | 0.5 | 2026-12-16 | 전체 |

선택 원칙: ① 2주 내 첫 사용자 도달 ② 분석 이벤트 심기 쉬움 ③ Feature Flag 가능 ④ 팀이 이미 아는 것 ⑤ 무료/종량제 시작

기존 스택(기준 커밋 `fc29a85` 요약 `[사용자 제공]`): TypeScript, React 19, Next.js App Router 형태, Vinext/Vite, Cloudflare Workers 구성, 브라우저 IndexedDB 저장, AI 제공자 코드 OpenAI·Ollama·Gemini. 이 스택을 그대로 유지한다. 신규 서비스 이용료는 월 0원 계획이다 `[사용자 제공 — 2026-12-16 승인한 향후 계획]`. 기존 PC·전력·인건비는 포함하지 않는다. 외부 서비스의 가격은 AI가 2026-12-16 공식 페이지에서 조회했고 사용자의 직접 확인은 아직 하지 않았다(§5).

## 1. 아키텍처 개요

```mermaid
flowchart LR
  OP[운영자 화면 공유 참여] -. 원격 동석 세션 .-> FE
  FE[기존 React 화면<br/>수행자 PC localhost] --> API[기존 API 라우트<br/>가이드 · 검수]
  API --> LLM[로컬 Ollama<br/>gemma3:4b 고정]
  FE --> DB[(브라우저 IndexedDB<br/>프로젝트 · 이벤트 로그)]
  DB --> CSV[이벤트 로그 CSV<br/>experiments/cycle-N]
  SHEET[로컬 기록 시트<br/>인터뷰 · 전송 확인] --> CSV
```

## 2. 계층별 스택

| 계층 | 선택 | 선택 근거 (MVP 관점) | 검토한 대안 | 월 비용 (예상) | 리스크 / 전환 조건 |
|---|---|---|---|---|---|
| 프론트엔드 | 기존 React 19 화면(Next.js App Router 형태, Vinext/Vite) + 측정 장치 3종 추가 | ④ 이미 구현·수행자가 TypeScript/React 수정 가능, ① 측정 장치 구축 추정 4h 및 별도 검증 후 E2(H2) 시작 가능 | 새 노코드 도구(Tally + 스프레드시트) — 검수 피드백을 만들 수 없어 H2 가설의 "DemandLab 피드백" 수용을 판정 못 해 기각 | 0원 — 로컬 실행, 유료 서비스 없음 | 기준 커밋 로컬 실행이 실패하면 E2 시작을 미루고 06 E2 무효 조건으로 기록 |
| 백엔드 / API | 기존 API 라우트(가이드 생성·검수)를 수행자 PC에서 로컬 실행 | ④ 기존 코드 재사용, ① 배포 없이 E2 세션 가능 | Cloudflare Workers 배포 — 기준 커밋 배포 동작 `[미확인]`, 단독 사용은 E2(H2)에 불필요해 기각 | 0원 — 로컬 실행 | 운영자 단독 사용이 필요해지면(E4 통과) 배포로 전환 |
| 데이터 | 기존 브라우저 IndexedDB + 이벤트 로그 CSV 내보내기 + 로컬 기록 시트 | ② 이벤트 4종을 코드 안에서 기록할 계획, ⑤ 0원, 리뷰 원문 외부 전송 없음 | 호스팅 DB(Supabase 등) — 원문을 외부에 저장해야 하고 Free 플랜은 프로젝트당 DB 500 MB, 1주 비활성 시 중지, 활성 프로젝트 2개(https://supabase.com/pricing, 2026-12-16 AI 조회), E1·E2 실험에 불필요해 기각 | 0원 | 세션 수가 늘어 CSV 수동 집계가 실험당 1h를 넘으면 재검토 |
| 인증 | MVP 단계는 인증 없음 — 수행자 PC 로컬 실행과 진행자 동석 세션이라 계정이 필요 없다 | ① 계정 구현 0h, E2(H2) 판정과 무관 | 이메일 매직 링크 인증 — 단독 사용 배포 전에는 쓸 사용자가 없어 기각 | 0원 | 운영자 단독 사용 배포 시 도입 (03 Out "계정·인증") |
| 호스팅 / 배포 | MVP 단계는 수행자 PC localhost 실행, 운영자는 원격 화면 공유로 참여 | ① 배포·도메인 작업 0h, ⑤ 0원 | 기존 Cloudflare Workers 구성 배포 — Workers Free 플랜은 요청 100,000건/일, 호출당 CPU 10ms(https://developers.cloudflare.com/workers/platform/pricing/, 2026-12-16 AI 조회), 배포 종단 간 동작 `[미확인]`이라 기각 | 0원 | E4(H4) 통과 후 단독 사용이 필요하고 무료 한도를 확인했을 때 전환 |
| 분석 · 실험 | 앱 내 로컬 이벤트 로그(IndexedDB) + CSV + 스프레드시트 집계 | ② E2 실험의 M2·M3 이벤트를 직접 기록, ⑤ 0원, 원문 외부 전송 없음 | PostHog — 외부 전송 동의 범위 확대 필요, Free 플랜은 분석 이벤트 월 100만 건, 프로젝트 1개, 보관 1년(https://posthog.com/pricing, 2026-12-16 AI 조회), 운영자 5명 규모에 과해 기각 | 0원 | 단독 사용 배포 후 운영자가 20명을 넘으면 재검토 |
| CI/CD | MVP 단계는 로컬 실행 점검 체크리스트(04 FR2)로 수동 확인 | ① 2주 안 배포가 없어 파이프라인 불필요 | GitHub Actions — 공개 저장소의 표준 GitHub-hosted runner 무료, 비공개는 플랜별 포함량 초과 시 과금(https://docs.github.com/en/actions/concepts/billing-and-usage, 2026-12-16 AI 조회). 기준 제품 저장소의 워크플로 실제 적용은 미확인, 배포가 없어 기각 | 0원 | 배포를 시작할 때 GitHub Actions 빌드·테스트 도입 |
| AI / LLM | 로컬 Ollama의 `gemma3:4b`, E2 동안 모델·프롬프트 버전 고정 | ④ DemandLab에서 이 모델로 리뷰 분석·가이드 생성·검수를 실제 실행한 기록이 있고([실행 보고서](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/LIVE_TEST_REPORT.md), 2026-11-04, 가상 데이터), 사용자가 실행과 적합성을 확인함. ⑤ 이용료 0원, H2 실험에서 리뷰 원문 외부 전송 없음 | Gemini API(Gemini 3.5 Flash-Lite) — 무료 구간이 있으나 입력 내용이 제품 개선에 쓰여 리뷰 원문에 맞지 않음. OpenAI API(gpt-6-luna) — 사용량만큼 과금. 둘 다 외부 전송 동의가 필요하고 기준 커밋의 실제 생성은 `[미확인]`이라 기각. 단가는 §5 | 0원 — 자기 PC에서의 실행은 이용료·횟수 제한 없음(https://ollama.com/pricing, 2026-12-16 AI 조회). PC·전력 제외 | 로컬 모델의 한국어 피드백 품질이 M3 실패 경계를 넘으면 P3 검토, 또는 비용 확인 후 호스팅 API 비교 |

### ADR-1: MS0~MS1 단계는 배포하지 않고 수행자 PC에서 로컬 실행

- 상황: 신규 서비스 이용료 월 0원, 주 8h, 마일스톤당 2주 계획 `[사용자 제공 — 2026-12-16 승인한 향후 계획]`. 기준 커밋의 배포 종단 간 동작과 호스팅 AI 실제 생성은 `[미확인]`이다(외부 대안의 공개 가격은 §2, §5). 리뷰 원문은 리뷰어가 쓴 글이라 외부 전송 범위를 최소화해야 한다.
- 결정: E2 실험은 수행자 PC의 localhost + 로컬 Ollama(`gemma3:4b`)로 운영하고 운영자는 원격 화면 공유로 참여한다. 배포·호스팅 AI는 03 Out.
- 결과: 배포·인증 작업이 0h가 되고 원문 외부 전송이 없다. 대신 운영자 단독 사용 행동(H4 가설의 자연스러운 반복)은 관찰할 수 없고 진행자 동석 편향이 생긴다(06 E2·E4 위협과 한계).
- 되돌릴 조건: E4(H4) 통과로 운영자 단독 사용이 필요해지고, Cloudflare Workers·호스팅 AI의 예상 사용량이 무료 한도 안인지 사용자가 공식 페이지에서 확인했을 때.

## 3. 분석 · 실험 · Feature Flag

- 이벤트 수집: 앱 내 로컬 이벤트 로그(IndexedDB) — `04-requirements.md` §3 이벤트 표 기준 4종
- Feature Flag: 초기 MVP에는 도입하지 않음 — 운영자 5명 동석 세션에서는 노출 비율을 나눌 필요가 없다. 도입 조건: 단독 사용 배포 후 피드백 문구·프롬프트를 A/B로 비교할 때(운영자 20명 이상). 그때 **PostHog Feature Flags**를 쓴다 — 분석 이벤트와 같은 도구이고 Free 플랜에 플래그 요청 월 100만 건이 포함된다(https://posthog.com/pricing, 2026-12-16 AI 조회)
- 일일 지표 수집: 도입하지 않음 — 실험 종료일에 CSV를 수동 집계한다. 도입 조건: 배포 후 매일 이벤트가 쌓일 때 GitHub Actions 지표 스크립트 검토
- 코호트: E2 세션 주차 기준, 리텐션은 MS2 시작부터 14일(M5)

## 4. 지금 하지 않을 것

| 하지 않을 것 | 다시 검토할 조건 |
|---|---|
| Cloudflare Workers 배포와 운영자 단독 사용 | E4(H4) 통과 + 예상 사용량이 무료 한도 안인지 확인 |
| Gemini·OpenAI 호스팅 API 실제 생성 | 사용자의 가격 직접 확인 + 운영자 외부 전송 동의 + 로컬 모델 품질 문제(M3) 확인 |
| 계정·인증 | 단독 사용 배포를 시작할 때 |
| 외부 제품 분석 도구(PostHog 등)와 Feature Flag | 단독 사용 운영자 20명 이상 |
| 경험 기반 초안 생성 기능 개선 | H3 검증 후, 진실성 입증 방법을 따로 설계할 때 |

## 5. 보관·복구와 출처 확인

04 §5의 세션 격리·로컬 암호화 백업·해시 검산·삭제 절차를 적용한다. 현재 인터뷰 증빙은 비식별 텍스트/CSV로 보존한다. 앱의 실제 복구 동작은 E2 시작 전 확인하며 실패 시 보류한다.

**`gemma3:4b` 실행 근거.** DemandLab 기준 커밋 `fc29a85`의 [LIVE_TEST_REPORT.md](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/LIVE_TEST_REPORT.md)는 2026-11-04 macOS 로컬 환경에서 가상 데이터로 연결 → 분석 → 가이드 → 검수 API가 모두 200을 반환하고, 리뷰 4건 분석과 검수 1건이 저장된 것을 기록했다. 이번에 다시 실행하지 않았다. 같은 보고서는 한계도 적고 있다: 이미 적힌 횟수·시간을 부족하다고 평가하거나 가상 제품 제공 문구를 알아보지 못한 사례가 있어, 응답 성공이 판단의 정확성을 뜻하지 않는다. 그래서 E2에 부적절 피드백 비율(M3)을 가드레일로 둔다. 이 기록은 기술 확인이며 고객 실험이 아니다. E2는 실행하지 않았다. E2 전에 남은 일은 모델 재검증이 아니라 측정 장치를 넣은 화면의 동작, 응답 시간, 저장 복구 확인이다.

**가격·조건 출처.** 모두 **AI가 2026-12-16 조회**했다. 표준 공개 조건이며 계정별 한도는 다를 수 있다. 가격은 USD, 세금 별도 여부는 확인하지 않았다.

| 서비스 | 적용 대상과 무료 구간 | 유료 단가·제한 | 출처 | 사용자 직접 확인 |
|---|---|---|---|---|
| Ollama | 자기 PC에서 실행, 사용량 제한 없음 | `gemma3:4b`: 3.4 GB, Gemma Terms of Use 적용 | [가격](https://ollama.com/pricing) · [모델](https://ollama.com/library/gemma3:4b) | 미완료 (모델 실행은 확인함) |
| Supabase | Free: DB 500 MB/프로젝트, 월 활성 사용자 50,000명 | 1주 비활성 시 중지, 활성 프로젝트 2개 | [가격](https://supabase.com/pricing) | 미완료 |
| Cloudflare Workers | Workers Free: 요청 100,000건/일 | 호출당 CPU 10ms. 유료는 월 최소 $5 | [가격](https://developers.cloudflare.com/workers/platform/pricing/) | 미완료 |
| PostHog | Free: 분석 이벤트 월 100만 건, 플래그 요청 월 100만 건 | 프로젝트 1개, 보관 1년 | [가격](https://posthog.com/pricing) | 미완료 |
| GitHub Actions | 공개 저장소의 표준 GitHub-hosted runner 무료 | 비공개 저장소는 플랜별 포함량 초과분 과금 | [안내](https://docs.github.com/en/actions/concepts/billing-and-usage) | 미완료 |
| Gemini API (Gemini 3.5 Flash-Lite) | 무료 구간 있음: 입력·출력 무료. 호출 한도는 이 페이지에 없음 `[미확인]` | Standard 100만 토큰당 입력 $0.30 · 출력 $2.50. 무료 구간의 내용은 제품 개선에 쓰이고 유료는 쓰이지 않음 | [가격](https://ai.google.dev/pricing) | 미완료 |
| OpenAI API (gpt-6-luna) | 무료 구간 안내 없음 | Standard 100만 토큰당 입력 $0.10 · 출력 $0.50 (입력 272,000 토큰까지). 그보다 길면 $0.20 · $0.75 | [가격](https://developers.openai.com/api/docs/pricing) | 미완료 |

Gemini·OpenAI는 비교용 대안이다. 표의 모델은 가격 비교를 위한 예시이며 도입을 정한 모델이 아니다. 도입하려면 그때 사용자가 가격을 직접 확인하고 토큰 사용량으로 월 비용을 계산한다. 이전 조회 기록은 [출처 등록부](../../review/i8-human-review-final/SOURCE-REGISTER.md)에 있다. 소표본에서는 모델·프롬프트·가이드 버전을 동일하게 기록한다.
