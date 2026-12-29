#!/usr/bin/env node
// 핫터 스레드 자동 게시 스크립트 (Node 18+, 외부 패키지 없음)
//
// 환경변수
//   THREADS_ACCESS_TOKEN  장기 액세스 토큰 (필수, DRY_RUN 이면 없어도 됨)
//   THREADS_USER_ID       스레드 사용자 ID (없으면 "me" 사용)
//   IMAGE_BASE_URL        이미지가 올라가 있는 공개 주소 (예: https://www.hotter.kr/img/sns/)
//   DRY_RUN=1             실제로 올리지 않고 무엇을 올릴지만 출력
//
// 동작: posts.json 에서 아직 안 올린 첫 게시물을 골라 올리고 state.json 에 기록한다.
//       전부 올렸으면 처음부터 다시 돈다(같은 글이 최근 10개 안에 겹치지 않게).

import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const API = 'https://graph.threads.com/v1.0';
const TOKEN = process.env.THREADS_ACCESS_TOKEN || '';
const USER = process.env.THREADS_USER_ID || 'me';
const IMG = process.env.IMAGE_BASE_URL ? process.env.IMAGE_BASE_URL.replace(/\/?$/, '/') : '';
const DRY = !!process.env.DRY_RUN;

const sleep = ms => new Promise(r => setTimeout(r, ms));
const readJSON = async (f, d) => { try { return JSON.parse(await readFile(path.join(HERE, f), 'utf8')); } catch { return d; } };

async function call(endpoint, params) {
  const body = new URLSearchParams({ ...params, access_token: TOKEN });
  const res = await fetch(`${API}/${endpoint}`, { method: 'POST', body });
  const json = await res.json().catch(() => ({}));
  if (!res.ok || json.error) throw new Error(`${endpoint} 실패 (${res.status}): ${JSON.stringify(json.error || json)}`);
  return json;
}

function pickNext(posts, state) {
  const done = new Set(state.posted.map(p => p.id));
  let next = posts.find(p => !done.has(p.id));
  if (!next) { // 한 바퀴 다 돌았으면 가장 오래전에 올린 것부터 다시
    const recent = new Set(state.posted.slice(-10).map(p => p.id));
    const again = posts.filter(p => !p.once); // once: 공약처럼 한 번만 올릴 글
    next = again.find(p => !recent.has(p.id)) || again[0];
  }
  return next;
}

const posts = await readJSON('posts.json', []);
const state = await readJSON('state.json', { posted: [] });
const post = pickNext(posts, state);
if (!post) { console.log('posts.json 이 비어 있어요.'); process.exit(0); }

const len = [...post.text].length;
if (len > 500) throw new Error(`${post.id}: 글자 수 ${len}자 (스레드 제한 500자)`);
let imageUrl = post.image ? (post.image.startsWith('http') ? post.image : IMG + post.image) : null;
if (post.image && !IMG && !post.image.startsWith('http')) {
  console.log('IMAGE_BASE_URL 이 없어서 이미지 없이 글만 올려요.');
  imageUrl = null;
}

console.log(`[${new Date().toISOString()}] 게시 대상 ${post.id} (${len}자)${imageUrl ? ' + 이미지 ' + imageUrl : ''}\n---\n${post.text}\n---`);
if (DRY) { console.log('DRY_RUN: 실제로 올리지 않았어요.'); process.exit(0); }
if (!TOKEN) throw new Error('THREADS_ACCESS_TOKEN 이 필요해요.');

// 이미지 주소가 실제로 열리는지 먼저 확인 (비공개 저장소 등으로 404면 글만 올림)
if (imageUrl) {
  try {
    const r = await fetch(imageUrl, { method: 'HEAD' });
    if (!r.ok) { console.log(`이미지를 열 수 없어요 (${r.status}). 글만 올려요.`); imageUrl = null; }
  } catch (e) { console.log('이미지 확인 실패, 글만 올려요:', e.message); imageUrl = null; }
}
let container;
try {
  container = await call(`${USER}/threads`, imageUrl
    ? { media_type: 'IMAGE', image_url: imageUrl, text: post.text }
    : { media_type: 'TEXT', text: post.text });
} catch (e) {
  if (!imageUrl) throw e;
  console.log('이미지 게시 준비 실패, 글만 다시 시도해요:', e.message);
  container = await call(`${USER}/threads`, { media_type: 'TEXT', text: post.text });
}
console.log('컨테이너 생성:', container.id, '- 30초 기다린 뒤 게시해요.');
await sleep(30000);
const pub = await call(`${USER}/threads_publish`, { creation_id: container.id });
console.log('게시 완료:', pub.id);

state.posted.push({ id: post.id, media_id: pub.id, at: new Date().toISOString() });
await writeFile(path.join(HERE, 'state.json'), JSON.stringify(state, null, 2) + '\n');
