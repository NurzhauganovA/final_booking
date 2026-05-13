/**
 * Public API base URL. Empty string = same origin (use Vite dev proxy for `/api`).
 * In production set e.g. `https://api.yourdomain.com` (no trailing slash).
 *
 * Do not set this to `.../api` if your fetch paths already start with `/api/...`
 * (that would produce `/api/api/...`). Same-origin Docker/nginx: leave empty.
 */
export function getApiBaseUrl(): string {
  const raw = import.meta.env.VITE_API_URL as string | undefined;
  if (raw == null || String(raw).trim() === '') {
    return '';
  }
  return String(raw).replace(/\/$/, '');
}

export function apiUrl(path: string): string {
  const base = getApiBaseUrl();
  const p = path.startsWith('/') ? path : `/${path}`;
  if (!base) {
    return p;
  }
  // If base already ends with `/api` and path is `/api/...`, avoid `/api/api/...`
  // (common misconfiguration: VITE_API_URL=/api or http://host:8080/api).
  if (base.endsWith('/api') && p.startsWith('/api')) {
    const suffix = p === '/api' ? '' : p.slice('/api'.length);
    return `${base}${suffix}`;
  }
  return `${base}${p}`;
}
