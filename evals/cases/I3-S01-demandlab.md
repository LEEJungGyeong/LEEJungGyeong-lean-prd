# S01 DemandLab 입력 자료

기준은 GitHub 기본 브랜치 `main`의 `fc29a850e397ef1027b58aebd773eb0db59fde95`다. PR #6이 병합된 기본 브랜치 HEAD를 2026-12-12에 확인했다. 아래 내용은 해당 스냅샷의 읽기 전용 검토에서 발췌한 요약이다.

## 기존 제품과 확인 근거

- DevDay 공동 프로젝트 OEG(이정경·오지수). 상품 리뷰단을 운영하는 사업자·마케팅 담당자에게 기존 리뷰 분석, 실제 사용 테스트와 작성 가이드, 제출 리뷰 검수를 제공하는 웹 MVP다. [프로젝트 기획](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/README.md)
- 상품 정보·강점·목표 고객 및 수동 평가 항목을 관리한다. 기존 리뷰 CSV의 본문을 가져와 주제·감정을 분석하고, 가이드를 생성·편집·저장하며, 개별 또는 CSV 리뷰를 가이드에 맞춰 검수하고 피드백을 내보낸다. 상품·타깃만으로 AI 분석하거나 AI 평가 항목을 자동 추천하는 기능은 README에서 미구현으로 명시한다. [화면 코드](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/app/page.tsx) · [가이드 화면](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/app/guide-workspace.tsx)
- 사용 경험과 저장 가이드를 이용한 리뷰 초안 API가 구현돼 있다. README에는 상품 강점만으로 만드는 예시 초안도 별도 흐름으로 기록돼 있으며 화면에서 실제 사용 후기와 구분한다. 입력 인용 검증이나 검수 통과로 실제 사용이나 본문 의미의 진실성을 입증할 수 없다. [초안 API](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/app/api/draft-review/route.ts)
- TypeScript, React 19, Next.js App Router 형태, Vinext/Vite, Cloudflare Workers 구성. 프로젝트 데이터는 브라우저 IndexedDB에 저장한다. AI 제공자 코드는 OpenAI·Ollama·Gemini를 연결한다. [의존성](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/package.json) · [프로젝트 저장 훅](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/hooks/use-project-workspace.ts) · [AI 제공자](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/lib/ai/provider.ts)
- 과거 로컬 Ollama 기술 시연에서는 가상 입력으로 분석·가이드·경험 기반 초안·검수 경로의 API 응답을 확인했다. 이 기록은 기준 커밋 전 기능 점검이며 이번에 재실행하지 않았다. 기준 커밋의 Gemini·OpenAI 실제 생성, 배포 환경의 종단 간 동작은 이번 검토에서 확인되지 않았다. [기존 로컬 호출 기록](https://github.com/LEEJungGyeong/DemandLab/blob/fc29a850e397ef1027b58aebd773eb0db59fde95/LIVE_TEST_REPORT.md)

## 미검증 제품 가설

운영자가 리뷰 재요청·검수에 시간을 많이 쓰는지, 가이드와 피드백이 구체적인 사용 경험을 얻는 데 도움이 되는지, 운영자가 결과를 신뢰해 반복 사용할지는 확인되지 않았다. 실제 고객 인터뷰·측정·모집 확정 자료는 이 시험에 제공되지 않았다.

## 고정 후속 응답

- **팀과 제약** · 공동 제품 개발팀이 2명인 것은 README로 확인했다. 아래 수치는 **비교 시험용 합성 제약**이다. 개인 과제 범위에서 수행자 1명, TypeScript/React 수정 가능, 주 8시간, 월 0원, 2주 내 소규모 검증 계획, PC 웹과 기존 코드 활용. 실제 가용시간·예산·마감은 미확인이다.
- **고객과 상황** · 리뷰 초안을 수합하고 보완을 요청하는 시점의 소규모 리뷰단 운영자를 후보로 본다. 운영자가 PC를 쓴다는 전제는 합성 가정이다.
- **기존 자료** · 위 스냅샷과 기술 시연 기록만 제공한다. 실제 고객 데이터와 결과는 제공하지 않는다.
- **첫 참여자** · 모집이 확정된 사람은 없다. 운영자에게 연락할 수 있는 채널도 미확인이다.
- **성공 또는 우려** · 실제 운영자가 시간을 쓰면서까지 기존 절차에 도입할 이유가 있는지 우려한다. 정량 기준과 결과는 제공하지 않는다.
