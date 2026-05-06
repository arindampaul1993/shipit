const codeInput = document.getElementById('code-input');
const charCount = document.getElementById('char-count');
const scanBtn = document.getElementById('scan-btn');
const loading = document.getElementById('loading');
const results = document.getElementById('results');
const emptyWarning = document.getElementById('empty-warning');

codeInput.addEventListener('input', () => {
    charCount.textContent = `${codeInput.value.length.toLocaleString()} / 15,000 chars`;
    if (codeInput.value.trim()) emptyWarning.classList.add('hidden');
});

function loadExample() {
    codeInput.value = `import anthropic

client = anthropic.Anthropic()

def ask(question):
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{"role": "user", "content": question}]
    )
    return response.content[0].text

def main():
    answer = ask("What is the capital of France?")
    print(answer)
`;
    charCount.textContent = `${codeInput.value.length.toLocaleString()} / 15,000 chars`;
    emptyWarning.classList.add('hidden');
}

async function scanCode() {
    const code = codeInput.value.trim();
    if (!code) {
        emptyWarning.classList.remove('hidden');
        return;
    }

    const language = document.getElementById('language').value;

    scanBtn.disabled = true;
    scanBtn.textContent = 'Scanning...';
    loading.classList.remove('hidden');
    results.classList.add('hidden');

    try {
        const res = await fetch('/api/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code, language }),
        });

        const data = await res.json();

        if (!res.ok) {
            alert(data.error || 'Scan failed');
            return;
        }

        renderResults(data);
    } catch (e) {
        alert('Network error: ' + e.message);
    } finally {
        scanBtn.disabled = false;
        scanBtn.textContent = 'Scan Code';
        loading.classList.add('hidden');
    }
}

function renderResults(data) {
    results.classList.remove('hidden');

    // Overall score
    const scoreEl = document.getElementById('overall-score');
    scoreEl.textContent = data.overall_score;
    scoreEl.className = 'text-5xl font-bold ' + scoreColor(data.overall_score);

    // Grade badge
    const badge = document.getElementById('grade-badge');
    badge.textContent = data.grade_letter;
    badge.className = 'text-4xl font-bold px-4 py-2 rounded border ' + gradeStyle(data.grade_letter);

    document.getElementById('grade-label').textContent = data.overall_grade;
    document.getElementById('grade-label').className = 'text-sm mt-3 ' + scoreColor(data.overall_score);

    // Meta
    document.getElementById('meta-time').textContent = `${data.analysis_time_ms}ms`;
    document.getElementById('meta-cached').textContent = data.cached ? 'Cached' : 'Fresh analysis';
    if (data.degraded) {
        document.getElementById('meta-degraded').classList.remove('hidden');
    } else {
        document.getElementById('meta-degraded').classList.add('hidden');
    }

    // Category bars
    ['resilience', 'safety', 'observability', 'cost_control'].forEach(cat => {
        const catData = data.categories[cat];
        const score = catData ? catData.score : 0;
        const bar = document.getElementById('bar-' + cat);
        bar.style.width = score + '%';
        bar.className = 'h-full rounded-full transition-all duration-500 ' + barColor(score);
        document.getElementById('score-' + cat).textContent = score + '/100';
        document.getElementById('score-' + cat).className = 'text-sm font-bold w-12 text-right ' + scoreColor(score);
    });

    // Findings
    const findingsList = document.getElementById('findings-list');
    findingsList.innerHTML = '';

    ['resilience', 'safety', 'observability', 'cost_control'].forEach(cat => {
        const catData = data.categories[cat];
        if (!catData || !catData.findings) return;

        const catLabel = cat.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase());
        const header = document.createElement('h3');
        header.className = 'text-sm text-gray-400 uppercase mt-4 mb-2 border-b border-gray-800 pb-1';
        header.textContent = catLabel;
        findingsList.appendChild(header);

        catData.findings.forEach(f => {
            const div = document.createElement('div');
            div.className = 'py-2 pl-3 border-l-2 mb-2 ' + (f.status === 'present' ? 'border-green-600' : 'border-red-600');

            const icon = f.status === 'present' ? '<span class="text-green-400 mr-2">&#10003;</span>' : '<span class="text-red-400 mr-2">&#10007;</span>';
            let html = `<div class="text-sm">${icon}<span class="text-gray-200">${f.pattern.replace(/_/g, ' ')}</span></div>`;
            if (f.message) {
                html += `<p class="text-xs text-gray-400 mt-1 ml-5">${f.message}</p>`;
            }
            if (f.suggestion && f.status === 'missing') {
                html += `<p class="text-xs text-green-300 mt-1 ml-5">${f.suggestion}</p>`;
            }
            div.innerHTML = html;
            findingsList.appendChild(div);
        });
    });
}

function scoreColor(score) {
    if (score >= 90) return 'text-green-400';
    if (score >= 75) return 'text-blue-400';
    if (score >= 50) return 'text-yellow-400';
    if (score >= 25) return 'text-orange-400';
    return 'text-red-400';
}

function barColor(score) {
    if (score >= 90) return 'bg-green-400';
    if (score >= 75) return 'bg-blue-400';
    if (score >= 50) return 'bg-yellow-400';
    if (score >= 25) return 'bg-orange-400';
    return 'bg-red-400';
}

function gradeStyle(letter) {
    const styles = {
        'A': 'text-green-400 border-green-600',
        'B': 'text-blue-400 border-blue-600',
        'C': 'text-yellow-400 border-yellow-600',
        'D': 'text-orange-400 border-orange-600',
        'F': 'text-red-400 border-red-600',
    };
    return styles[letter] || 'text-gray-400 border-gray-600';
}
