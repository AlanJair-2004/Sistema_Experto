/**
 * Menú lateral: modo compacto (drawer) vs ancho (sidebar fija + colapso).
 *
 * El umbral NO es un número fijo: se calcula como
 *   ancho_barra + min_contenido
 * donde min_contenido crece con el viewport (~52%, entre 300px y 620px).
 * Lee --md-sidebar-w del CSS para alinearse con el diseño.
 *
 * Se publica data-sd-layout="compact|wide" en <html> para que style.css
 * aplique el mismo modo que este script.
 */
(function () {

    var STORAGE_KEY = 'sd:sidebarHidden';

    function $sidebar() { return document.querySelector('.sidebar'); }
    function $overlay() { return document.getElementById('sidebarOverlay'); }
    function $toggle()  { return document.getElementById('menuToggle'); }

    function layoutWidth() {
        var iw = window.innerWidth;
        if (!iw && document.documentElement) iw = document.documentElement.clientWidth;
        iw = iw || 0;
        var vv = window.visualViewport;
        if (vv && typeof vv.width === 'number' && vv.width > 0) {
            return Math.min(iw, vv.width);
        }
        return iw;
    }

    function sidebarDesignWidth() {
        try {
            var raw = getComputedStyle(document.documentElement).getPropertyValue('--md-sidebar-w').trim();
            var n = parseFloat(raw);
            if (n > 0) return n;
        } catch (e) {}
        return 264;
    }

    /** Ancho mínimo para colocar barra + zona de contenido cómoda (fluido). */
    function computeSideBySideMin() {
        var w = layoutWidth();
        var sw = sidebarDesignWidth();
        var minMain = Math.max(300, Math.min(620, Math.round(w * 0.52)));
        return Math.round(sw + minMain);
    }

    function updateSdLayoutMode() {
        var w = layoutWidth();
        var minNeed = computeSideBySideMin();
        var compact = w < minNeed;
        document.documentElement.setAttribute('data-sd-layout', compact ? 'compact' : 'wide');
        try {
            document.documentElement.style.setProperty('--sd-side-by-side-min', minNeed + 'px');
        } catch (e) {}
        try {
            document.dispatchEvent(new CustomEvent('sd-layout-change', {
                detail: { compact: compact, minWidth: minNeed, layoutWidth: w }
            }));
        } catch (e2) {}
    }

    function useCompactShell() {
        return document.documentElement.getAttribute('data-sd-layout') === 'compact';
    }

    function isDesktop() {
        return !useCompactShell();
    }

    function readDesktopState() {
        try { return localStorage.getItem(STORAGE_KEY) === '1'; }
        catch (e) { return false; }
    }
    function writeDesktopState(hidden) {
        try { localStorage.setItem(STORAGE_KEY, hidden ? '1' : '0'); }
        catch (e) {}
    }
    function applyDesktopState(hidden) {
        document.documentElement.classList.toggle('sidebar-hidden', hidden);
        var t = $toggle();
        if (t) {
            t.setAttribute('aria-expanded', hidden ? 'false' : 'true');
            t.setAttribute('aria-label', hidden ? 'Mostrar menú' : 'Ocultar menú');
        }
    }
    function toggleDesktop() {
        var hidden = !document.documentElement.classList.contains('sidebar-hidden');
        applyDesktopState(hidden);
        writeDesktopState(hidden);
    }

    function setMobileOpen(open) {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.toggle('active', open);
        if (o) o.classList.toggle('active', open);
        document.documentElement.classList.toggle('drawer-open', open);
    }
    function closeMobile() { setMobileOpen(false); }
    function toggleMobile() {
        var s = $sidebar();
        if (!s) return;
        setMobileOpen(!s.classList.contains('active'));
    }

    function handleToggle(e) {
        if (e) { e.preventDefault(); e.stopPropagation(); }
        if (useCompactShell()) toggleMobile();
        else toggleDesktop();
    }

    function preClose() {
        var s = $sidebar(), o = $overlay();
        if (s) s.classList.remove('active');
        if (o) o.classList.remove('active');
        document.documentElement.classList.remove('drawer-open');
    }

    function resetMobileChrome() {
        preClose();
        document.documentElement.classList.remove('sidebar-hidden');
    }

    function isInternalNavLink(a) {
        if (!a || a.nodeName !== 'A') return false;
        var href = a.getAttribute('href');
        if (!href || href === '#' || href.indexOf('javascript:') === 0) return false;
        if (a.target === '_blank' || a.getAttribute('download')) return false;
        if (a.hasAttribute('data-no-nav-reset')) return false;
        try {
            var u = new URL(a.href, window.location.href);
            if (u.origin !== window.location.origin) return false;
            if (u.pathname === window.location.pathname && u.search === window.location.search && u.hash) return false;
        } catch (e) { return false; }
        return true;
    }

    function syncOnResize() {
        updateSdLayoutMode();
        if (useCompactShell()) {
            document.documentElement.classList.remove('sidebar-hidden');
        } else {
            applyDesktopState(readDesktopState());
        }
    }

    function scrollMobileToStable() {
        try {
            var y = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
            window.scrollTo(0, y);
        } catch (e1) {}
        try {
            document.documentElement.scrollLeft = 0;
            document.body.scrollLeft = 0;
            var se = document.scrollingElement;
            if (se) se.scrollLeft = 0;
        } catch (e2) {}
    }

    function prepMobileBeforeNavigation() {
        if (!useCompactShell()) return;
        resetMobileChrome();
    }

    resetMobileChrome();
    syncOnResize();

    function init() {
        resetMobileChrome();
        syncOnResize();

        var t = $toggle(), o = $overlay(), s = $sidebar();

        if (t) t.addEventListener('click', handleToggle);
        if (o) o.addEventListener('click', closeMobile);

        document.addEventListener('click', function (e) {
            var a = e.target.closest && e.target.closest('a[href]');
            if (!isInternalNavLink(a)) return;
            prepMobileBeforeNavigation();
        }, true);

        document.addEventListener('touchend', function (e) {
            var a = e.target.closest && e.target.closest('a[href]');
            if (!isInternalNavLink(a)) return;
            prepMobileBeforeNavigation();
        }, { passive: true, capture: true });

        document.addEventListener('submit', function () {
            prepMobileBeforeNavigation();
        }, true);

        if (s) {
            s.querySelectorAll('a[href]').forEach(function (a) {
                a.addEventListener('click', function () {
                    if (useCompactShell()) closeMobile();
                });
            });
        }

        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape' && useCompactShell()) closeMobile();
        });

        window.addEventListener('pageshow', function () {
            syncOnResize();
            if (useCompactShell()) {
                closeMobile();
                preClose();
                scrollMobileToStable();
                requestAnimationFrame(function () {
                    syncOnResize();
                    if (useCompactShell()) scrollMobileToStable();
                });
            }
        });
        window.addEventListener('pagehide', closeMobile);
        window.addEventListener('beforeunload', closeMobile);

        var rTimer;
        function onViewportChange() {
            clearTimeout(rTimer);
            rTimer = setTimeout(function () {
                syncOnResize();
                if (useCompactShell()) {
                    closeMobile();
                    preClose();
                }
            }, 50);
        }
        window.addEventListener('resize', onViewportChange);
        window.addEventListener('orientationchange', onViewportChange);
        if (window.visualViewport) {
            window.visualViewport.addEventListener('resize', onViewportChange);
        }

        if (typeof ResizeObserver !== 'undefined' && document.documentElement) {
            try {
                var ro = new ResizeObserver(function () { onViewportChange(); });
                ro.observe(document.documentElement);
            } catch (eR) {}
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
