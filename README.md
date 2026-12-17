# hotter-marketing

> ⚠️ 임시 메모: Secrets 등록 후 이 블록을 지우고, 시험이 끝나면 앱 시크릿 재설정 + 토큰 재발급하세요.
>
> **Secrets**
> - `THREADS_ACCESS_TOKEN` = `THAAQUgLWQZCwJBYmE4TzNVRDhjZATg5ckRMNXUxaWI0MjY5TGZA6aG1HSFNhMmZACbjVfdlI1elg5TlpkcUthb1VSblZAYTW1QM3EtQkpSdXMxeU1LSGN4ZAndKZAUplQTdZAbE5WbTFYTE1ORjdiaDRwYzhISHNSZAldWMEJTVzNUSXRSc0hZAeVlEOTRVVEZAZAV0g4TzgZD`
> - `THREADS_USER_ID` = `30566077272995714`
>
> **Variables**
> - `IMAGE_BASE_URL` = `https://raw.githubusercontent.com/4219okm/hotter-marketing/main/site_src/static/img/sns/`
>
> **앱 시크릿** (GitHub에 등록하지 않아요, 참고용): `a314bc0fee6dbea196a1d9530b5fc3c6`

핫터(@hotter_kr) 스레드 자동 게시 봇. 화·목·토 오전 11:17(KST)에 `threads-bot/posts.json`의 글을 하나씩 올려요.

- Secrets: `THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`, (선택) `GH_PAT`
- Variables: (선택) `IMAGE_BASE_URL` — 비우면 글만 올라가요
- 수동 실행: Actions → threads-post → Run workflow

## 스레드 봇 설정
1. Settings → Secrets and variables → Actions → Secrets: `THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`
2. Variables: `IMAGE_BASE_URL` = `https://raw.githubusercontent.com/4219okm/hotter-marketing/main/site_src/static/img/sns/`
3. Settings → Actions → General → Workflow permissions → Read and write
4. 토큰 자동 갱신: Secrets에 `GH_PAT` (이 저장소 Secrets 읽기/쓰기 권한 fine-grained 토큰)
