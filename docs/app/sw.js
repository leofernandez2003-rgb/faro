// Service worker de Faro: recibe las notificaciones push aunque la app esté cerrada.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch { d = {cuerpo: e.data && e.data.text()}; }
  e.waitUntil(self.registration.showNotification(d.titulo || 'Faro', {
    body: d.cuerpo || '',
    icon: '/logo-192.png',
    badge: '/logo-192.png',
    tag: d.tag || 'faro',
    renotify: true,
    requireInteraction: !!d.urgente,
    vibrate: d.urgente ? [200, 100, 200, 100, 400] : [120],
    data: {url: d.url || '/'}
  }));
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(clients.matchAll({type: 'window', includeUncontrolled: true}).then(ws => {
    const w = ws.find(w => new URL(w.url).pathname === '/');
    return w ? w.focus() : clients.openWindow(url);
  }));
});
