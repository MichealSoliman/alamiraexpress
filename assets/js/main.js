/* الأميرة إكسبريس — تفاعلات الواجهة فقط (لا يُحقن أي محتوى مهم هنا) */
(function () {
  'use strict';

  /* ---------- قائمة الجوال ---------- */
  var menuBtn = document.querySelector('[data-menu-toggle]');
  var menu = document.getElementById('mobile-menu');

  function setMenu(open) {
    if (!menuBtn || !menu) return;
    menu.hidden = !open;
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'إغلاق القائمة' : 'فتح القائمة');
    menuBtn.querySelector('[data-icon-open]').classList.toggle('hidden', open);
    menuBtn.querySelector('[data-icon-close]').classList.toggle('hidden', !open);
  }

  if (menuBtn && menu) {
    menuBtn.addEventListener('click', function () {
      setMenu(menu.hidden);
    });
  }

  /* ---------- قائمة الخدمات المنسدلة (ديسكتوب) ---------- */
  var dropdowns = document.querySelectorAll('[data-dropdown]');

  function setDropdown(dd, open) {
    var btn = dd.querySelector('[data-dropdown-toggle]');
    var list = document.getElementById(btn.getAttribute('aria-controls'));
    list.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    var icon = btn.querySelector('svg');
    if (icon) icon.classList.toggle('rotate-180', open);
  }

  dropdowns.forEach(function (dd) {
    var btn = dd.querySelector('[data-dropdown-toggle]');
    btn.addEventListener('click', function () {
      setDropdown(dd, btn.getAttribute('aria-expanded') !== 'true');
    });
    dd.addEventListener('focusout', function (e) {
      if (!dd.contains(e.relatedTarget)) setDropdown(dd, false);
    });
  });

  document.addEventListener('click', function (e) {
    dropdowns.forEach(function (dd) {
      if (!dd.contains(e.target)) setDropdown(dd, false);
    });
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    dropdowns.forEach(function (dd) {
      var btn = dd.querySelector('[data-dropdown-toggle]');
      if (btn.getAttribute('aria-expanded') === 'true') {
        setDropdown(dd, false);
        btn.focus();
      }
    });
    if (menu && !menu.hidden) {
      setMenu(false);
      menuBtn.focus();
    }
    closeLightbox();
  });

  var mq = window.matchMedia('(min-width: 1024px)');
  var onMq = function (e) { if (e.matches) setMenu(false); };
  if (mq.addEventListener) mq.addEventListener('change', onMq);

  /* ---------- الخريطة: لا تُحمَّل إلا عند الضغط ---------- */
  document.querySelectorAll('[data-lazy-map]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var iframe = document.createElement('iframe');
      iframe.src = btn.getAttribute('data-lazy-map');
      iframe.title = btn.getAttribute('data-map-title') || 'خريطة الموقع';
      iframe.loading = 'lazy';
      iframe.referrerPolicy = 'no-referrer-when-downgrade';
      iframe.className = 'h-full w-full border-0';
      iframe.setAttribute('allowfullscreen', '');
      btn.replaceWith(iframe);
    }, { once: true });
  });

  /* ---------- تبويبات أحياء جدة (تحسين بصري فقط — كل الروابط في HTML) ---------- */
  var areaTabs = document.querySelectorAll('[data-area-tab]');
  var areaPanels = document.querySelectorAll('[data-area-panel]');
  if (areaTabs.length && areaPanels.length) {
    areaTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('data-area-tab');
        areaTabs.forEach(function (t) {
          t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
        });
        areaPanels.forEach(function (panel) {
          var show = target === 'all' || panel.getAttribute('data-area-panel') === target;
          panel.hidden = !show;
        });
      });
    });
  }

  /* ---------- تكبير صور معرض الأعمال (Lightbox) ---------- */
  var lbEl = null;
  var lbLastFocus = null;

  function closeLightbox() {
    if (!lbEl) return;
    lbEl.remove();
    lbEl = null;
    document.body.style.overflow = '';
    if (lbLastFocus && lbLastFocus.focus) lbLastFocus.focus();
  }

  function openLightbox(src, alt, caption) {
    closeLightbox();
    lbLastFocus = document.activeElement;
    lbEl = document.createElement('div');
    lbEl.className = 'lightbox-backdrop';
    lbEl.setAttribute('role', 'dialog');
    lbEl.setAttribute('aria-modal', 'true');
    lbEl.setAttribute('aria-label', alt || 'معاينة الصورة');

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'lightbox-close';
    closeBtn.setAttribute('aria-label', 'إغلاق الصورة');
    closeBtn.innerHTML = '<svg class="h-6 w-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" d="M6 6l12 12M18 6L6 18"/></svg>';
    closeBtn.addEventListener('click', closeLightbox);

    var wrap = document.createElement('div');
    wrap.className = 'max-h-[90vh] max-w-4xl overflow-hidden rounded-2xl bg-slate-900 shadow-2xl ring-1 ring-white/15';

    var img = document.createElement('img');
    img.src = src;
    img.alt = alt || '';
    img.className = 'max-h-[78vh] w-auto max-w-full object-contain mx-auto';
    wrap.appendChild(img);

    if (caption) {
      var cap = document.createElement('p');
      cap.className = 'px-5 py-3 text-center text-sm font-medium text-slate-200 bg-slate-950/80';
      cap.textContent = caption;
      wrap.appendChild(cap);
    }

    lbEl.appendChild(closeBtn);
    lbEl.appendChild(wrap);
    lbEl.addEventListener('click', function (e) {
      if (e.target === lbEl) closeLightbox();
    });
    document.body.appendChild(lbEl);
    document.body.style.overflow = 'hidden';
    closeBtn.focus();
  }

  document.querySelectorAll('[data-gallery] figure, .photo-grid figure').forEach(function (fig) {
    var img = fig.querySelector('img');
    if (!img) return;
    fig.style.cursor = 'zoom-in';
    fig.setAttribute('tabindex', '0');
    fig.setAttribute('role', 'button');
    fig.addEventListener('click', function () {
      var h3 = fig.querySelector('figcaption h3');
      var cap = h3 ? h3.textContent : (fig.querySelector('figcaption') ? fig.querySelector('figcaption').textContent : img.alt);
      openLightbox(img.src, img.alt, cap);
    });
    fig.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        fig.click();
      }
    });
  });

  /* ---------- سنة الحقوق ---------- */
  var y = document.querySelector('[data-year]');
  if (y) y.textContent = String(new Date().getFullYear());
})();
