const express = require('express');
const nodemailer = require('nodemailer');
const cors = require('cors');
const path = require('path');

const app = express();

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static('.')); // Serve static files

// Email configuration using your learnai.pvt@gmail.com
const transporter = nodemailer.createTransport({
    host: 'smtp.gmail.com',
    port: 587,
    secure: false, // Use TLS
    auth: {
        user: 'learnai.pvt@gmail.com',
        pass: 'eotn vgyy znjk vbty'
    },
    tls: {
        rejectUnauthorized: false // Bypass certificate validation (for development)
    }
});
// OTP storage (in production, use Redis or database)
const otpStorage = new Map();

// Serve the main page
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'index.html'));
});

// Send OTP endpoint
app.post('/send-email-otp', async (req, res) => {
    const { email } = req.body;
    
    if (!email) {
        return res.status(400).json({ success: false, error: 'Email is required' });
    }

    const otp = Math.floor(100000 + Math.random() * 900000).toString();

    try {
        const mailOptions = {
            from: '"LearnAI" <learnai.pvt@gmail.com>',
            to: email,
            subject: '🔐 LearnAI - OTP Verification Code',
            html: `
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; border: 1px solid #e2e8f0; border-radius: 10px; overflow: hidden;">
                    <div style="background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%); padding: 30px; text-align: center; color: white;">
                        <h1 style="margin: 0; font-size: 28px;">LearnAI</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9;">Email Verification</p>
                    </div>
                    
                    <div style="padding: 30px; background: white;">
                        <p style="font-size: 16px; color: #374151;">Hello,</p>
                        <p style="font-size: 16px; color: #374151;">Your OTP verification code for LearnAI is:</p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <div style="display: inline-block; background: #f8fafc; padding: 20px 40px; border-radius: 10px; border: 2px dashed #2563eb;">
                                <span style="font-size: 36px; font-weight: bold; color: #2563eb; letter-spacing: 8px;">
                                    ${otp}
                                </span>
                            </div>
                        </div>
                        
                        <p style="font-size: 14px; color: #64748b;">
                            This verification code will expire in <strong>10 minutes</strong>.
                        </p>
                        
                        <p style="font-size: 14px; color: #64748b;">
                            If you didn't request this verification, please ignore this email.
                        </p>
                    </div>
                    
                    <div style="background: #f8fafc; padding: 20px; text-align: center; color: #64748b; font-size: 12px;">
                        <p>Best regards,<br><strong>LearnAI Team</strong></p>
                    </div>
                </div>
            `
        };

        // Send email
        await transporter.sendMail(mailOptions);
        
        // Store OTP with timestamp (10 minutes expiry)
        otpStorage.set(email, {
            otp: otp,
            expiresAt: Date.now() + 10 * 60 * 1000 // 10 minutes
        });

        console.log(`✅ OTP ${otp} sent to: ${email}`);
        res.json({ success: true, message: 'OTP sent successfully' });

    } catch (error) {
        console.error('❌ Email error:', error);
        res.status(500).json({ 
            success: false, 
            error: 'Failed to send OTP email',
            debug: error.message 
        });
    }
});

// Verify OTP endpoint
app.post('/verify-email-otp', (req, res) => {
    const { email, otp } = req.body;

    if (!email || !otp) {
        return res.status(400).json({ success: false, error: 'Email and OTP are required' });
    }

    const storedData = otpStorage.get(email);

    if (!storedData) {
        return res.json({ success: false, error: 'OTP expired or not found' });
    }

    if (Date.now() > storedData.expiresAt) {
        otpStorage.delete(email);
        return res.json({ success: false, error: 'OTP expired' });
    }

    if (storedData.otp === otp) {
        otpStorage.delete(email);
        res.json({ success: true, message: 'OTP verified successfully' });
    } else {
        res.json({ success: false, error: 'Invalid OTP' });
    }
});

// Health check endpoint
app.get('/health', (req, res) => {
    res.json({ status: 'OK', message: 'LearnAI OTP Server is running' });
});

// Clean up expired OTPs periodically (optional)
setInterval(() => {
    const now = Date.now();
    let cleanedCount = 0;
    
    for (const [email, data] of otpStorage.entries()) {
        if (now > data.expiresAt) {
            otpStorage.delete(email);
            cleanedCount++;
        }
    }
    
    if (cleanedCount > 0) {
        console.log(`🧹 Cleaned up ${cleanedCount} expired OTPs`);
    }
}, 60 * 1000); // Run every minute

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`🚀 LearnAI OTP server running on http://localhost:${PORT}`);
    console.log(`📧 Email OTP endpoints:`);
    console.log(`   POST http://localhost:${PORT}/send-email-otp`);
    console.log(`   POST http://localhost:${PORT}/verify-email-otp`);
    console.log(`   GET  http://localhost:${PORT}/health`);
});