# 출처 및 확인 상태
확인일 2026-12-13. 공개 자료를 AI가 재확인했으며 사용자가 직접 확인했다는 기록은 아직 아니다. 가격·기능은 바뀔 수 있으므로 최종 반영 시 직접 확인하고 05/08에 출처·확인일을 적는다.
| ID | 출처 | 확인 내용 |
|---|---|---|
| S1 | https://www.reviewnote.kr/ | 리뷰노트 대행 운영/검수/보고서 |
| S2 | https://apps.apple.com/kr/app/리뷰노트/id6478379551 | 공급자 앱 설명 무료 모집/리뷰 수집 |
| S3 | https://www.reviewnote.co.kr/terms/term | 직접/별도 대행 계약 및 포인트 조건 |
| S4 | https://modan.kr/biz/pricing | 무료·PRO 요금, AI 미션 가이드·리뷰 수집/보고서 |
| S5 | https://chvu.co.kr/newPriceInfo | VAT 별도 개별·월정액 요금 및 리워드 조건 |
| S6 | https://biz.revu.net/direct ; https://biz.revu.net/news/revu-direct | 레뷰 다이렉트 AI 캠페인·보고서 |
| S7 | https://help-review.cre.ma/hc/ko/articles/9882411704601 | AI 리뷰 분석 |
| S8 | https://help-review.cre.ma/hc/ko/articles/64906267779865 | AI 추천 키워드 작성 지원 |
| S9 | https://help-review.cre.ma/hc/ko/articles/61532546374169 | 작성창 및 사진 분석 |
| S10 | https://www.law.go.kr/admRulInfoP.do?admRulSeq=2100000280130 | 추천·보증 표시광고 심사지침 |
| S11 | https://supabase.com/pricing | Free plan 존재, 정확한 계정 한도·Auth 조건 직접 확인 필요 |
| S12 | https://developers.cloudflare.com/workers/platform/pricing/ | Workers 무료 요청/CPU 한도 및 유료 전환 조건, 배포 동작 미확인 |
| S13 | https://posthog.com/pricing | 분석 월 100만 이벤트 및 Feature Flag 월 100만 요청 무료 안내, 실제 계정/전송 범위 미확인 |
| S14 | https://docs.github.com/en/actions/concepts/billing-and-usage | 공개 표준 runner 무료, private 실제 계정 한도/청구 조건 확인 필요 |
| S15 | https://ollama.com/pricing ; https://ollama.com/search?c=local | 로컬 실행 제공, 선택할 모델의 라이선스·성능/실제 실행 미확인 |
| S16 | https://ai.google.dev/pricing ; https://openai.com/api/pricing/ | 외부 API 대안 가격 확인 경로, 실제 모델/토큰 미선정이라 비용 미산정 |

내부 자료: I8-review.zip 원본 docs/prd 12개, design/official/00 과제명세·01 채점루브릭, V1 SKILL.md, evals/cases/I3-S01-demandlab.md(기준 코드 검토 요약), I3-S01-independent-review.md. 원본 파일 해시 별도. 인터뷰 문서 `리뷰마케팅_7명.docx` 및 채팅의 사용자 후속 확인, 로컬 collected-evidence 원본 보존. 최신 v0.3은 Codex 보고만 확인. 실제 사용자 직접 가격 검증/실험/승인과 AI 검색을 구분한다.

## 2026-12-16 가격 재조회

위 표는 2026-12-13 기록으로 그대로 둔다. S11~S16의 가격·조건은 AI가 2026-12-16 공식 페이지에서 다시 조회했고 결과는 [08 §5](../../docs/prd/08-tech-stack.md)에 있다. S16의 OpenAI 주소에는 API 토큰 단가가 없어 https://developers.openai.com/api/docs/pricing 으로 바꿨고, `gemma3:4b`의 크기와 라이선스는 https://ollama.com/library/gemma3:4b 에서 확인했다. 사용자는 같은 날 서비스 7개(Ollama, Supabase, Cloudflare Workers, PostHog, GitHub Actions, Gemini API, OpenAI API)의 가격 페이지를 직접 열어 08 §5의 가격·무료 이용 조건과 일치함을 확인했다. 그 밖의 시장 자료(S1~S10)는 이 확인에 포함되지 않는다.
