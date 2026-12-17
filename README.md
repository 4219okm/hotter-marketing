# hotter-marketing


핫터(@hotter_kr) 스레드 자동 게시 봇. 화·목·토 오전 11:17(KST)에 `threads-bot/posts.json`의 글을 하나씩 올려요.

- Secrets: `THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`, (선택) `GH_PAT`
- Variables: (선택) `IMAGE_BASE_URL` — 비우면 글만 올라가요
- 수동 실행: Actions → threads-post → Run workflow

## 스레드 봇 설정
1. Settings → Secrets and variables → Actions → Secrets: `THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`
2. Variables: `IMAGE_BASE_URL` = `https://raw.githubusercontent.com/4219okm/hotter-marketing/main/site_src/static/img/sns/`
3. Settings → Actions → General → Workflow permissions → Read and write
4. 토큰 자동 갱신: Secrets에 `GH_PAT` (이 저장소 Secrets 읽기/쓰기 권한 fine-grained 토큰)

## 시험 모드 (실제 게시 끄기)
- 기본은 **시험 모드**예요. 실행해도 스레드에 올리지 않고, 실행 기록에 올릴 글만 보여줘요.
- 실제로 올리려면: Settings → Secrets and variables → Actions → Variables → `LIVE` = `true`
- 다시 끄려면 `LIVE` 변수를 지우거나 `false`로 바꾸면 돼요.
