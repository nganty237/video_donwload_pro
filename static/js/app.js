/**
 * VideoDL Pro - App Main Entry Point
 * Clean modular architecture
 */
import { initDownloader, initDownloadHistory } from './modules/downloader.js';
import { initAI } from './modules/ai.js';
import { initQuotas } from './modules/quotas.js';
import { initAccounts } from './modules/accounts.js';

document.addEventListener('DOMContentLoaded', function() {
    initDownloader();
    initDownloadHistory();
    initAI();
    initQuotas();
    initAccounts();
});
