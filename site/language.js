(() => {
  const url = new URL(location.href);
  const current = document.documentElement.lang === 'en' ? 'en' : 'zh';
  const requested = url.searchParams.get('lang');
  let preferred;
  try {
    if (requested === 'en' || requested === 'zh') {
      localStorage.setItem('ud-language', requested);
    }
    preferred = localStorage.getItem('ud-language');
  } catch {
    // The page and the language links still work when storage is disabled.
  }
  const detected = (navigator.languages?.[0] || navigator.language || 'en').toLowerCase();
  const target = requested === 'en' || requested === 'zh'
    ? requested
    : current === 'en' ? 'en' : preferred || (detected.split('-')[0] === 'zh' ? 'zh' : 'en');
  if (target !== current) {
    const destination = new URL(target === 'en' ? 'en.html' : 'index.html', url);
    destination.search = url.search;
    destination.hash = url.hash;
    location.replace(destination.href);
  }
})();
