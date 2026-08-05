/**
 * VideoDL Pro - Utils Module
 * Utility functions for CSRF & Error Rendering
 */

export function getCsrfToken() {
    var name = 'csrftoken';
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

export function renderErrorBox(container, errMessage, feature) {
    if (!container) return;

    var isQuota = errMessage && errMessage.indexOf('Quota atteint') !== -1;
    var isKeyMissingOrSaturated = errMessage && (errMessage.indexOf('saturée') !== -1 || errMessage.indexOf('Clé API') !== -1 || errMessage.indexOf('Gemini') !== -1);

    var html = '<div class="alert alert-warning alert-dismissible fade show mt-3" role="alert">' +
        '<div><i class="bi bi-exclamation-triangle-fill me-2 text-warning fs-5"></i> <strong>' + errMessage + '</strong></div>';

    html += '<div class="mt-3 d-flex flex-wrap gap-2">';
    if (isQuota && feature) {
        html += '<button class="btn btn-sm btn-success inline-reward-btn me-2" data-feature="' + feature + '">' +
            '<i class="bi bi-play-btn me-1"></i> Regarder une pub (+1 crédit, max 3)</button>';
    }
    if (isKeyMissingOrSaturated || isQuota) {
        html += '<a href="/accounts/profil/" class="btn btn-sm btn-primary me-2">' +
            '<i class="bi bi-key-fill me-1"></i> Utiliser ma clé Gemini gratuite (Usage Illimité)</a>';
    }
    html += '<a href="/api/quotas/page/" class="btn btn-sm btn-outline-dark">Voir mes quotas</a>';
    html += '</div>';

    html += '<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>';
    container.innerHTML = html;

    if (isQuota && feature) {
        var rewardBtn = container.querySelector('.inline-reward-btn');
        if (rewardBtn) {
            rewardBtn.addEventListener('click', function() {
                rewardBtn.disabled = true;
                rewardBtn.textContent = 'Visionnage de la pub...';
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
                        rewardBtn.textContent = '✓ ' + (res.message || '+1 crédit ajouté !');
                        rewardBtn.className = 'btn btn-sm btn-success';
                    });
                }, 1000);
            });
        }
    }
}
