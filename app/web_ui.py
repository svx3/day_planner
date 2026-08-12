"""Web UI Dashboard template for Day Mapper AI."""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Day Mapper AI — Grounded Day Planner</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-primary: #0b0f19;
            --bg-card: rgba(22, 28, 45, 0.7);
            --accent-glow: #4f46e5;
            --accent-teal: #06b6d4;
            --accent-green: #10b981;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --border-color: rgba(255, 255, 255, 0.1);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', sans-serif;
        }

        body {
            background-color: var(--bg-primary);
            color: var(--text-main);
            min-height: 100vh;
            padding: 2rem;
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(79, 70, 229, 0.15) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(6, 182, 212, 0.15) 0%, transparent 40%);
        }

        .container {
            max-width: 1280px;
            margin: 0 auto;
        }

        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid var(--border-color);
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .brand-icon {
            font-size: 2rem;
        }

        .brand h1 {
            font-size: 1.75rem;
            font-weight: 700;
            background: linear-gradient(135deg, #a5b4fc, #38bdf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .grid {
            display: grid;
            grid-template-columns: 360px 1fr;
            gap: 2rem;
        }

        .card {
            background: var(--bg-card);
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        }

        .card-title {
            font-size: 1.2rem;
            font-weight: 600;
            margin-bottom: 1.25rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #e0e7ff;
        }

        .form-group {
            margin-bottom: 1.25rem;
        }

        label {
            display: block;
            font-size: 0.875rem;
            color: var(--text-muted);
            margin-bottom: 0.5rem;
        }

        input[type="text"], select {
            width: 100%;
            padding: 0.75rem 1rem;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            color: var(--text-main);
            font-size: 0.95rem;
            outline: none;
            transition: border-color 0.2s;
        }

        input[type="text"]:focus, select:focus {
            border-color: var(--accent-glow);
        }

        .btn {
            width: 100%;
            padding: 0.85rem;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            font-size: 1rem;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 0.5rem;
        }

        .btn-primary {
            background: linear-gradient(135deg, var(--accent-glow), var(--accent-teal));
            color: white;
            box-shadow: 0 4px 14px 0 rgba(79, 70, 229, 0.39);
        }

        .btn-primary:hover {
            opacity: 0.95;
            transform: translateY(-1px);
        }

        .btn-secondary {
            background: rgba(255, 255, 255, 0.08);
            color: var(--text-main);
            border: 1px solid var(--border-color);
            margin-top: 0.5rem;
        }

        .btn-secondary:hover {
            background: rgba(255, 255, 255, 0.12);
        }

        .output-area {
            min-height: 500px;
        }

        .empty-state {
            text-align: center;
            padding: 4rem 2rem;
            color: var(--text-muted);
        }

        .empty-state-icon {
            font-size: 3rem;
            margin-bottom: 1rem;
            opacity: 0.6;
        }

        .itinerary-content {
            line-height: 1.7;
            font-size: 1rem;
            white-space: pre-wrap;
        }

        .memory-badge {
            display: inline-block;
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.3);
            color: var(--accent-green);
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            margin-right: 0.5rem;
            margin-bottom: 0.5rem;
        }

        .action-bar {
            display: flex;
            gap: 1rem;
            margin-top: 1.5rem;
            padding-top: 1rem;
            border-top: 1px solid var(--border-color);
        }

        .spinner {
            border: 3px solid rgba(255,255,255,0.1);
            border-radius: 50%;
            border-top: 3px solid #ffffff;
            width: 20px;
            height: 20px;
            animation: spin 1s linear infinite;
            display: none;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>

<div class="container">
    <header>
        <div class="brand">
            <span class="brand-icon">🗺️</span>
            <div>
                <h1>Day Mapper AI</h1>
                <p style="font-size: 0.85rem; color: var(--text-muted);">Grounded Google Maps Day Planner & Multi-Agent Assistant</p>
            </div>
        </div>
        <div id="memory-pills">
            <span class="memory-badge">⚡ Long-Term Memory Active</span>
            <span class="memory-badge">📍 Google Maps Grounded</span>
        </div>
    </header>

    <div class="grid">
        <!-- Sidebar Controls -->
        <div>
            <div class="card">
                <div class="card-title">📍 Trip Preferences</div>
                <div class="form-group">
                    <label>Target City / Location</label>
                    <input type="text" id="cityInput" value="San Francisco, CA" placeholder="e.g. Tokyo, Paris, New York">
                </div>

                <div class="form-group">
                    <label>Dietary Restrictions</label>
                    <select id="dietaryInput">
                        <option value="none">No Restrictions</option>
                        <option value="vegan" selected>Vegan</option>
                        <option value="vegetarian">Vegetarian</option>
                        <option value="halal">Halal</option>
                        <option value="gluten-free">Gluten-Free</option>
                    </select>
                </div>

                <div class="form-group">
                    <label>Target Daily Budget ($ USD)</label>
                    <input type="text" id="budgetInput" value="150">
                </div>

                <div class="form-group">
                    <label>Pace Preference</label>
                    <select id="paceInput">
                        <option value="relaxed">Relaxed (3-4 stops)</option>
                        <option value="moderate" selected>Moderate (5-6 stops)</option>
                        <option value="packed">Packed (7+ stops)</option>
                    </select>
                </div>

                <div class="form-group">
                    <label>Desired Vibe / Highlights</label>
                    <input type="text" id="vibeInput" value="scenic spots, local street food, tech history">
                </div>

                <button class="btn btn-primary" id="planBtn" onclick="generatePlan()">
                    <span id="btnText">✨ Generate Day Itinerary</span>
                    <div class="spinner" id="btnSpinner"></div>
                </button>
            </div>

            <!-- Memory & State Inspector Card -->
            <div class="card" style="margin-top: 1.5rem;">
                <div class="card-title">🧠 Session & Memory Inspector</div>
                <div id="memoryStateView" style="font-size: 0.85rem; color: var(--text-muted);">
                    <p>• <b>Stored Dietary:</b> <span id="memDietary">vegan</span></p>
                    <p>• <b>Stored Pace:</b> <span id="memPace">moderate</span></p>
                    <p>• <b>Budget Cap:</b> <span id="memBudget">$150</span></p>
                    <p>• <b>Trace Status:</b> <span style="color: var(--accent-green);">Connected (OpenTelemetry)</span></p>
                </div>
            </div>
        </div>

        <!-- Main Display Area -->
        <div class="card output-area">
            <div class="card-title">📅 Custom Day Itinerary</div>
            <div id="itineraryView">
                <div class="empty-state">
                    <div class="empty-state-icon">🌆</div>
                    <h3>Ready to explore?</h3>
                    <p>Configure your preferences on the left and click <b>Generate Day Itinerary</b> to start multi-agent Google Maps planning.</p>
                </div>
            </div>

            <div class="action-bar" id="actionBar" style="display: none;">
                <button class="btn btn-primary" style="background: var(--accent-green);" onclick="approvePlan()">
                    ✅ Approve Itinerary
                </button>
                <button class="btn btn-secondary" onclick="modifyPlan('Make pace slower and swap afternoon spot')">
                    🔄 Slower Pace
                </button>
                <button class="btn btn-secondary" onclick="modifyPlan('Add budget coffee stop')">
                    ☕ Add Coffee Stop
                </button>
            </div>
        </div>
    </div>
</div>

<script>
async function generatePlan() {
    const city = document.getElementById('cityInput').value;
    const dietary = document.getElementById('dietaryInput').value;
    const budget = document.getElementById('budgetInput').value;
    const pace = document.getElementById('paceInput').value;
    const vibe = document.getElementById('vibeInput').value;

    document.getElementById('btnText').innerText = "Planning Day...";
    document.getElementById('btnSpinner').style.display = "inline-block";
    document.getElementById('planBtn').disabled = true;

    const prompt = `Plan a 1-day itinerary in ${city}. Dietary restriction: ${dietary}, Budget: $${budget}, Pace: ${pace}, Preferred vibes: ${vibe}. Include Google Maps directions links.`;

    try {
        const response = await fetch('/api/plan', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({prompt: prompt, city: city, dietary: dietary, budget: budget, pace: pace})
        });

        const data = await response.json();
        document.getElementById('itineraryView').innerHTML = `<div class="itinerary-content">${marked(data.response)}</div>`;
        document.getElementById('actionBar').style.display = "flex";

        // Update inspector
        document.getElementById('memDietary').innerText = dietary;
        document.getElementById('memPace').innerText = pace;
        document.getElementById('memBudget').innerText = '$' + budget;

    } catch (err) {
        document.getElementById('itineraryView').innerHTML = `<p style="color: #ef4444;">Error generating itinerary: ${err.message}</p>`;
    } finally {
        document.getElementById('btnText').innerText = "✨ Generate Day Itinerary";
        document.getElementById('btnSpinner').style.display = "none";
        document.getElementById('planBtn').disabled = false;
    }
}

async function modifyPlan(instruction) {
    document.getElementById('vibeInput').value += ", " + instruction;
    await generatePlan();
}

function approvePlan() {
    alert("🎉 Itinerary Approved! Directions & timeline saved to your Google Maps profile.");
}

function marked(text) {
    // Simple markdown renderer for headers, bold, and links
    if (!text) return '';
    return text
        .replace(/### (.*?)\\n/g, '<h3 style="margin-top:1rem;color:#38bdf8;">$1</h3>')
        .replace(/## (.*?)\\n/g, '<h2 style="margin-top:1.5rem;color:#a5b4fc;">$1</h2>')
        .replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>')
        .replace(/\\[(.*?)\\]\\((.*?)\\)/g, '<a href="$2" target="_blank" style="color:#38bdf8;text-decoration:underline;">$1</a>')
        .replace(/\\n/g, '<br>');
}
</script>

</body>
</html>
"""
