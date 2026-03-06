// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// State
let currentResults = [];
let currentPage = 1;
const resultsPerPage = 10;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkAPIStatus();
    setupEventListeners();
    loadSources();
});

// Check API Status
async function checkAPIStatus() {
    const statusEl = document.getElementById('apiStatus');
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            statusEl.classList.add('online');
            statusEl.querySelector('span:last-child').textContent = 'API Online';
        } else {
            throw new Error('API not responding');
        }
    } catch (error) {
        statusEl.classList.add('offline');
        statusEl.querySelector('span:last-child').textContent = 'API Offline';
        console.error('API Status Error:', error);
    }
}

// Setup Event Listeners
function setupEventListeners() {
    // Form submission
    document.getElementById('searchForm').addEventListener('submit', handleSearch);
    
    // Opportunity type and region change
    document.getElementById('opportunityType').addEventListener('change', loadSources);
    document.getElementById('region').addEventListener('change', loadSources);
    
    // Max results slider
    const maxResultsSlider = document.getElementById('maxResults');
    const maxResultsValue = document.getElementById('maxResultsValue');
    maxResultsSlider.addEventListener('input', (e) => {
        maxResultsValue.textContent = e.target.value;
    });
    
    // Export button
    document.getElementById('exportBtn').addEventListener('click', exportResults);
    
    // Clear button
    document.getElementById('clearBtn').addEventListener('click', clearResults);
}

// Load Available Sources
async function loadSources() {
    const opportunityType = document.getElementById('opportunityType').value;
    const region = document.getElementById('region').value;
    const container = document.getElementById('sourcesContainer');
    
    container.innerHTML = '<div class="sources-loading">Loading sources...</div>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/sources?opportunity_type=${opportunityType}&region=${region}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        console.log('Sources data:', data); // Debug log
        
        if (data.available_sources && data.available_sources.length > 0) {
            container.innerHTML = '';
            
            // Sort sources alphabetically
            const sortedSources = data.available_sources.sort();
            
            sortedSources.forEach(source => {
                const chip = document.createElement('label');
                chip.className = 'source-chip';
                chip.innerHTML = `
                    <input type="checkbox" name="sources" value="${source}">
                    <span>${formatSourceName(source)}</span>
                `;
                
                const checkbox = chip.querySelector('input');
                checkbox.addEventListener('change', () => {
                    if (checkbox.checked) {
                        chip.classList.add('selected');
                    } else {
                        chip.classList.remove('selected');
                    }
                });
                
                container.appendChild(chip);
            });
        } else {
            container.innerHTML = '<div class="sources-loading">No sources available for this combination</div>';
        }
    } catch (error) {
        console.error('Error loading sources:', error);
        container.innerHTML = `<div class="sources-loading" style="color: var(--danger);">Error loading sources: ${error.message}</div>`;
    }
}

// Format Source Name
function formatSourceName(source) {
    const names = {
        'bayt': 'Bayt.com',
        'gulftalent': 'GulfTalent',
        'naukrigulf': 'NaukriGulf',
        'dubizzle': 'Dubizzle',
        'haraj': 'Haraj',
        'tanitjobs': 'TanitJobs',
        'emploi_tn': 'Emploi.tn',
        'keejob': 'Keejob',
        'aneti': 'ANETI',
        'eures': 'EURES',
        'devpost': 'Devpost',
        'mlh': 'MLH',
        'kaggle': 'Kaggle',
        'github': 'GitHub',
        'eventbrite': 'Eventbrite'
    };
    return names[source] || source;
}

