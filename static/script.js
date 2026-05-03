document.addEventListener('DOMContentLoaded', () => {
    // Toggles
    const chatModeBtn = document.getElementById('chatModeBtn');
    const formModeBtn = document.getElementById('formModeBtn');
    const chatSection = document.getElementById('chatSection');
    const formSection = document.getElementById('formSection');

    // Forms & Elements
    const recommenderForm = document.getElementById('recommenderForm');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatHistory = document.getElementById('chatHistory');
    const sendBtn = document.getElementById('sendBtn');
    
    const submitBtn = document.getElementById('submitBtn');
    const btnText = submitBtn.querySelector('span');
    const loader = submitBtn.querySelector('.loader');
    const resultsSection = document.getElementById('resultsSection');
    const container = document.getElementById('recommendationsContainer');

    // Toggle Logic
    chatModeBtn.addEventListener('click', () => {
        chatModeBtn.classList.add('active');
        formModeBtn.classList.remove('active');
        chatSection.classList.remove('hidden');
        formSection.classList.add('hidden');
    });

    formModeBtn.addEventListener('click', () => {
        formModeBtn.classList.add('active');
        chatModeBtn.classList.remove('active');
        formSection.classList.remove('hidden');
        chatSection.classList.add('hidden');
    });

    // Helper: Add Message to Chat
    function addChatMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-message ${sender}`;
        msgDiv.innerHTML = `<div class="message-content">${text}</div>`;
        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // Chat Submission
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message to UI
        addChatMessage(message, 'user');
        chatInput.value = '';
        sendBtn.disabled = true;
        
        // Hide previous results
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            if (data.error) {
                addChatMessage(data.error, 'ai');
            } else {
                // Success
                const p = data.parsed;
                const parsedSummary = `I understood you need a <strong>${p.purpose}</strong> appliance. Budget around <strong>₹${p.budget}</strong>. Family size: <strong>${p.family_size || 'Not specified'}</strong>. Here are my top recommendations tailored for you!`;
                
                addChatMessage(parsedSummary, 'ai');
                
                // Render results
                renderResults(data.recommendations);
                resultsSection.classList.remove('hidden');
                resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        } catch (error) {
            console.error('Error:', error);
            addChatMessage("Sorry, I encountered an error. Please try again.", 'ai');
        } finally {
            sendBtn.disabled = false;
        }
    });

    // Form Submission
    recommenderForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        submitBtn.disabled = true;
        btnText.classList.add('hidden');
        loader.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        
        const formData = new FormData(recommenderForm);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch('/recommend', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const results = await response.json();
            renderResults(results);
            
            resultsSection.classList.remove('hidden');
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

        } catch (error) {
            console.error('Error fetching recommendations:', error);
            container.innerHTML = `<div class="no-results" style="color: #ef4444;">An error occurred. Please try again.</div>`;
            resultsSection.classList.remove('hidden');
        } finally {
            submitBtn.disabled = false;
            btnText.classList.remove('hidden');
            loader.classList.add('hidden');
        }
    });

    function renderResults(results) {
        container.innerHTML = '';

        if (!results || results.length === 0) {
            container.innerHTML = `
                <div class="glass-panel no-results">
                    <p>No appliances found matching your exact purpose or budget.</p>
                    <p style="font-size: 0.9em; margin-top: 0.5rem; color: var(--text-secondary);">Try increasing your budget or changing your requirements.</p>
                </div>
            `;
            return;
        }

        results.forEach((item, index) => {
            const app = item.appliance;
            const scores = item.scores;
            const rankLabel = index === 0 ? '🏆 Top Match' : index === 1 ? '🥈 Great Alternative' : '🥉 Good Option';
            const stars = '★'.repeat(app.energy_rating) + '☆'.repeat(5 - app.energy_rating);

            const card = document.createElement('div');
            card.className = 'card';
            
            card.innerHTML = `
                <div class="card-header">
                    <div>
                        <div style="font-size: 0.8rem; color: var(--accent-1); font-weight: 600; margin-bottom: 0.25rem;">
                            ${rankLabel}
                        </div>
                        <h3 class="card-title">${app.name}</h3>
                    </div>
                    <div class="card-price">₹${app.price.toLocaleString('en-IN')}</div>
                </div>
                
                <div class="card-badges" style="margin-bottom: 0.5rem;">
                    <span class="badge brand">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"></path><line x1="7" y1="7" x2="7.01" y2="7"></line></svg>
                        ${app.brand}
                    </span>
                    <span class="badge">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path></svg>
                        ${app.category}
                    </span>
                    <span class="badge energy">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path></svg>
                        ${stars} Rating
                    </span>
                </div>

                <div class="score-breakdown">
                    <div class="score-row">
                        <div class="score-label">Budget Match</div>
                        <div class="progress-bar-bg"><div class="progress-bar-fill fill-budget" style="width: ${scores.budget}%"></div></div>
                        <div class="score-value">${scores.budget}%</div>
                    </div>
                    <div class="score-row">
                        <div class="score-label">Energy Efficiency</div>
                        <div class="progress-bar-bg"><div class="progress-bar-fill fill-energy" style="width: ${scores.energy}%"></div></div>
                        <div class="score-value">${scores.energy}%</div>
                    </div>
                    <div class="score-row">
                        <div class="score-label">Suitability</div>
                        <div class="progress-bar-bg"><div class="progress-bar-fill fill-suitability" style="width: ${scores.suitability}%"></div></div>
                        <div class="score-value">${scores.suitability}%</div>
                    </div>
                    <div class="final-score-row">
                        <div class="score-label">Final Score</div>
                        <div class="score-value">${scores.final}%</div>
                    </div>
                </div>
                
                <div class="card-reason" style="margin-top: 0.5rem;">
                    <strong>Why we recommend this:</strong><br>
                    ${item.reason}
                </div>
            `;
            
            container.appendChild(card);
            
            // Stagger animation
            setTimeout(() => {
                card.style.opacity = '1';
                card.style.transform = 'translateX(0)';
            }, index * 150);
        });
    }
});
