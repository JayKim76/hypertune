document.addEventListener('DOMContentLoaded', () => {
    fetchDashboardSummary();
    fetchDRCPStatus();
    fetchTopSQL();
    fetchBlockingSessions();

    // Refresh data every 5 seconds
    setInterval(() => {
        fetchDashboardSummary();
        fetchDRCPStatus();
        fetchTopSQL();
        fetchBlockingSessions();
    }, 5000);
});

async function fetchDashboardSummary() {
    try {
        const response = await fetch('/api/dashboard');
        const data = await response.json();
        
        animateValue('val-dbtime', data.db_time);
        animateValue('val-sessions', data.active_sessions);
        document.getElementById('val-drcp').textContent = data.drcp_usage;
        document.getElementById('val-alerts').textContent = data.alerts;
    } catch (error) {
        console.error("Error fetching dashboard data:", error);
    }
}

async function fetchDRCPStatus() {
    try {
        const response = await fetch('/api/drcp');
        const data = await response.json();
        
        animateValue('drcp-active', data.active_connections);
        animateValue('drcp-idle', data.idle_connections);
        animateValue('drcp-wait', data.wait_count);
    } catch (error) {
        console.error("Error fetching DRCP data:", error);
    }
}

async function fetchTopSQL() {
    try {
        const response = await fetch('/api/sql');
        const data = await response.json();
        
        const tbody = document.getElementById('sql-tbody');
        tbody.innerHTML = '';
        
        data.forEach(sql => {
            const tr = document.createElement('tr');
            
            let issueClass = sql.issue === '정상' ? 'issue-normal' : 'issue-warning';
            
            tr.innerHTML = `
                <td><code>${sql.sql_id}</code></td>
                <td>${sql.cpu_time.toLocaleString()}</td>
                <td>${sql.executions.toLocaleString()}</td>
                <td class="${issueClass}">${sql.issue}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error("Error fetching SQL data:", error);
    }
}

async function fetchBlockingSessions() {
    try {
        const response = await fetch('/api/locks');
        const data = await response.json();
        
        const tbody = document.getElementById('locks-tbody');
        tbody.innerHTML = '';
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; color:var(--text-muted);">No blocking sessions detected.</td></tr>';
            return;
        }

        data.forEach(lock => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td style="color:var(--alert-red); font-weight:bold;">${lock.sid}</td>
                <td>${lock.blocking_session}</td>
                <td>${lock.event}</td>
                <td>${lock.wait_time}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error("Error fetching Lock data:", error);
    }
}

// Simple number animation for dashboard numbers
function animateValue(id, end, duration = 1000) {
    const el = document.getElementById(id);
    // If it currently has string like "--", set it to 0
    let start = parseInt(el.textContent) || 0;
    if (start === end) return;
    
    let current = start;
    const range = end - start;
    const increment = end > start ? Math.max(1, Math.floor(range / 20)) : Math.min(-1, Math.ceil(range / 20));
    const stepTime = Math.abs(Math.floor(duration / (range / increment)));
    
    const timer = setInterval(function() {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            el.textContent = end;
            clearInterval(timer);
        } else {
            el.textContent = current;
        }
    }, stepTime);
}
