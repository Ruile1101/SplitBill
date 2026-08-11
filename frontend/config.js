/*
 * Base URL of the SmartSplit OCR backend (Backend/api.py).
 * The backend serves these pages, so its own origin is the default.
 * Override at runtime with ?api=https://host:port on any page.
 */
(function () {
  const override = new URLSearchParams(window.location.search).get('api');
  if (override) {
    sessionStorage.setItem('smartSplitApiBase', override);
  }
  const isHttp = window.location.protocol.startsWith('http');
  window.SMARTSPLIT_API_BASE =
    sessionStorage.getItem('smartSplitApiBase') ||
    (isHttp ? window.location.origin : 'http://localhost:8000');
})();
