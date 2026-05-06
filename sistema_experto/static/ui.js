/**
 * SaludDetect — Mini-librería UI compartida
 * - SDUI.toast(message, { type, duration })
 * - SDUI.confirm({ title, message, ok, cancel, danger })  → Promise<boolean>
 * - SDUI.spinnerHTML(label)                                → string para inyectar
 */
(function (global) {

    /* ============================================================
       TOAST
       ============================================================ */
    function ensureToastHost() {
        var host = document.getElementById('sdToastHost');
        if (host) return host;
        host = document.createElement('div');
        host.id = 'sdToastHost';
        host.className = 'sd-toast-host';
        host.setAttribute('role', 'status');
        host.setAttribute('aria-live', 'polite');
        document.body.appendChild(host);
        return host;
    }

    function toast(message, opts) {
        opts = opts || {};
        var type = opts.type || 'info';
        var duration = opts.duration || (type === 'error' ? 4500 : 3000);

        var host = ensureToastHost();
        var el = document.createElement('div');
        el.className = 'sd-toast sd-toast--' + type;
        el.innerHTML =
            '<span class="sd-toast__icon" aria-hidden="true">' + iconFor(type) + '</span>' +
            '<span class="sd-toast__msg"></span>' +
            '<button class="sd-toast__close" aria-label="Cerrar">×</button>';
        el.querySelector('.sd-toast__msg').textContent = message;
        host.appendChild(el);

        requestAnimationFrame(function () { el.classList.add('is-shown'); });

        var timer = setTimeout(remove, duration);
        function remove() {
            clearTimeout(timer);
            el.classList.remove('is-shown');
            el.classList.add('is-hiding');
            el.addEventListener('transitionend', function () { el.remove(); }, { once: true });
        }
        el.querySelector('.sd-toast__close').addEventListener('click', remove);

        return remove;
    }

    function iconFor(type) {
        switch (type) {
            case 'success': return '✓';
            case 'error':   return '!';
            case 'warning': return '⚠';
            default:        return 'i';
        }
    }

    /* ============================================================
       CONFIRM MODAL — Promise<boolean>
       ============================================================ */
    function confirmModal(opts) {
        opts = opts || {};
        var title   = opts.title   || '¿Confirmar?';
        var message = opts.message || '';
        var okText  = opts.ok      || 'Aceptar';
        var noText  = opts.cancel  || 'Cancelar';
        var danger  = !!opts.danger;

        return new Promise(function (resolve) {
            var backdrop = document.createElement('div');
            backdrop.className = 'sd-modal__backdrop';
            backdrop.innerHTML =
                '<div class="sd-modal" role="dialog" aria-modal="true" aria-labelledby="sdModalTitle">' +
                    '<h3 class="sd-modal__title" id="sdModalTitle"></h3>' +
                    '<p class="sd-modal__msg"></p>' +
                    '<div class="sd-modal__actions">' +
                        '<button type="button" class="boton-secundario sd-modal__cancel"></button>' +
                        '<button type="button" class="' + (danger ? 'boton-peligro' : 'boton') + ' sd-modal__ok"></button>' +
                    '</div>' +
                '</div>';
            backdrop.querySelector('.sd-modal__title').textContent = title;
            backdrop.querySelector('.sd-modal__msg').textContent   = message;
            backdrop.querySelector('.sd-modal__ok').textContent    = okText;
            backdrop.querySelector('.sd-modal__cancel').textContent = noText;

            document.body.appendChild(backdrop);
            document.documentElement.classList.add('drawer-open');
            requestAnimationFrame(function () { backdrop.classList.add('is-shown'); });

            var okBtn     = backdrop.querySelector('.sd-modal__ok');
            var cancelBtn = backdrop.querySelector('.sd-modal__cancel');
            setTimeout(function () { (danger ? cancelBtn : okBtn).focus(); }, 50);

            function close(value) {
                document.documentElement.classList.remove('drawer-open');
                backdrop.classList.remove('is-shown');
                backdrop.classList.add('is-hiding');
                backdrop.addEventListener('transitionend', function () {
                    backdrop.remove();
                }, { once: true });
                document.removeEventListener('keydown', onKey);
                resolve(value);
            }
            function onKey(e) {
                if (e.key === 'Escape') close(false);
                if (e.key === 'Enter')  close(true);
            }
            okBtn.addEventListener('click',     function () { close(true);  });
            cancelBtn.addEventListener('click', function () { close(false); });
            backdrop.addEventListener('click',  function (e) { if (e.target === backdrop) close(false); });
            document.addEventListener('keydown', onKey);
        });
    }

    /* ============================================================
       SPINNER (HTML inline para botones)
       ============================================================ */
    function spinnerHTML(label) {
        return '<span class="sd-spinner" aria-hidden="true"></span>' +
               '<span>' + (label || 'Cargando...') + '</span>';
    }

    global.SDUI = {
        toast: toast,
        confirm: confirmModal,
        spinnerHTML: spinnerHTML,
    };

})(window);