// Handle Search
async function handleSearch(e) {
    e.preventDefault();
    
    const searchBtn = document.getElementById('searchBtn');
    searchBtn.classList.add('loading');
    searchBtn.disabled = true;
    
    // Get form data
    const opportunityType = document.getElementById('opportunityType').value;
    const region = document.getElementById('region').value;
    const keyword = document.getElementById('keyword').value;
    const maxResults = parseInt(document.getElementById('maxResults').value);
    
    // Get selected sources
    const selectedSources = Array.from(document.querySelectorAll('input[name="sources"]:checked'))
        .map(input => input.value);
    
    // Build request
    const requestBody = {
        opportunity_type: opportunityType,
        region: region,
        keyword: keyword,
        max_results: maxResults
    };
    
    if (selectedSources.length > 0) {
        requestBody.sources = selectedSources;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/scrape`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentResults = data.opportunities;
            displayResults(data);
        } else {
            alert('Search failed. Please try again.');
        }
    } catch (error) {
        console.error('Search Error:', error);
        alert('Error connecting to API. Please check if the server is running.');
    } finally {
        searchBtn.classList.remove('loading');
        searchBtn.disabled = false;
    }
}

// Display Results
function displayResults(data) {
    const resultsCard = document.getElementById('resultsCard');
    resultsCard.style.display = 'block';
    
    // Scroll to results
    resultsCard.scrollIntoView({ behavior: 'smooth' });
    
    // Display stats
    displayStats(data);
    
    // Display opportunities
    currentPage = 1;
    displayOpportunities();
}

// Display Stats
function displayStats(data) {
    const statsGrid = document.getElementById('statsGrid');
    
    const stats = [
        { label: 'Total Results', value: data.count },
        { label: 'Sources Used', value: data.metadata.sources_used?.length || 0 },
        { label: 'Type', value: data.metadata.opportunity_type },
        { label: 'Region', value: data.metadata.region }
    ];
    
    statsGrid.innerHTML = stats.map(stat => `
        <div class="stat-card">
            <div class="stat-label">${stat.label}</div>
            <div class="stat-value">${stat.value}</div>
        </div>
    `).join('');
}

// Display Opportunities
function displayOpportunities() {
    const list = document.getElementById('opportunitiesList');
    const start = (currentPage - 1) * resultsPerPage;
    const end = start + resultsPerPage;
    const pageResults = currentResults.slice(start, end);
    
    if (pageResults.length === 0) {
        list.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No opportunities found</p>';
        return;
    }
    
    list.innerHTML = pageResults.map(opp => createOpportunityCard(opp)).join('');
    
    // Update pagination
    updatePagination();
}

// Create Opportunity Card
function createOpportunityCard(opp) {
    const type = opp.opportunity_type || 'job';
    
    if (type === 'job' || !opp.opportunity_type) {
        return `
            <div class="opportunity-card">
                <div class="opportunity-header">
                    <div>
                        <div class="opportunity-title">${escapeHtml(opp.title)}</div>
                        <div class="opportunity-company">${escapeHtml(opp.company || 'N/A')}</div>
                    </div>
                    <div class="opportunity-badge">${escapeHtml(opp.source)}</div>
                </div>
                <div class="opportunity-meta">
                    <span>📍 ${escapeHtml(opp.location || 'N/A')}</span>
                    <span>🌍 ${escapeHtml(opp.country || 'N/A')}</span>
                    <span>💼 ${escapeHtml(opp.job_type || 'N/A')}</span>
                    <span>📊 ${escapeHtml(opp.experience_level || 'N/A')}</span>
                </div>
                ${opp.skills && opp.skills !== 'N/A' ? `
                    <div class="opportunity-skills">
                        ${opp.skills.split(',').map(skill => `<span class="skill-tag">${escapeHtml(skill.trim())}</span>`).join('')}
                    </div>
                ` : ''}
                <a href="${escapeHtml(opp.url)}" target="_blank" class="opportunity-link">
                    View Details →
                </a>
            </div>
        `;
    } else if (type === 'hackathon') {
        return `
            <div class="opportunity-card">
                <div class="opportunity-header">
                    <div>
                        <div class="opportunity-title">${escapeHtml(opp.title)}</div>
                        <div class="opportunity-company">${escapeHtml(opp.organization || 'N/A')}</div>
                    </div>
                    <div class="opportunity-badge">🏆 Hackathon</div>
                </div>
                <div class="opportunity-meta">
                    <span>📍 ${escapeHtml(opp.location || 'N/A')}</span>
                    <span>📅 ${escapeHtml(opp.start_date || 'N/A')}</span>
                    <span>💰 ${escapeHtml(opp.prize || 'N/A')}</span>
                </div>
                ${opp.themes && opp.themes !== 'N/A' ? `
                    <div class="opportunity-skills">
                        ${opp.themes.split(',').map(theme => `<span class="skill-tag">${escapeHtml(theme.trim())}</span>`).join('')}
                    </div>
                ` : ''}
                <a href="${escapeHtml(opp.url)}" target="_blank" class="opportunity-link">
                    View Details →
                </a>
            </div>
        `;
    } else if (type === 'competition') {
        return `
            <div class="opportunity-card">
                <div class="opportunity-header">
                    <div>
                        <div class="opportunity-title">${escapeHtml(opp.title)}</div>
                        <div class="opportunity-company">${escapeHtml(opp.organization || 'Kaggle')}</div>
                    </div>
                    <div class="opportunity-badge">🎯 Competition</div>
                </div>
                <div class="opportunity-meta">
                    <span>💰 ${escapeHtml(opp.reward || 'N/A')}</span>
                    <span>👥 ${escapeHtml(opp.team_count || '0')} teams</span>
                    <span>⏰ ${escapeHtml(opp.deadline || 'N/A')}</span>
                </div>
                <a href="${escapeHtml(opp.url)}" target="_blank" class="opportunity-link">
                    View Details →
                </a>
            </div>
        `;
    } else if (type === 'open-source') {
        return `
            <div class="opportunity-card">
                <div class="opportunity-header">
                    <div>
                        <div class="opportunity-title">${escapeHtml(opp.title)}</div>
                        <div class="opportunity-company">${escapeHtml(opp.organization || 'N/A')}</div>
                    </div>
                    <div class="opportunity-badge">💻 Open Source</div>
                </div>
                <div class="opportunity-meta">
                    <span>⭐ ${escapeHtml(opp.stars || '0')} stars</span>
                    <span>🔱 ${escapeHtml(opp.forks || '0')} forks</span>
                    <span>🐛 ${escapeHtml(opp.issues || '0')} issues</span>
                    <span>💬 ${escapeHtml(opp.language || 'N/A')}</span>
                </div>
                ${opp.topics && opp.topics !== 'N/A' ? `
                    <div class="opportunity-skills">
                        ${opp.topics.split(',').map(topic => `<span class="skill-tag">${escapeHtml(topic.trim())}</span>`).join('')}
                    </div>
                ` : ''}
                <a href="${escapeHtml(opp.url)}" target="_blank" class="opportunity-link">
                    View on GitHub →
                </a>
            </div>
        `;
    } else {
        return `
            <div class="opportunity-card">
                <div class="opportunity-header">
                    <div>
                        <div class="opportunity-title">${escapeHtml(opp.title)}</div>
                        <div class="opportunity-company">${escapeHtml(opp.organization || 'N/A')}</div>
                    </div>
                    <div class="opportunity-badge">📅 Event</div>
                </div>
                <div class="opportunity-meta">
                    <span>📍 ${escapeHtml(opp.location || 'N/A')}</span>
                    <span>📅 ${escapeHtml(opp.start_date || 'N/A')}</span>
                    <span>💰 ${escapeHtml(opp.price || 'N/A')}</span>
                </div>
                <a href="${escapeHtml(opp.url)}" target="_blank" class="opportunity-link">
                    View Details →
                </a>
            </div>
        `;
    }
}

// Update Pagination
function updatePagination() {
    const pagination = document.getElementById('pagination');
    const totalPages = Math.ceil(currentResults.length / resultsPerPage);
    
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    let html = '';
    
    // Previous button
    html += `<button ${currentPage === 1 ? 'disabled' : ''} onclick="changePage(${currentPage - 1})">← Prev</button>`;
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= currentPage - 1 && i <= currentPage + 1)) {
            html += `<button class="${i === currentPage ? 'active' : ''}" onclick="changePage(${i})">${i}</button>`;
        } else if (i === currentPage - 2 || i === currentPage + 2) {
            html += `<button disabled>...</button>`;
        }
    }
    
    // Next button
    html += `<button ${currentPage === totalPages ? 'disabled' : ''} onclick="changePage(${currentPage + 1})">Next →</button>`;
    
    pagination.innerHTML = html;
}

// Change Page
function changePage(page) {
    currentPage = page;
    displayOpportunities();
    document.getElementById('opportunitiesList').scrollIntoView({ behavior: 'smooth' });
}

// Export Results
function exportResults() {
    const dataStr = JSON.stringify(currentResults, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `opportunities_${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
}

// Clear Results
function clearResults() {
    currentResults = [];
    document.getElementById('resultsCard').style.display = 'none';
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
