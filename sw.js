/* 经方辩症 PWA · 离线缓存。仅供学习研究，不构成医疗建议。
   版本号由 src/inject_pwa.py 按缓存资源内容哈希自动生成，请勿手工修改。 */
const CACHE = 'jingfang-c5dd7674b497';
const CORE = [
  './',
  './index.html',
  './manifest.json',
  './version.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(CORE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k => k.startsWith('jingfang-') && k !== CACHE).map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('message', event => {
  if (event.data === 'SKIP_WAITING') self.skipWaiting();
});

// 联网时后台静默刷新缓存内容；断网时直接回缓存。
// 因此即使有人只改了页面而没重跑构建脚本，用户下次打开也能追到新内容。
function refresh(req) {
  return fetch(req).then(res => {
    if (res && res.status === 200) {
      const copy = res.clone();
      return caches.open(CACHE)
        .then(c => c.put(req, copy))
        .then(() => res, () => res);
    }
    return res;
  }).catch(() => null);
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate') {
    // stale-while-revalidate：立刻给缓存页面，后台更新，不阻塞首屏
    const net = refresh(req);
    event.waitUntil(net);
    event.respondWith(
      caches.match(req).then(hit =>
        hit || net.then(r => r || caches.match('./index.html'))
      )
    );
    return;
  }

  // 静态资源：缓存优先，未命中才联网并写入缓存
  event.respondWith(
    caches.match(req).then(hit => hit || refresh(req).then(r => r || Response.error()))
  );
});
