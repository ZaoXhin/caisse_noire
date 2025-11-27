// service-worker.js simple pour la caisse noire GLSR

const CACHE_NAME = "caisse-noire-v1";
const URLS_TO_CACHE = [
  "/",
  "/static/img/logo-club.png",
  "/static/manifest.json"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(URLS_TO_CACHE);
    })
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((names) =>
      Promise.all(
        names
          .filter((name) => name !== CACHE_NAME)
          .map((name) => caches.delete(name))
      )
    )
  );
});

self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((response) => {
      // Si on a une réponse en cache, on la renvoie, sinon on va sur le réseau
      return response || fetch(event.request);
    })
  );
});
