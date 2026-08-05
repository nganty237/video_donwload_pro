/* VideoDL Pro - Application JS */

function getCsrfToken() {
    var csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
    return csrfInput ? csrfInput.value : '';
}

function accepterCookies() {
    fetch('/api/accounts/me/cookie-consent/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        }
    }).then(function() {
        var banner = document.getElementById('cookie-banner');
        if (banner) banner.style.display = 'none';
    });
}

function refuserCookies() {
    var banner = document.getElementById('cookie-banner');
    if (banner) banner.style.display = 'none';
}

document.addEventListener('DOMContentLoaded', function() {
    // ---------------------------------------------------
    // 1. Telechargement Form
    // ---------------------------------------------------
    var downloadForm = document.getElementById('download-form');
    if (downloadForm) {
        downloadForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = downloadForm.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.textContent = 'Telechargement en cours...';

            var url = downloadForm.querySelector('#url').value;
            var mediaTypeEl = downloadForm.querySelector('input[name="format"]:checked');
            var mediaType = mediaTypeEl ? mediaTypeEl.value : 'video';
            var quality = downloadForm.querySelector('#qualite').value;

            fetch('/api/download/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({url: url, media_type: mediaType, quality: quality})
            })
            .then(function(resp) {
                return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
            })
            .then(function(res) {
                if (res.ok) {
                    btn.textContent = 'Telechargement lance !';
                    btn.className = 'btn btn-success';
                    downloadForm.querySelector('#url').value = '';
                } else {
                    btn.textContent = 'Telecharger';
                    btn.disabled = false;
                    btn.className = 'btn btn-primary';
                    var msg = res.data.erreur || res.data.detail || JSON.stringify(res.data);
                    alert('Erreur : ' + msg);
                }
            })
            .catch(function() {
                btn.textContent = 'Telecharger';
                btn.disabled = false;
                alert('Erreur reseau.');
            });
        });
    }

    // ---------------------------------------------------
    // 2. Transcription Form
    // ---------------------------------------------------
    var transcribeForm = document.getElementById('transcribe-form');
    if (transcribeForm) {
        transcribeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = transcribeForm.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.textContent = 'Lancement...';

            var url = transcribeForm.querySelector('#url').value;
            var langue = transcribeForm.querySelector('#langue').value;
            var resultCard = document.getElementById('transcribe-result');
            var statusEl = document.getElementById('transcribe-status');
            var textEl = document.getElementById('transcribe-text');

            resultCard.classList.remove('d-none');
            statusEl.textContent = 'Traitement en cours par l\'IA...';
            textEl.textContent = '';

            fetch('/api/ai/transcribe/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({url: url, langue: langue})
            })
            .then(function(resp) {
                return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
            })
            .then(function(res) {
                if (res.ok) {
                    var videoId = res.data.video_id;
                    pollTranscriptionResult(videoId, btn, statusEl, textEl);
                } else {
                    btn.disabled = false;
                    btn.textContent = 'Transcrire';
                    statusEl.textContent = 'Erreur: ' + (res.data.erreur || 'Impossible de lancer');
                }
            })
            .catch(function() {
                btn.disabled = false;
                btn.textContent = 'Transcrire';
                statusEl.textContent = 'Erreur reseau.';
            });
        });
    }

    function pollTranscriptionResult(videoId, btn, statusEl, textEl) {
        var interval = setInterval(function() {
            fetch('/api/ai/transcribe/' + videoId + '/result/')
            .then(function(resp) { return resp.json(); })
            .then(function(data) {
                if (data.text) {
                    clearInterval(interval);
                    btn.disabled = false;
                    btn.textContent = 'Transcrire';
                    statusEl.textContent = 'Termine ! (Source: ' + (data.source || 'IA') + ')';
                    textEl.textContent = data.text;
                } else if (data.erreur) {
                    clearInterval(interval);
                    btn.disabled = false;
                    btn.textContent = 'Transcrire';
                    statusEl.textContent = 'Erreur : ' + data.erreur;
                }
            })
            .catch(function() {});
        }, 3000);
    }

    // ---------------------------------------------------
    // 3. Resume Form
    // ---------------------------------------------------
    var summarizeForm = document.getElementById('summarize-form');
    if (summarizeForm) {
        summarizeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = summarizeForm.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.textContent = 'Génération...';

            var url = summarizeForm.querySelector('#url').value;
            var resultCard = document.getElementById('summarize-result');
            var statusEl = document.getElementById('summarize-status');
            var textEl = document.getElementById('summarize-text');

            resultCard.classList.remove('d-none');
            statusEl.textContent = 'Generation du resume par l\'IA...';
            textEl.textContent = '';

            fetch('/api/ai/summarize/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({url: url})
            })
            .then(function(resp) {
                return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
            })
            .then(function(res) {
                btn.disabled = false;
                btn.textContent = 'Resumer';
                if (res.ok) {
                    statusEl.textContent = 'Resume genere avec succes :';
                    textEl.textContent = res.data.status || 'Traitement en cours...';
                } else {
                    statusEl.textContent = 'Erreur : ' + (res.data.erreur || 'Erreur lors du traitement');
                }
            })
            .catch(function() {
                btn.disabled = false;
                btn.textContent = 'Resumer';
                statusEl.textContent = 'Erreur reseau.';
            });
        });
    }

    // ---------------------------------------------------
    // 4. Q&A Form
    // ---------------------------------------------------
    var qaForm = document.getElementById('qa-form');
    if (qaForm) {
        qaForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = qaForm.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.textContent = 'Analyse de la question...';

            var url = qaForm.querySelector('#url').value;
            var question = qaForm.querySelector('#question').value;
            var resultCard = document.getElementById('qa-result');
            var questionDisplay = document.getElementById('qa-question-display');
            var answerDisplay = document.getElementById('qa-answer-display');

            fetch('/api/ai/qa/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({url: url, question: question})
            })
            .then(function(resp) {
                return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
            })
            .then(function(res) {
                btn.disabled = false;
                btn.textContent = 'Poser la question';
                if (res.ok) {
                    resultCard.classList.remove('d-none');
                    questionDisplay.textContent = res.data.question;
                    answerDisplay.textContent = res.data.answer;
                } else {
                    alert('Erreur : ' + (res.data.erreur || 'Impossible d\'obtenir une reponse'));
                }
            })
            .catch(function() {
                btn.disabled = false;
                btn.textContent = 'Poser la question';
                alert('Erreur reseau.');
            });
        });
    }

    // ---------------------------------------------------
    // 5. Quiz Form
    // ---------------------------------------------------
    var quizForm = document.getElementById('quiz-form');
    var currentQuizId = null;

    if (quizForm) {
        quizForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = quizForm.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.textContent = 'Generation du quiz...';

            var url = quizForm.querySelector('#url').value;
            var resultCard = document.getElementById('quiz-result');
            var questionsContainer = document.getElementById('quiz-questions-container');
            var scoreContainer = document.getElementById('quiz-score-container');

            scoreContainer.classList.add('d-none');
            questionsContainer.innerHTML = '';

            fetch('/api/ai/quiz/generate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({url: url})
            })
            .then(function(resp) {
                return resp.json().then(function(data) { return {ok: resp.ok, data: data}; });
            })
            .then(function(res) {
                btn.disabled = false;
                btn.textContent = 'Generer le quiz';
                if (res.ok) {
                    currentQuizId = res.data.quiz_id;
                    resultCard.classList.remove('d-none');
                    renderQuizQuestions(res.data.questions, questionsContainer);
                } else {
                    alert('Erreur : ' + (res.data.erreur || 'Impossible de generer le quiz'));
                }
            })
            .catch(function() {
                btn.disabled = false;
                btn.textContent = 'Generer le quiz';
                alert('Erreur reseau.');
            });
        });
    }

    function renderQuizQuestions(questions, container) {
        container.innerHTML = '';
        questions.forEach(function(q, index) {
            var qDiv = document.createElement('div');
            qDiv.className = 'mb-4 p-3 border rounded';
            var html = '<h6>Question ' + (index + 1) + ' : ' + q.question + '</h6>';
            q.options.forEach(function(opt, optIdx) {
                html += '<div class="form-check">' +
                    '<input class="form-check-input" type="radio" name="q_' + index + '" id="q_' + index + '_' + optIdx + '" value="' + optIdx + '" required>' +
                    '<label class="form-check-label" for="q_' + index + '_' + optIdx + '">' + opt + '</label>' +
                    '</div>';
            });
            qDiv.innerHTML = html;
            container.appendChild(qDiv);
        });
    }

    var quizValidateForm = document.getElementById('quiz-validate-form');
    if (quizValidateForm) {
        quizValidateForm.addEventListener('submit', function(e) {
            e.preventDefault();
            if (!currentQuizId) return;

            var answers = [];
            var qContainers = document.querySelectorAll('#quiz-questions-container > div');
            qContainers.forEach(function(qDiv, index) {
                var checked = qDiv.querySelector('input[name="q_' + index + '"]:checked');
                answers.push(checked ? parseInt(checked.value) : -1);
            });

            fetch('/api/ai/quiz/validate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({quiz_result_id: currentQuizId, reponses: answers})
            })
            .then(function(resp) { return resp.json(); })
            .then(function(data) {
                var scoreContainer = document.getElementById('quiz-score-container');
                scoreContainer.classList.remove('d-none');
                scoreContainer.innerHTML = '<h4>Votre Score : ' + data.score + ' / ' + data.total + '</h4>';
            });
        });
    }
});

