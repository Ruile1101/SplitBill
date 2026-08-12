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

  const defaultApiBase = 'http://localhost:8082';
  window.SMARTSPLIT_API_BASE =
    sessionStorage.getItem('smartSplitApiBase') || defaultApiBase;
})();
