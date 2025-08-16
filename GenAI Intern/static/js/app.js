// App State Management
class AppState {
    constructor() {
        this.currentTab = 'home';
        this.analysisResults = null;
        this.competitorResults = null;
        this.isLoading = false;
    }

    setTab(tab) {
        this.currentTab = tab;
        this.updateUI();
    }

    setAnalysisResults(results) {
        this.analysisResults = results;
        this.updateResultsDisplay();
    }

    setCompetitorResults(results) {
        this.competitorResults = results;
        this.updateResultsDisplay();
    }

    updateUI() {
        // Update tab navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.dataset.tab === this.currentTab) {
                link.classList.add('active');
            }
        });

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(this.currentTab).classList.add('active');
    }

    updateResultsDisplay() {
        const resultsContainer = document.getElementById('resultsContainer');
        
        if (!this.analysisResults && !this.competitorResults) {
            resultsContainer.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-chart-bar"></i>
                    <h3>No Analysis Results Yet</h3>
                    <p>Start by analyzing a Shopify store to see results here</p>
                </div>
            `;
            return;
        }

        let html = '<div class="results-grid">';

        if (this.analysisResults) {
            html += this.generateStoreAnalysisHTML(this.analysisResults);
        }

        if (this.competitorResults) {
            html += this.generateCompetitorAnalysisHTML(this.competitorResults);
        }

        html += '</div>';
        resultsContainer.innerHTML = html;
    }

    generateStoreAnalysisHTML(results) {
        return `
            <div class="result-card">
                <h3><i class="fas fa-store"></i> Store Overview</h3>
                <div class="metric">
                    <span class="metric-label">Store URL:</span>
                    <span class="metric-value">${results.website_url}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Analysis Date:</span>
                    <span class="metric-value">${new Date(results.created_at).toLocaleDateString()}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total Products:</span>
                    <span class="metric-value">${results.products?.length || 0}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Social Media Links:</span>
                    <span class="metric-value">${results.social_media?.length || 0}</span>
                </div>
            </div>

            ${results.products && results.products.length > 0 ? `
            <div class="result-card">
                <h3><i class="fas fa-box"></i> Products (Top 5)</h3>
                ${results.products.slice(0, 5).map(product => `
                    <div class="metric">
                        <span class="metric-label">${product.title || 'undefined'}</span>
                        <span class="metric-value">$${product.price || '0'}</span>
                    </div>
                `).join('')}
            </div>
            ` : ''}

            ${results.social_media && results.social_media.length > 0 ? `
            <div class="result-card">
                <h3><i class="fas fa-share-alt"></i> Social Media</h3>
                ${results.social_media.map(social => `
                    <div class="metric">
                        <span class="metric-label">${social.platform}:</span>
                        <span class="metric-value">
                            <a href="${social.url}" target="_blank" style="color: var(--text-primary);">
                                ${social.url}
                            </a>
                        </span>
                    </div>
                `).join('')}
            </div>
            ` : ''}

            ${results.contact_info ? `
            <div class="result-card">
                <h3><i class="fas fa-envelope"></i> Contact Information</h3>
                ${results.contact_info.email ? `
                    <div class="metric">
                        <span class="metric-label">Email:</span>
                        <span class="metric-value">${results.contact_info.email}</span>
                    </div>
                ` : ''}
                ${results.contact_info.phone ? `
                    <div class="metric">
                        <span class="metric-label">Phone:</span>
                        <span class="metric-value">${results.contact_info.phone}</span>
                    </div>
                ` : ''}
                ${results.contact_info.address ? `
                    <div class="metric">
                        <span class="metric-label">Address:</span>
                        <span class="metric-value">${results.contact_info.address}</span>
                    </div>
                ` : ''}
            </div>
            ` : ''}

            ${results.ai_insights ? `
            <div class="result-card">
                <h3><i class="fas fa-brain"></i> AI Insights</h3>
                <p style="color: var(--text-secondary); line-height: 1.6; margin-top: 1rem;">
                    ${results.ai_insights}
                </p>
            </div>
            ` : ''}
        `;
    }

    generateCompetitorAnalysisHTML(results) {
        return `
            <div class="result-card">
                <h3><i class="fas fa-chart-line"></i> Competitor Analysis</h3>
                <div class="metric">
                    <span class="metric-label">Main Store:</span>
                    <span class="metric-value">${results.website_url}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Competitors Found:</span>
                    <span class="metric-value">${results.competitors?.length || 0}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Analysis Date:</span>
                    <span class="metric-value">${new Date(results.created_at).toLocaleDateString()}</span>
                </div>
            </div>

            ${results.competitors && results.competitors.length > 0 ? 
                results.competitors.map(competitor => `
                    <div class="result-card">
                        <h3><i class="fas fa-store"></i> ${competitor.name || 'Competitor'}</h3>
                        <div class="metric">
                            <span class="metric-label">Website:</span>
                            <span class="metric-value">
                                <a href="${competitor.website}" target="_blank" style="color: var(--text-primary);">
                                    ${competitor.website}
                                </a>
                            </span>
                        </div>
                        ${competitor.similarity_score ? `
                        <div class="metric">
                            <span class="metric-label">Similarity Score:</span>
                            <span class="metric-value">${Math.round(competitor.similarity_score * 100)}%</span>
                        </div>
                        ` : ''}
                        ${competitor.analysis_summary ? `
                        <p style="color: var(--text-secondary); line-height: 1.6; margin-top: 1rem;">
                            ${competitor.analysis_summary}
                        </p>
                        ` : ''}
                    </div>
                `).join('') : ''
            }

            ${results.ai_insights ? `
            <div class="result-card">
                <h3><i class="fas fa-lightbulb"></i> Competitive Insights</h3>
                <p style="color: var(--text-secondary); line-height: 1.6; margin-top: 1rem;">
                    ${results.ai_insights}
                </p>
            </div>
            ` : ''}
        `;
    }
}

// API Service
class APIService {
    constructor() {
        this.baseURL = '';  // Since we're serving from the same domain
    }

    async analyzeStore(data) {
        const response = await fetch('/api/v1/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Analysis failed');
        }

        return await response.json();
    }

    async analyzeCompetitors(data) {
        const response = await fetch('/api/v1/competitors', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Competitor analysis failed');
        }

        return await response.json();
    }

    async checkHealth() {
        const response = await fetch('/api/v1/health');
        return await response.json();
    }
}

// Notification Service
class NotificationService {
    show(message, type = 'info', duration = 5000) {
        const notification = document.getElementById('notification');
        const icon = notification.querySelector('.notification-icon');
        const messageEl = notification.querySelector('.notification-message');

        // Set icon based on type
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };

        icon.className = `notification-icon ${icons[type]}`;
        messageEl.textContent = message;
        notification.className = `notification ${type} show`;

        // Auto hide
        if (duration > 0) {
            setTimeout(() => {
                this.hide();
            }, duration);
        }
    }

    hide() {
        const notification = document.getElementById('notification');
        notification.classList.remove('show');
    }
}

// Loading Service
class LoadingService {
    show(message = 'Loading...') {
        const overlay = document.getElementById('loadingOverlay');
        const messageEl = document.getElementById('loadingMessage');
        messageEl.textContent = message;
        overlay.classList.add('active');
    }

    hide() {
        const overlay = document.getElementById('loadingOverlay');
        overlay.classList.remove('active');
    }

    updateMessage(message) {
        const messageEl = document.getElementById('loadingMessage');
        messageEl.textContent = message;
    }
}

// Form Validation
class FormValidator {
    static validateURL(url) {
        try {
            new URL(url);
            return true;
        } catch {
            return false;
        }
    }

    static validateShopifyURL(url) {
        if (!this.validateURL(url)) return false;
        const urlObj = new URL(url);
        return urlObj.hostname.includes('shopify') || 
               urlObj.hostname.includes('.myshopify.com') ||
               url.includes('shopify');
    }

    static showFieldError(field, message) {
        // Remove existing error
        const existingError = field.parentNode.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }

        // Add error styling
        field.style.borderColor = 'var(--error)';
        field.style.boxShadow = '0 0 0 3px rgba(239, 68, 68, 0.1)';

        // Add error message
        const errorEl = document.createElement('small');
        errorEl.className = 'field-error';
        errorEl.style.color = 'var(--error)';
        errorEl.textContent = message;
        field.parentNode.appendChild(errorEl);
    }

    static clearFieldError(field) {
        const existingError = field.parentNode.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }
        field.style.borderColor = '';
        field.style.boxShadow = '';
    }
}

// Initialize App
document.addEventListener('DOMContentLoaded', function() {
    const appState = new AppState();
    const apiService = new APIService();
    const notificationService = new NotificationService();
    const loadingService = new LoadingService();

    // Tab Navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const tab = this.dataset.tab;
            appState.setTab(tab);
        });
    });

    // Store Analysis Form
    document.getElementById('analyzeForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData(this);
        const data = {
            website_url: formData.get('website_url'),
            deep_analysis: formData.get('deep_analysis') === 'on',
            include_competitors: formData.get('include_competitors') === 'on'
        };

        // Validate form
        const urlField = document.getElementById('storeUrl');
        FormValidator.clearFieldError(urlField);

        if (!FormValidator.validateURL(data.website_url)) {
            FormValidator.showFieldError(urlField, 'Please enter a valid URL');
            return;
        }

        if (!FormValidator.validateShopifyURL(data.website_url)) {
            notificationService.show('Warning: This doesn\'t appear to be a Shopify store URL', 'warning');
        }

        try {
            loadingService.show('Analyzing store... This may take a few moments');
            
            // Simulate progress updates
            setTimeout(() => loadingService.updateMessage('Extracting product catalog...'), 2000);
            setTimeout(() => loadingService.updateMessage('Analyzing policies and FAQs...'), 4000);
            setTimeout(() => loadingService.updateMessage('Discovering social media...'), 6000);
            setTimeout(() => loadingService.updateMessage('Generating AI insights...'), 8000);

            const results = await apiService.analyzeStore(data);
            
            appState.setAnalysisResults(results);
            appState.setTab('results');
            notificationService.show('Store analysis completed successfully!', 'success');
            
        } catch (error) {
            console.error('Analysis error:', error);
            let errorMessage = 'Analysis failed. Please try again.';
            if (error.message && typeof error.message === 'string') {
                errorMessage = error.message;
            } else if (typeof error === 'string') {
                errorMessage = error;
            }
            notificationService.show(errorMessage, 'error');
        } finally {
            loadingService.hide();
        }
    });

    // Competitor Analysis Form
    document.getElementById('competitorForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData(this);
        const data = {
            website_url: formData.get('website_url'),
            max_competitors: parseInt(formData.get('max_competitors')),
            analysis_depth: formData.get('analysis_depth')
        };

        // Validate form
        const urlField = document.getElementById('competitorUrl');
        FormValidator.clearFieldError(urlField);

        if (!FormValidator.validateURL(data.website_url)) {
            FormValidator.showFieldError(urlField, 'Please enter a valid URL');
            return;
        }

        try {
            loadingService.show('Finding competitors... This may take several minutes');
            
            // Simulate progress updates
            setTimeout(() => loadingService.updateMessage('Discovering competitor stores...'), 3000);
            setTimeout(() => loadingService.updateMessage('Analyzing competitor products...'), 6000);
            setTimeout(() => loadingService.updateMessage('Comparing strategies...'), 9000);
            setTimeout(() => loadingService.updateMessage('Generating competitive insights...'), 12000);

            const results = await apiService.analyzeCompetitors(data);
            
            appState.setCompetitorResults(results);
            appState.setTab('results');
            notificationService.show('Competitor analysis completed successfully!', 'success');
            
        } catch (error) {
            console.error('Competitor analysis error:', error);
            let errorMessage = 'Competitor analysis failed. Please try again.';
            if (error.message && typeof error.message === 'string') {
                errorMessage = error.message;
            } else if (typeof error === 'string') {
                errorMessage = error;
            }
            notificationService.show(errorMessage, 'error');
        } finally {
            loadingService.hide();
        }
    });

    // Notification close button
    document.querySelector('.notification-close').addEventListener('click', function() {
        notificationService.hide();
    });

    // Form input event listeners for real-time validation
    document.getElementById('storeUrl').addEventListener('input', function() {
        FormValidator.clearFieldError(this);
    });

    document.getElementById('competitorUrl').addEventListener('input', function() {
        FormValidator.clearFieldError(this);
    });

    // Health check on app start
    apiService.checkHealth()
        .then(response => {
            console.log('API Health Check:', response);
        })
        .catch(error => {
            console.warn('API Health Check failed:', error);
            notificationService.show('API connection issue detected. Some features may not work properly.', 'warning');
        });

    // Initialize UI
    appState.updateUI();
    
    console.log('Shopify Insights Fetcher App initialized successfully!');
});
