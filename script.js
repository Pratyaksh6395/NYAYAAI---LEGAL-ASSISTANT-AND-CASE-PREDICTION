// Section Switcher Logic
function switchSection(sectionId, element) {
    document.querySelectorAll('.content-section').forEach(sec => sec.classList.add('hidden'));
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    
    document.getElementById(sectionId).classList.remove('hidden');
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

// Form Submit Function (Sends data to backend)
async function submitCaseForm() {
    const fullName = document.getElementById('applicantName').value.trim();
    const mobile = document.getElementById('applicantMobile').value.trim();
    const idType = document.getElementById('idType').value;
    const category = document.getElementById('caseCategory').value;
    const description = document.getElementById('caseDesc').value.trim();
    const isChecked = document.getElementById('termsCheck').checked;

    if (!fullName || !mobile || !description) {
        alert("⚠️ Please fill all required details (Name, Mobile, and Description)!");
        return;
    }

    if (!isChecked) {
        alert("⚠️ Please check the declaration checkbox before submitting.");
        return;
    }

    const formData = {
        fullName: fullName,
        mobile: mobile,
        idType: idType,
        category: category,
        description: description
    };

    try {
        const response = await fetch('http://localhost:5000/api/cases/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (result.success) {
            alert(`🎉 Success! Your case has been submitted successfully.\nGenerated Case ID: ${result.caseId}`);
            
            // Clear form after success
            document.getElementById('applicantName').value = '';
            document.getElementById('applicantMobile').value = '';
            document.getElementById('caseDesc').value = '';
            document.getElementById('termsCheck').checked = false;
        } else {
            alert("❌ Registration failed. Please try again.");
        }
    } catch (error) {
        console.error("Error connecting to server:", error);
        alert("❌ Server connection error! Please make sure 'node server.js' is running in VS Code terminal.");
    }
}