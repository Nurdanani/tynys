'use strict';
(() => {
  const supported = ['ru', 'en', 'kk'];
  const stored = (() => {try {return localStorage.getItem('tynys_lang');} catch (_e) {return null;}})();
  const browser = (navigator.language || 'ru').slice(0, 2);
  let lang = supported.includes(stored) ? stored : supported.includes(browser) ? browser : 'ru';
  let dict = {};
  const fallback = {
    ru: {live:'LIVE · актуальные данные OpenAQ',archive:'ARCHIVE · историческая демонстрация',sync:'Подключаем Live · пока показан архив',unknown:'Источник данных временно недоступен'},
    en: {live:'LIVE · current OpenAQ observations',archive:'ARCHIVE · historical demonstration',sync:'Connecting Live · archive is shown for now',unknown:'Source status temporarily unavailable'},
    kk: {live:'LIVE · OpenAQ өзекті өлшемдері',archive:'ARCHIVE · тарихи демонстрация',sync:'Live қосылуда · әзірге архив көрсетіледі',unknown:'Дереккөз күйі уақытша қолжетімсіз'}
  };
  const mobileMenu = document.getElementById('nav-links');
  const toggle = document.getElementById('menu-toggle');
  const frame = document.getElementById('demo-iframe');
  const status = document.getElementById('source-status');

  function syncFrame() {
    try {
      if (frame && frame.contentWindow && frame.contentWindow.__tynys) {
        frame.contentWindow.__tynys.setLang(lang);
      }
    } catch (error) {console.warn('TYNYS demo language synchronization:', error);}
  }
  async function setLanguage(next) {
    if (!supported.includes(next)) return;
    lang = next;
    document.documentElement.lang = next;
    try {localStorage.setItem('tynys_lang', next);} catch (_e) {}
    document.querySelectorAll('[data-lang]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.lang === next));
    });
    try {
      const response = await fetch('/i18n/' + next, {cache:'no-store'});
      if (!response.ok) throw new Error('Translations unavailable');
      const payload = await response.json();
      if (!payload['ui.site.hero.title1']) throw new Error('Site translations missing');
      dict = payload;
      document.querySelectorAll('[data-i18n]').forEach(element => {
        const translated = payload[element.dataset.i18n];
        if (typeof translated === 'string') element.textContent = translated;
      });
      document.title = payload['ui.site.title'] || 'TYNYS';
    } catch (error) {console.warn('TYNYS translation:', error);}
    syncFrame();
    updateStatus();
  }
  let lastHealth = null;
  function updateStatus() {
    if (!status) return;
    const labels = fallback[lang];
    const text = status.querySelector('span:last-child');
    if (!lastHealth) {text.textContent = labels.unknown;return;}
    status.classList.remove('is-live', 'is-archive', 'is-error');
    if (lastHealth.data_mode === 'live' && lastHealth.status === 'ok') {
      status.classList.add('is-live');text.textContent = labels.live;
    } else if (lastHealth.fallback === 'syncing') {
      status.classList.add('is-archive');text.textContent = labels.sync;
    } else {
      status.classList.add('is-archive');text.textContent = labels.archive;
    }
  }
  async function checkHealth() {
    if (!status) return;
    try {
      const response = await fetch('/health', {cache:'no-store'});
      if (!response.ok) throw new Error('health HTTP '+response.status);
      lastHealth = await response.json();
    } catch (error) {
      lastHealth = null;
      status.classList.add('is-error');
      console.warn('TYNYS status:', error);
    }
    updateStatus();
  }

  document.querySelectorAll('[data-lang]').forEach(button => button.addEventListener('click', () => setLanguage(button.dataset.lang)));
  if (frame) frame.addEventListener('load', syncFrame);
  if (toggle && mobileMenu) {
    toggle.addEventListener('click', () => {
      const open = mobileMenu.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
    });
    mobileMenu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
      mobileMenu.classList.remove('open');toggle.setAttribute('aria-expanded', 'false');
    }));
  }
  setLanguage(lang);
  checkHealth();
  setInterval(() => {if (!document.hidden) checkHealth();}, 60000);
})();
