document.addEventListener('DOMContentLoaded', () => {
    fetchNeedsTuningQueries();
});

let currentSqlId = null;

async function fetchNeedsTuningQueries() {
    try {
        const response = await fetch('/api/needs_tuning');
        const queries = await response.json();
        
        const container = document.getElementById('query-list-container');
        container.innerHTML = '';
        
        queries.forEach(q => {
            const div = document.createElement('div');
            div.className = 'query-item';
            div.onclick = () => selectQuery(q, div);
            
            div.innerHTML = `
                <div class="query-item-header">
                    <span class="query-id">${q.sql_id}</span>
                    <span class="query-cpu">CPU: ${q.cpu_time}</span>
                </div>
                <div class="query-issue">${q.issue_summary}</div>
                <div class="query-preview">${q.sql_text}</div>
            `;
            container.appendChild(div);
        });
    } catch (error) {
        console.error("Error fetching needs_tuning:", error);
    }
}

function selectQuery(queryConfig, element) {
    if (currentSqlId === queryConfig.sql_id) return;
    currentSqlId = queryConfig.sql_id;

    // Highlight selected item
    document.querySelectorAll('.query-item').forEach(el => el.classList.remove('active'));
    element.classList.add('active');

    // UI State Management
    document.getElementById('workspace-idle').classList.add('hidden');
    document.getElementById('workspace-results').classList.add('hidden');
    document.getElementById('workspace-analyzing').classList.remove('hidden');

    // Setup SQL Text
    document.getElementById('original-sql-text').textContent = queryConfig.sql_text;
    document.getElementById('target-sql-id').textContent = `SQL ID: ${queryConfig.sql_id}`;
    document.getElementById('val-current-cost').textContent = queryConfig.current_cost ? queryConfig.current_cost.toLocaleString() : '--';

    // Simulate Network/AI processing delay using setTimeout
    setTimeout(() => {
        fetchAITuningSuggestions(queryConfig.sql_id);
    }, 2000); // 2 second mock delay for animation
}

async function fetchAITuningSuggestions(sql_id) {
    try {
        const response = await fetch(`/api/ai_tune/${sql_id}`);
        const data = await response.json();

        // Render Cards
        const container = document.getElementById('suggestion-cards-container');
        container.innerHTML = '';

        data.suggestions.forEach(sugg => {
            const card = document.createElement('div');
            card.className = 'suggestion-card';
            
            // Cost reduction percentage calculation
            let reductionText = '';
            if (data.current_cost && sugg.expected_cost) {
                const reduction = Math.round(((data.current_cost - sugg.expected_cost) / data.current_cost) * 100);
                reductionText = `<span class="cost-reduction">↓ ${reduction}% 비용 절감 비율</span>`;
            }

            card.innerHTML = `
                <span class="card-type">${sugg.type}</span>
                <h3>${sugg.title}</h3>
                <p><strong>진단:</strong> ${sugg.description}</p>
                <p><strong>상세:</strong> ${sugg.details}</p>
                <div class="code-snippet">
                    <code>${sugg.code_snippet}</code>
                </div>
                <div class="expected-cost-container">
                    <span class="cost-badge expected-cost">Expected Cost: <strong>${sugg.expected_cost ? sugg.expected_cost.toLocaleString() : '--'}</strong></span>
                    ${reductionText}
                </div>
            `;
            container.appendChild(card);
        });

        // Toggle UI
        document.getElementById('workspace-analyzing').classList.add('hidden');
        document.getElementById('workspace-results').classList.remove('hidden');

    } catch (error) {
        console.error("Error fetching AI tuning:", error);
        alert("Failed to get AI analysis.");
        
        // Reset to idle on error
        document.getElementById('workspace-analyzing').classList.add('hidden');
        document.getElementById('workspace-idle').classList.remove('hidden');
    }
}
