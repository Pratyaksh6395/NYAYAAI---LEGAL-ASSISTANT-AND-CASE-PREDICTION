const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const dns = require('dns');
const path = require('path');

// 1. DNS Server Resolution Fix for Windows / ISP SRV Lookup Issues
dns.setServers(['8.8.8.8', '8.8.4.4']);

const app = express();
const PORT = 5000;

// -------------------------------------------------------------
// 2. Middlewares & Static File Serving
// -------------------------------------------------------------
app.use(cors());
app.use(express.json());

// Serves static HTML/CSS/JS files from root directory
app.use(express.static(__dirname));

// -------------------------------------------------------------
// 3. MongoDB Atlas Connection
// -------------------------------------------------------------
const MONGO_URI = "mongodb+srv://mittalpratyaksh8_db_user:Pratyaksh123@cluster0.l0exywj.mongodb.net/nyayaAI?retryWrites=true&w=majority";

mongoose.connect(MONGO_URI)
.then(() => console.log('✅ Connected to MongoDB Atlas Successfully!'))
.catch((err) => console.error('❌ MongoDB Connection Error:', err));

// -------------------------------------------------------------
// 4. Flexible Case Schema
// -------------------------------------------------------------
const caseSchema = new mongoose.Schema({
    caseId: { type: String, required: true, unique: true },
    fullName: { type: String, required: true },
    mobile: { type: String, required: true },
    idType: { type: String, default: 'Aadhaar Card' },
    category: { type: String, default: 'General Complaint' },
    description: { type: String, required: true },
    status: { type: String, default: 'Under Review / जांच में' },
    createdAt: { type: Date, default: Date.now }
});

const Case = mongoose.model('Case', caseSchema);

// -------------------------------------------------------------
// 5. API Routes
// -------------------------------------------------------------

// Route 1: Register New Case
app.post('/api/cases/register', async (req, res) => {
    try {
        console.log("📩 Incoming Registration Payload:", req.body);

        const fullName = req.body.fullName || req.body.applicantName;
        const mobile = req.body.mobile || req.body.applicantMobile;
        const idType = req.body.idType || 'Aadhaar Card';
        const category = req.body.category || req.body.caseCategory || 'General Complaint';
        const description = req.body.description || req.body.caseDesc;

        if (!fullName || !mobile || !description) {
            console.log("⚠️ Validation Failed: Required fields missing.");
            return res.status(400).json({ 
                success: false, 
                message: 'Required fields missing: Full Name, Mobile, or Description.' 
            });
        }

        const randomNum = Math.floor(1000 + Math.random() * 9000);
        const generatedCaseId = `NYA-MRT-${Date.now().toString().slice(-4)}${randomNum}`;

        const newCase = new Case({
            caseId: generatedCaseId,
            fullName,
            mobile,
            idType,
            category,
            description,
            status: 'Under Review / जांच में'
        });

        await newCase.save();

        console.log(`📝 New Case Saved Successfully: ${generatedCaseId}`);
        res.status(201).json({
            success: true,
            message: 'Case registered successfully!',
            caseId: generatedCaseId
        });
    } catch (error) {
        console.error('❌ MONGODB SAVE ERROR LOG:', error);
        res.status(500).json({ 
            success: false, 
            message: `Database Save Failed: ${error.message}` 
        });
    }
});

// Route 2: Fetch All Cases
app.get('/api/cases/all', async (req, res) => {
    try {
        const cases = await Case.find().sort({ createdAt: -1 });
        res.json({ success: true, cases });
    } catch (error) {
        console.error('Error in /all:', error);
        res.status(500).json({ success: false, message: 'Error fetching cases.' });
    }
});

// Route 3: Update Case Status (Dynamic Solve / Approval)
app.put('/api/cases/update-status', async (req, res) => {
    try {
        const { caseId, status } = req.body;

        if (!caseId || !status) {
            return res.status(400).json({ success: false, message: 'Case ID and Status required.' });
        }

        const updatedCase = await Case.findOneAndUpdate(
            { caseId: caseId },
            { status: status },
            { new: true }
        );

        if (!updatedCase) {
            return res.status(404).json({ success: false, message: `Case ID ${caseId} not found.` });
        }

        console.log(`⚖️ Status Updated: ${caseId} -> ${status}`);
        res.json({
            success: true,
            message: 'Case status updated successfully!',
            case: updatedCase
        });
    } catch (error) {
        console.error('Error in /update-status:', error);
        res.status(500).json({ success: false, message: 'Failed to update status.' });
    }
});

// Default Home Fallback
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'index.html'));
});

// -------------------------------------------------------------
// 6. Start Server
// -------------------------------------------------------------
app.listen(PORT, () => {
    console.log(`🚀 NyayaAI Server listening on http://localhost:${PORT}`);
});