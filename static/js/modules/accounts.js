/**
 * VideoDL Pro - Accounts Module
 * Personal Gemini Key form & RGPD Cookie Consent
 */
import { getCsrfToken } from './utils.js';

export function initAccounts() {
    initGeminiKeyForm();
    initCookieConsent();
}

function initGeminiKeyForm() {
    var form = document.getElementById('gemini-key-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var input = document.getElementById('gemini-key-input');
        var statusEl = document.getElementById('gemini-key-status');
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Enregistrement...';

        fetch('/api/accounts/me/gemini-key/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({gemini_api_key: input.value})
        })
        .then(function(r) { return r.json(); })
        .then(function(data) {
            btn.disabled = false;
            btn.textContent = 'Enregistrer ma clé';
            if (statusEl) {
                statusEl.className = 'small text-success fw-bold mt-2';
                statusEl.textContent = '✓ ' + (data.message || 'Clé API enregistrée et chiffrée avec succès !');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Enregistrer ma clé';
            if (statusEl) {
                statusEl.className = 'small text-danger mt-2';
                statusEl.textContent = 'Erreur lors de l\'enregistrement de la clé.';
            }
        });
    });
}

function initCookieConsent() {
    var acceptBtn = document.getElementById('accept-cookies-btn');
    var refuseBtn = document.getElementById('refuse-cookies-btn');
    var banner = document.getElementById('cookie-banner');

    if (acceptBtn) {
        acceptBtn.addEventListener('click', function() {
            fetch('/api/accounts/me/cookie-consent/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                }
            })
            .then(function() {
                if (banner) banner.remove();
            })
            .catch(function() {
                if (banner) banner.remove();
            });
        });
    }

    if (refuseBtn) {
        refuseBtn.addEventListener('click', function() {
            if (banner) banner.remove();
        });
    }
}
