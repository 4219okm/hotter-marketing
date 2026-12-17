#!/usr/bin/env node
// 스레드 장기 토큰 갱신 (60일 유효, 발급 24시간 이후부터 갱신 가능)
// 사용: THREADS_ACCESS_TOKEN=... node refresh-token.mjs   → 새 토큰을 표준출력으로 내보냄
const TOKEN = process.env.THREADS_ACCESS_TOKEN;
if (!TOKEN) { console.error('THREADS_ACCESS_TOKEN 이 필요해요.'); process.exit(1); }
const url = `https://graph.threads.com/refresh_access_token?grant_type=th_refresh_token&access_token=${encodeURIComponent(TOKEN)}`;
const res = await fetch(url);
const json = await res.json();
if (!res.ok || !json.access_token) { console.error('갱신 실패:', JSON.stringify(json)); process.exit(1); }
console.error(`갱신 완료. 유효기간 ${Math.round(json.expires_in / 86400)}일`);
process.stdout.write(json.access_token);
