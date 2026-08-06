/**
 * VideoDL Pro - Downloader Module
 * Manages video downloads and history list
 */
import { getCsrfToken, renderErrorBox } from './utils.js';

export function initDownloader() {
    var form = document.getElementById('download-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Téléchargement en cours...';

        var urlInput = form.querySelector('#url');
        var url = urlInput ? urlInput.value : '';

        var formatRadio = form.querySelector('input[name="format"]:checked');
        var format = formatRadio ? formatRadio.value : 'video';

        var qualitySelect = form.querySelector('#qualite') || form.querySelector('#quality');
        var quality = qualitySelect ? qualitySelect.value : 'best';

        var statusCard = document.getElementById('download-status');
        var progressEl = document.getElementById('download-progress');
        var textEl = document.getElementById('download-status-text');
        var fileBtnContainer = document.getElementById('download-file-btn-container');

        if (statusCard) statusCard.classList.remove('d-none');
        if (progressEl) progressEl.style.width = '20%';
        if (textEl) textEl.textContent = 'Analyse de la vidéo...';
        if (fileBtnContainer) fileBtnContainer.innerHTML = '';

        fetch('/api/download/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({url: url, format: format, quality: quality})
        })
        .then(function(resp) {
            return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
        })
        .then(function(res) {
            if (res.ok) {
                var videoId = res.data.video_id;
                pollDownloadStatus(videoId, btn, progressEl, textEl, fileBtnContainer);
            } else {
                btn.disabled = false;
                btn.textContent = 'Télécharger';
                progressEl.className = 'progress-bar bg-danger';
                renderErrorBox(textEl, res.data.erreur || 'Impossible d\'initier le téléchargement.', 'downloads');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Télécharger';
            progressEl.className = 'progress-bar bg-danger';
            textEl.textContent = 'Erreur réseau lors de la requête.';
        });
    });
}

function pollDownloadStatus(videoId, btn, progressEl, textEl, fileBtnContainer) {
    var count = 0;
    var interval = setInterval(function() {
        count++;
        fetch('/api/download/' + videoId + '/status/')
        .then(function(resp) { return resp.json(); })
        .then(function(data) {
            if (data.status === 'completed') {
                clearInterval(interval);
                progressEl.style.width = '100%';
                progressEl.className = 'progress-bar bg-success';
                btn.disabled = false;
                btn.textContent = 'Télécharger';

                if (data.file_token) {
                    textEl.textContent = 'Téléchargement terminé ! Cliquez ci-dessous pour récupérer le fichier sur votre PC :';
                    if (fileBtnContainer) {
                        fileBtnContainer.innerHTML = '<a href="/api/download/' + data.file_token + '/file/" class="btn btn-success btn-lg shadow mt-2" download>' +
                            '<i class="bi bi-download me-2"></i> Récupérer le fichier (' + (data.title || 'Vidéo') + ')</a>';
                    }
                } else {
                    textEl.textContent = 'Téléchargement terminé ! (Vérifiez le dossier media)';
                }
            } else if (data.status === 'failed') {
                clearInterval(interval);
                progressEl.className = 'progress-bar bg-danger';
                btn.disabled = false;
                btn.textContent = 'Télécharger';
                textEl.textContent = 'Erreur lors du téléchargement de la vidéo.';
            } else {
                progressEl.style.width = Math.min(90, 20 + count * 5) + '%';
                textEl.textContent = 'Traitement en cours... (' + (data.status || 'analyse') + ')';
            }
        })
        .catch(function() {});
    }, 2000);
}

export function initDownloadHistory() {
    var historyList = document.getElementById('download-list') || document.getElementById('history-list');
    if (!historyList) return;

    fetch('/api/download/list/')
    .then(function(resp) { return resp.json(); })
    .then(function(data) {
        if (!data || data.length === 0) {
            historyList.innerHTML = '<p class="text-muted">Aucun téléchargement pour le moment.</p>';
            return;
        }

        var html = '<div class="list-group shadow-sm">';
        data.forEach(function(item) {
            var status = item.status || 'pending';
            var badgeClass = status === 'completed' ? 'bg-success' : (status === 'failed' ? 'bg-danger' : 'bg-warning text-dark');
            var title = item.title || item.video_title || item.url || item.video_url || 'Vidéo';
            var dateStr = item.created_at ? new Date(item.created_at).toLocaleString() : '';

            html += '<div class="list-group-item list-group-item-action d-flex justify-content-between align-items-center p-3">' +
                '<div><h6 class="mb-1 fw-bold">' + title + '</h6>' +
                '<small class="text-muted"><i class="bi bi-clock me-1"></i>' + dateStr + '</small></div>' +
                '<div><span class="badge ' + badgeClass + ' me-3 fs-6">' + status + '</span>';

            if (status === 'completed' && item.file_token) {
                html += '<a href="/api/download/' + item.file_token + '/file/" class="btn btn-sm btn-success shadow-sm" download><i class="bi bi-download me-1"></i> Télécharger le fichier</a>';
            }
            html += '</div></div>';
        });
        html += '</div>';
        historyList.innerHTML = html;
    })
    .catch(function(err) {
        historyList.innerHTML = '<p class="text-danger">Erreur lors du chargement de l\'historique.</p>';
    });
}
