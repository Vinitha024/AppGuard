function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
        content.classList.add('hidden');
    });
    
    if (tabId === 'search') {
        document.querySelector('.tab-btn:nth-child(1)').classList.add('active');
        const tab = document.getElementById('search-tab');
        tab.classList.remove('hidden');
        tab.classList.add('active');
    } else {
        document.querySelector('.tab-btn:nth-child(2)').classList.add('active');
        const tab = document.getElementById('upload-tab');
        tab.classList.remove('hidden');
        tab.classList.add('active');
    }
}

document.getElementById('apk-file').addEventListener('change', function(e) {
    const fileName = e.target.files[0] ? e.target.files[0].name : "No file selected";
    document.getElementById('file-name').textContent = fileName;
});

async function submitForm(url, options) {
    document.getElementById('loading').classList.remove('hidden');
    document.getElementById('error').classList.add('hidden');
    document.getElementById('results-section').classList.add('hidden');
    
    try {
        const response = await fetch(url, options);
        const data = await response.json();
        
        if (response.ok && !data.error) {
            renderResults(data);
        } else {
            showError(data.error || "An error occurred during analysis.");
        }
    } catch (err) {
        showError("Failed to connect to the server.");
    } finally {
        document.getElementById('loading').classList.add('hidden');
    }
}

document.getElementById('search-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const appName = document.getElementById('app-name').value;
    
    submitForm('/api/analyze/name', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ app_name: appName })
    });
});

document.getElementById('upload-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const fileInput = document.getElementById('apk-file');
    if (!fileInput.files.length) return;
    
    const formData = new FormData();
    formData.append('apk_file', fileInput.files[0]);
    
    submitForm('/api/analyze/apk', {
        method: 'POST',
        body: formData
    });
});

function showError(msg) {
    const errDiv = document.getElementById('error');
    document.getElementById('error-text').textContent = msg;
    errDiv.classList.remove('hidden');
}

function getIconForPermission(label) {
    const mapping = {
        'Microphone': 'fa-microphone',
        'Contacts': 'fa-address-book',
        'Call logs': 'fa-phone-flip',
        'SMS': 'fa-message',
        'Fine location': 'fa-location-dot',
        'Location': 'fa-map-pin',
        'Camera': 'fa-camera',
        'Overlay': 'fa-layer-group',
        'Bluetooth': 'fa-bluetooth',
        'Network state': 'fa-wifi',
        'Storage': 'fa-folder-open',
        'Basic internet': 'fa-globe',
        'Vibration': 'fa-mobile-screen',
        'Wake Lock': 'fa-battery-full',
        'Startup': 'fa-power-off'
    };
    return mapping[label] || 'fa-shield-halved';
}

function renderResults(data) {
    document.getElementById('results-section').classList.remove('hidden');
    document.getElementById('res-app-name').textContent = data.name || "Unknown App";
    
    if (data.scan_id) {
        document.getElementById('download-btn').href = `/api/report/${data.scan_id}`;
        document.getElementById('download-btn').style.display = 'inline-flex';
    } else {
        document.getElementById('download-btn').style.display = 'none';
    }

    // Score meter
    const score = data.analysis.score;
    document.getElementById('res-score').textContent = score;
    
    const meterFill = document.getElementById('meter-fill');
    const maxOffset = 125.6; 
    const offset = maxOffset - (score / 100) * maxOffset;
    
    // Reset animation
    meterFill.style.transition = 'none';
    meterFill.style.strokeDashoffset = maxOffset;
    
    setTimeout(() => {
        meterFill.style.transition = 'stroke-dashoffset 1.5s cubic-bezier(0.4, 0, 0.2, 1)';
        meterFill.style.strokeDashoffset = offset;
    }, 50);

    const verdictEl = document.getElementById('res-verdict');
    verdictEl.textContent = data.analysis.verdict;
    
    if (score < 50) {
        meterFill.style.stroke = "url(#gradRed)";
        verdictEl.style.color = "var(--red)";
        verdictEl.style.boxShadow = "0 0 15px rgba(239, 68, 68, 0.2)";
    } else if (score < 80) {
        meterFill.style.stroke = "url(#gradYellow)";
        verdictEl.style.color = "var(--yellow)";
        verdictEl.style.boxShadow = "0 0 15px rgba(245, 158, 11, 0.2)";
    } else {
        meterFill.style.stroke = "url(#gradGreen)";
        verdictEl.style.color = "var(--green)";
        verdictEl.style.boxShadow = "0 0 15px rgba(16, 185, 129, 0.2)";
    }

    // Policy
    const warningEl = document.getElementById('policy-warning');
    if (data.policy.sells_data) {
        warningEl.classList.remove('hidden');
    } else {
        warningEl.classList.add('hidden');
    }

    const bulletsList = document.getElementById('res-policy-bullets');
    bulletsList.innerHTML = '';
    data.policy.summary.forEach(bullet => {
        const li = document.createElement('li');
        li.textContent = bullet;
        bulletsList.appendChild(li);
    });

    // Permissions
    const permsDiv = document.getElementById('res-permissions');
    permsDiv.innerHTML = '';
    
    if (data.analysis.permissions.length === 0) {
        permsDiv.innerHTML = '<p>No specific permissions found.</p>';
    }

    data.analysis.permissions.forEach(perm => {
        const item = document.createElement('div');
        item.className = 'perm-item';
        
        const catClass = perm.category.toLowerCase();
        const iconClass = getIconForPermission(perm.label);
        
        item.innerHTML = `
            <div class="perm-icon ${catClass}">
                <i class="fa-solid ${iconClass}"></i>
            </div>
            <div class="perm-details">
                <h4>${perm.label} <span class="perm-cat ${catClass}">${perm.category} Risk</span></h4>
                <p>${perm.desc}</p>
            </div>
        `;
        permsDiv.appendChild(item);
    });
}
