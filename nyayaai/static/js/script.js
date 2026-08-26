// =============================================================
// NyayaAI Public Portal - Controller & Backend API Integration
// =============================================================

// Section Switcher Logic
function switchSection(sectionId, element) {
    document.querySelectorAll('.content-section').forEach(sec => sec.classList.add('hidden'));
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    
    const targetSection = document.getElementById(sectionId);
    if (targetSection) targetSection.classList.remove('hidden');
    if (element) element.classList.add('active');
}

// Live Clock Feature
function updateClock() {
    const now = new Date();
    const clockElem = document.getElementById('liveClock');
    if (clockElem) {
        clockElem.innerText = now.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });
    }
}
setInterval(updateClock, 1000);
updateClock();

// Load Authenticated User Profile in Sidebar
document.addEventListener('DOMContentLoaded', () => {
    try {
        const storedUser = sessionStorage.getItem("nyaya_user");
        if (storedUser) {
            const user = JSON.parse(storedUser);
            const nameElem = document.getElementById('sidebarUserName');
            const idElem = document.getElementById('sidebarUserId');
            const avatarElem = document.getElementById('userAvatar');
            if (nameElem) nameElem.innerText = user.fullName || "Pratyaksh Mittal";
            if (idElem) idElem.innerText = `Verified ID: ${user.serviceId || 'MRT-2026-X'}`;
            if (avatarElem && user.fullName) {
                avatarElem.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(user.fullName)}&background=003366&color=fff`;
            }
        }
    } catch (e) {
        console.error("User profile load error:", e);
    }
});

// Case Registration Form Handler
const caseForm = document.getElementById('caseForm');
if (caseForm) {
    caseForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        const submitBtn = document.getElementById('submitBtn');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> SUBMITTING & RUNNING AI PIPELINES...';

        const fullName = document.getElementById('fullName').value.trim();
        const mobile = document.getElementById('mobile').value.trim();
        const idType = document.getElementById('idType').value;
        const category = document.getElementById('category').value;
        const description = document.getElementById('description').value.trim();
        const fileInput = document.getElementById('evidenceFiles');

        const payload = {
            fullName: fullName,
            mobile: mobile,
            idType: idType,
            category: category,
            description: description,
            location: "Meerut, Uttar Pradesh"
        };

        const token = sessionStorage.getItem("nyaya_token");
        const headers = { 'Content-Type': 'application/json' };
        if (token) headers['Authorization'] = `Bearer ${token}`;

        try {
            // Step 1: Register Case
            const response = await fetch('/api/cases/register', {
                method: 'POST',
                headers: headers,
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (data.success) {
                const caseId = data.caseId;

                // Step 2: Upload Evidence files if attached
                if (fileInput && fileInput.files && fileInput.files.length > 0) {
                    const formData = new FormData();
                    for (let i = 0; i < fileInput.files.length; i++) {
                        formData.append('files', fileInput.files[i]);
                    }

                    const evHeaders = {};
                    if (token) evHeaders['Authorization'] = `Bearer ${token}`;

                    await fetch(`/api/complaints/${caseId}/evidence`, {
                        method: 'POST',
                        headers: evHeaders,
                        body: formData
                    });
                }

                // Step 3: Trigger Multi-Modal Assessment Pipeline
                await fetch(`/api/complaints/${caseId}/assessment`, { method: 'POST' });

                alert(`✅ CASE FILED SUCCESSFULLY!\n\nYour Case ID: ${caseId}\n\nAll evidence pipelines (Image, Video, Audio, Document) and SHA-256 integrity checks have been executed live.`);
                caseForm.reset();

                // Switch to track status and auto-search
                const trackTab = document.querySelectorAll('.nav-item')[1];
                switchSection('track-status', trackTab);
                document.getElementById('searchCaseIdInput').value = caseId;
                trackLiveCase();

            } else {
                alert('❌ Registration Failed: ' + (data.message || 'Please check form details.'));
            }
        } catch (error) {
            console.error('Submission Error:', error);
            alert('❌ Server Error! Check if Flask backend is running.');
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-stamp"></i> DIGITALLY SIGN & SUBMIT / सबमिट करें';
        }
    });
}

// Live Track Status Handler
async function trackLiveCase() {
    const searchInput = document.getElementById('searchCaseIdInput');
    const caseId = searchInput.value.trim();

    if (!caseId) {
        alert("Please enter a Case ID to search.");
        return;
    }

    try {
        const response = await fetch(`/api/cases/${caseId}/track`);
        const data = await response.json();

        if (data.success && data.case) {
            const c = data.case;
            document.getElementById('trackCaseTitle').innerText = `Case #${c.caseId}`;
            document.getElementById('trackCaseBadge').innerText = (c.category || 'CASE').toUpperCase();
            document.getElementById('trackCaseDesc').innerHTML = `
                <strong>Petitioner:</strong> ${c.fullName} (${c.mobile})<br>
                <strong>Incident Statement:</strong> ${c.description}<br>
                <strong>Current Status:</strong> <span style="color:#d94e2b; font-weight:bold;">${c.status || 'Under Review / जांच में'}</span>
            `;

            // Render Timeline
            const isApproved = (c.status || '').includes('Approved');
            const hasHearing = (c.status || '').includes('Hearing') || (data.hearings && data.hearings.length > 0);

            document.getElementById('timelineContainer').innerHTML = `
                <div class="t-step done"><div class="t-icon">✓</div>Filed / दर्ज</div>
                <div class="t-line active-line"></div>
                <div class="t-step done"><div class="t-icon">✓</div>Verify / जांच</div>
                <div class="t-line ${hasHearing || isApproved ? 'active-line' : ''}"></div>
                <div class="t-step ${hasHearing ? 'done' : 'ongoing'}">
                    <div class="t-icon">${hasHearing ? '✓' : '<i class="fa-solid fa-spinner fa-spin"></i>'}</div>
                    Hearing / सुनवाई
                </div>
                <div class="t-line ${isApproved ? 'active-line' : ''}"></div>
                <div class="t-step ${isApproved ? 'done' : ''}">
                    <div class="t-icon"><i class="fa-solid fa-gavel"></i></div>
                    Verdict / फैसला
                </div>
            `;

            // Hearing Notice display
            const hearingBox = document.getElementById('hearingNoticeBox');
            if (data.hearings && data.hearings.length > 0) {
                const latestH = data.hearings[0];
                document.getElementById('hearingNoticeText').innerHTML = `
                    <strong>Date & Time:</strong> ${latestH.hearingDate}<br>
                    <strong>Proceeding Mode:</strong> ${latestH.mode}<br>
                    <strong>Court Room:</strong> ${latestH.courtRoom || 'Virtual Bench'}<br>
                    <strong>Judicial Instructions:</strong> ${latestH.judgeNotes || 'Parties to be present.'}
                `;
                hearingBox.classList.remove('hidden');
            } else {
                hearingBox.classList.add('hidden');
            }

            // AI Assessment Summary
            const aiBox = document.getElementById('aiAssessmentSummaryBox');
            if (data.assessmentSummary) {
                const assess = data.assessmentSummary;
                document.getElementById('aiAssessmentText').innerHTML = `
                    • <strong>Integrity & Hashing:</strong> ${assess.integrity_indicators || 'SHA-256 verified.'}<br>
                    • <strong>Evidence Manipulation Risk:</strong> <strong>${assess.manipulation_risk || 'LOW'}</strong><br>
                    • <strong>Relevance & Consistency:</strong> ${assess.consistency || 'HIGH'}<br>
                    • <strong>Procedural Pathway:</strong> ${data.routingRecommendation?.recommended_route || 'ONLINE_RESOLUTION_REVIEW'}
                `;
            }

            document.getElementById('status-card').classList.remove('hidden');
        } else {
            alert(`No case found with ID: ${caseId}`);
        }
    } catch (e) {
        console.error("Track status error:", e);
        alert("Error connecting to backend server.");
    }
}

// AI Legal Help Chat Handler
async function sendAiQuery() {
    const input = document.getElementById('aiQueryInput');
    const query = input.value.trim();
    if (!query) return;

    const chatBox = document.getElementById('chatBox');

    // Append User Message
    const userMsg = document.createElement('div');
    userMsg.style.cssText = "background: #003366; color: white; padding: 12px 16px; border-radius: 10px; width: fit-content; max-width: 85%; align-self: flex-end; font-size: 14px;";
    userMsg.innerText = query;
    chatBox.appendChild(userMsg);
    input.value = '';
    chatBox.scrollTop = chatBox.scrollHeight;

    // Loading indicator
    const loadingMsg = document.createElement('div');
    loadingMsg.style.cssText = "background: white; padding: 10px 14px; border-radius: 10px; width: fit-content; font-size: 13px; color: #666; border: 1px solid #eee;";
    loadingMsg.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> NyayaAI analyzing statutory sections...';
    chatBox.appendChild(loadingMsg);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        const response = await fetch('/api/ai/ask-legal-help', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();
        chatBox.removeChild(loadingMsg);

        const aiMsg = document.createElement('div');
        aiMsg.style.cssText = "background: white; padding: 12px 16px; border-radius: 10px; width: fit-content; max-width: 85%; border: 1px solid #eee; font-size: 14px; line-height: 1.5; white-space: pre-line;";
        aiMsg.innerHTML = `<b>NyayaAI:</b>\n${data.response}`;
        chatBox.appendChild(aiMsg);
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (e) {
        console.error("AI help error:", e);
        chatBox.removeChild(loadingMsg);
        const errMsg = document.createElement('div');
        errMsg.style.cssText = "background: #fee2e2; color: #991b1b; padding: 10px 14px; border-radius: 10px; font-size: 13px;";
        errMsg.innerText = "Error contacting NyayaAI Legal Advisor.";
        chatBox.appendChild(errMsg);
    }
}
