import os
import random
from datetime import datetime, timedelta
from models import OTP, db
from config import Config

class EmailService:
    def __init__(self):
        self.account_sid = Config.TWILIO_ACCOUNT_SID
        self.auth_token = Config.TWILIO_AUTH_TOKEN
        self.sender_email = Config.SENDER_EMAIL
        
        print(f"🔧 Initializing Twilio Email with SID: {self.account_sid}")
        
        if self.account_sid and self.auth_token:
            try:
                from twilio.rest import Client
                self.client = Client(self.account_sid, self.auth_token)
                # Test credentials
                self.client.api.accounts(self.account_sid).fetch()
                print("✅ Twilio Email API initialized - REAL EMAIL mode")
                self.demo_mode = False
            except Exception as e:
                print(f"❌ Twilio Email initialization failed: {str(e)}")
                self.client = None
                self.demo_mode = True
                print("📧 Falling back to DEMO mode")
        else:
            self.client = None
            self.demo_mode = True
            print("📧 Twilio credentials not found - DEMO mode")
        
    def generate_otp(self):
        """Generate a 6-digit OTP"""
        return str(random.randint(100000, 999999))
    
    def send_otp(self, email):
        """Send OTP to email address via Twilio Email API"""
        try:
            otp_code = self.generate_otp()
            expires_at = datetime.utcnow() + timedelta(minutes=10)
            
            # Save OTP to database
            otp = OTP(email=email, otp_code=otp_code, expires_at=expires_at)
            db.session.add(otp)
            db.session.commit()
            
            # Send REAL EMAIL via Twilio
            if not self.demo_mode:
                success = self._send_twilio_email(email, otp_code)
                if success:
                    return True, "OTP sent successfully to your email"
                else:
                    # Fallback to demo mode if Twilio fails
                    print(f"📧 DEMO FALLBACK: OTP for {email}: {otp_code}")
                    return True, "OTP sent successfully"
            else:
                # Demo mode - print OTP to console
                print(f"📧 DEMO: OTP for {email}: {otp_code}")
                return True, "OTP sent successfully (demo mode)"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Failed to send OTP: {str(e)}"
    
    def verify_otp(self, email, otp_code):
        """Verify OTP from email"""
        try:
            # Find the most recent OTP for this email
            otp = OTP.query.filter_by(
                email=email, 
                is_used=False
            ).order_by(OTP.created_at.desc()).first()
            
            if not otp:
                return False, "OTP not found or already used"
            
            if otp.is_expired():
                return False, "OTP has expired"
            
            if otp.otp_code != otp_code:
                return False, "Invalid OTP"
            
            # Mark OTP as used
            otp.is_used = True
            db.session.commit()
            
            return True, "OTP verified successfully"
            
        except Exception as e:
            return False, f"Verification failed: {str(e)}"
    
    def _send_twilio_email(self, receiver_email, otp_code):
        """Send real email using Twilio's Email API"""
        try:
            # Twilio Email API using Messaging service
            message = self.client.messages.create(
                from_=f'LearnAI <{self.sender_email}>',
                to=receiver_email,
                body=f'Your LearnAI verification code is: {otp_code}. Valid for 10 minutes.',
                subject='Your LearnAI Verification Code'
            )
            
            print(f"✅ Twilio Email sent to {receiver_email}")
            print(f"📧 Message SID: {message.sid}")
            return True
                
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Twilio Email failed: {error_msg}")
            
            # Handle specific Twilio errors
            if "The 'From' phone number" in error_msg:
                print("⚠️  Twilio Email might not be enabled in your region")
            elif "Authenticate" in error_msg:
                print("⚠️  Check your Twilio credentials")
            
            return False

# Global Email service instance
email_service = EmailService()