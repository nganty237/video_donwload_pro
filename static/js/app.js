/* VideoDL Pro - Application JS */
document.addEventListener('DOMContentLoaded', function() {
    var form = document.getElementById('download-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Telechargement en cours...';

        var url = form.querySelector('#url').value;
        var mediaType = form.querySelector('input[name="format"]:checked').value;
        var quality = form.querySelector('#qualite').value;

        fetch('/api/download/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
            },
            body: JSON.stringify({url: url, media_type: mediaType, quality: quality})
        })
        .then(function(resp) {
            return resp.json().then(function(data) { return {ok: resp.ok, status: resp.status, data: data}; });
        })
        .then(function(result) {
            if (result.ok) {
                btn.textContent = 'Telechargement lance !';
                btn.className = 'btn btn-success';
                form.querySelector('#url').value = '';
            } else {
                btn.textContent = 'Telecharger';
                btn.disabled = false;
                btn.className = 'btn btn-primary';
                var msg = result.data.url || result.data.erreur || result.data.detail || JSON.stringify(result.data);
                alert('Erreur : ' + msg);
            }
        })
        .catch(function() {
            btn.textContent = 'Telecharger';
            btn.disabled = false;
            alert('Erreur reseau.');
        });
    });
});
