/**
 * VideoDL Pro - AI Module
 * Transcribe, Summarize, QA and Quiz handlers
 */
import { getCsrfToken, renderErrorBox } from './utils.js';

export function initAI() {
    initTranscribe();
    initSummarize();
    initQA();
    initQuiz();
}

function initTranscribe() {
    var form = document.getElementById('transcribe-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Lancement...';

        var url = form.querySelector('#url').value;
        var langue = form.querySelector('#langue').value;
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
                renderErrorBox(statusEl, res.data.erreur || 'Impossible de lancer la transcription.', 'transcriptions');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Transcrire';
            statusEl.textContent = 'Erreur de traitement.';
        });
    });
}

function pollTranscriptionResult(videoId, btn, statusEl, textEl) {
    var count = 0;
    var interval = setInterval(function() {
        count++;
        fetch('/api/ai/transcribe/' + videoId + '/result/')
        .then(function(resp) { return resp.json(); })
        .then(function(data) {
            if (data.text) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Transcrire';
                statusEl.textContent = 'Terminé ! (Source : ' + (data.source || 'IA') + ')';
                textEl.textContent = data.text;
            } else if (data.erreur) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Transcrire';
                renderErrorBox(statusEl, data.erreur, 'transcriptions');
            } else if (count > 15) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Transcrire';
                statusEl.textContent = 'Traitement trop long ou nécessite une clé GEMINI_API_KEY dans votre profil.';
            }
        })
        .catch(function() {});
    }, 2000);
}

function initSummarize() {
    var form = document.getElementById('summarize-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Génération...';

        var url = form.querySelector('#url').value;
        var resultCard = document.getElementById('summarize-result');
        var statusEl = document.getElementById('summarize-status');
        var textEl = document.getElementById('summarize-text');

        resultCard.classList.remove('d-none');
        statusEl.textContent = 'Génération du résumé par l\'IA...';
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
            if (res.ok) {
                var videoId = res.data.video_id;
                pollSummarizeResult(videoId, btn, statusEl, textEl);
            } else {
                btn.disabled = false;
                btn.textContent = 'Résumer';
                renderErrorBox(statusEl, res.data.erreur || 'Erreur lors de la demande de résumé', 'summaries');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Résumer';
            statusEl.textContent = 'Erreur de traitement.';
        });
    });
}

function pollSummarizeResult(videoId, btn, statusEl, textEl) {
    var count = 0;
    var interval = setInterval(function() {
        count++;
        fetch('/api/ai/summarize/' + videoId + '/result/')
        .then(function(resp) { return resp.json(); })
        .then(function(data) {
            if (data.text) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Résumer';
                statusEl.textContent = 'Résumé généré avec succès :';
                textEl.textContent = data.text;
            } else if (data.erreur) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Résumer';
                renderErrorBox(statusEl, data.erreur, 'summaries');
            } else if (count > 15) {
                clearInterval(interval);
                btn.disabled = false;
                btn.textContent = 'Résumer';
                statusEl.textContent = 'Traitement dépassé. Ajoutez votre clé API Gemini personnelle dans votre profil.';
            }
        })
        .catch(function() {});
    }, 2000);
}

function initQA() {
    var form = document.getElementById('qa-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Analyse de la question...';

        var url = form.querySelector('#url').value;
        var question = form.querySelector('#question').value;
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
                resultCard.classList.remove('d-none');
                renderErrorBox(answerDisplay, res.data.erreur || 'Impossible d\'obtenir une réponse', 'qa');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Poser la question';
            renderErrorBox(answerDisplay, 'Erreur réseau.', 'qa');
        });
    });
}

function initQuiz() {
    var form = document.getElementById('quiz-form');
    if (!form) return;

    var currentQuizId = null;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        btn.textContent = 'Génération du quiz...';

        var url = form.querySelector('#url').value;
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
            btn.textContent = 'Générer le quiz';
            if (res.ok) {
                currentQuizId = res.data.quiz_id;
                resultCard.classList.remove('d-none');
                renderQuizQuestions(res.data.questions, questionsContainer, currentQuizId, scoreContainer);
            } else {
                resultCard.classList.remove('d-none');
                renderErrorBox(questionsContainer, res.data.erreur || 'Impossible de générer le quiz', 'quizzes');
            }
        })
        .catch(function() {
            btn.disabled = false;
            btn.textContent = 'Générer le quiz';
            renderErrorBox(questionsContainer, 'Erreur réseau.', 'quizzes');
        });
    });
}

function renderQuizQuestions(questions, container, quizId, scoreContainer) {
    var html = '';
    questions.forEach(function(q, idx) {
        html += '<div class="card mb-3 shadow-sm">' +
            '<div class="card-body">' +
            '<h6 class="card-title">Question ' + (idx + 1) + ' : ' + q.question + '</h6>' +
            '<div class="quiz-options-group" data-question-index="' + idx + '">';

        q.options.forEach(function(opt, optIdx) {
            html += '<div class="form-check my-2">' +
                '<input class="form-check-input" type="radio" name="q_' + idx + '" id="q_' + idx + '_opt_' + optIdx + '" value="' + optIdx + '">' +
                '<label class="form-check-label" for="q_' + idx + '_opt_' + optIdx + '">' + opt + '</label>' +
                '</div>';
        });

        html += '</div></div></div>';
    });

    html += '<button type="button" id="submit-quiz-btn" class="btn btn-success btn-lg mt-3 w-100"><i class="bi bi-check-circle me-1"></i> Soumettre mes réponses</button>';
    container.innerHTML = html;

    var submitBtn = document.getElementById('submit-quiz-btn');
    if (submitBtn) {
        submitBtn.addEventListener('click', function() {
            var reponses = {};
            questions.forEach(function(q, idx) {
                var selected = container.querySelector('input[name="q_' + idx + '"]:checked');
                if (selected) {
                    reponses[idx] = parseInt(selected.value);
                }
            });

            fetch('/api/ai/quiz/submit/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({quiz_id: quizId, reponses: reponses})
            })
            .then(function(resp) { return resp.json(); })
            .then(function(data) {
                scoreContainer.classList.remove('d-none');
                scoreContainer.innerHTML = '<div class="alert alert-info text-center fs-4 fw-bold">' +
                    '<i class="bi bi-trophy text-warning me-2"></i> Votre score : ' + data.score + ' / ' + data.total +
                    '</div>';
            });
        });
    }
}
