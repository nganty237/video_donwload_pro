/**
 * VideoDL Pro - Quotas Module
 * Renders user quotas and handles ad rewards with max 3 credit cap
 */
import { getCsrfToken } from './utils.js';

export function initQuotas() {
    var quotasContent = document.getElementById('quotas-content');
    if (!quotasContent) return;

    loadQuotas(quotasContent);
}

function loadQuotas(container) {
    fetch('/api/quotas/')
    .then(function(resp) { return resp.json(); })
    .then(function(q) {
        var html = '<div class="row g-3">';
        var features = [
            {key: 'downloads', label: 'Téléchargements', icon: 'bi-cloud-download text-primary'},
            {key: 'transcriptions', label: 'Transcriptions', icon: 'bi-file-text text-success'},
            {key: 'summaries', label: 'Résumés IA', icon: 'bi-book text-warning'},
            {key: 'quizzes', label: 'Quiz IA', icon: 'bi-question-circle text-danger'},
            {key: 'qa', label: 'Questions & Réponses', icon: 'bi-chat-dots text-info'}
        ];

        features.forEach(function(f) {
            var count = q[f.key] !== undefined ? q[f.key] : 0;
            var isMax = count >= 3;
            var btnText = isMax ? 'Quota Max atteint (3/3)' : '+1 crédit (Pub)';
            var btnClass = isMax ? 'btn-outline-secondary disabled' : 'btn-outline-primary ad-reward-btn';

            html += '<div class="col-md-4">' +
                '<div class="card h-100 text-center shadow-sm p-3">' +
                '<i class="bi ' + f.icon + ' fs-2"></i>' +
                '<h5 class="mt-2">' + f.label + '</h5>' +
                '<p class="display-6 fw-bold my-2">' + count + '<span class="fs-6 text-muted">/3</span></p>' +
                '<small class="text-muted mb-3">crédits restants</small>' +
                '<div class="ad-status-msg small mb-2 text-info fw-bold" style="min-height: 20px;"></div>' +
                '<button class="btn btn-sm mt-auto ' + btnClass + '" data-feature="' + f.key + '" ' + (isMax ? 'disabled' : '') + '>' +
                '<i class="bi bi-play-btn me-1"></i> ' + btnText + '</button>' +
                '</div></div>';
        });
        html += '</div>';
        container.innerHTML = html;

        // Add event listeners on ad reward buttons
        container.querySelectorAll('.ad-reward-btn').forEach(function(btn) {
            btn.addEventListener('click', function() {
                var card = btn.closest('.card');
                var statusMsg = card.querySelector('.ad-status-msg');
                var feature = btn.getAttribute('data-feature');

                btn.disabled = true;
                btn.textContent = 'Visionnage pub...';
                if (statusMsg) statusMsg.textContent = 'Chargement de la pub...';

                setTimeout(function() {
                    fetch('/api/quotas/reward-ad/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCsrfToken()
                        },
                        body: JSON.stringify({feature: feature})
                    })
                    .then(function(r) { return r.json(); })
                    .then(function(res) {
                        if (statusMsg) {
                            statusMsg.className = res.ajoute ? 'small mb-2 text-success fw-bold' : 'small mb-2 text-warning fw-bold';
                            statusMsg.textContent = res.message;
                        }
                        setTimeout(function() { loadQuotas(container); }, 1500);
                    });
                }, 1000);
            });
        });
    });
}
