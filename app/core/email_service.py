import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import config

async def send_email(to_email: str, subject: str, body: str, html_body: str = None):
    """Send an email using SMTP"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg["From"] = config.SMTP_USER
        msg["To"] = to_email
        msg["Subject"] = subject
        
        # Add body
        if html_body:
            msg.attach(MIMEText(html_body, "html"))
        else:
            msg.attach(MIMEText(body, "plain"))
        
        # Send email
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent to {to_email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

async def send_welcome_email(to_email: str, name: str, username: str, password: str):
    """Send welcome email to new teacher"""
    subject = "Welcome to TAI - Teaching Assistant Interface"
    
    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .credentials {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📚 Welcome to TAI</h1>
                <p>Teaching Assistant Interface</p>
            </div>
            <div class="content">
                <h2>Hello {name},</h2>
                <p>Your teacher account has been created successfully!</p>
                
                <div class="credentials">
                    <h3>Your Login Credentials:</h3>
                    <p><strong>Username:</strong> {username}</p>
                    <p><strong>Email:</strong> {to_email}</p>
                    <p><strong>Temporary Password:</strong> {password}</p>
                </div>
                
                <p><strong>Please change your password after first login.</strong></p>
                
                <p>With TAI, you can:</p>
                <ul>
                    <li>🤖 Generate AI-powered lesson notes</li>
                    <li>📝 Create quizzes and question banks</li>
                    <li>⏰ Track your attendance</li>
                    <li>💬 Communicate with colleagues</li>
                </ul>
                
                <p>Login here: <a href="http://localhost:8000/login">http://localhost:8000/login</a></p>
            </div>
            <div class="footer">
                <p>TAI - Teaching Assistant Interface | Edo State Ministry of Education</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return await send_email(to_email, subject, html_body, html_body)

async def send_password_reset_email(to_email: str, name: str, temp_password: str):
    """Send password reset email to teacher"""
    subject = "TAI - Password Reset"
    
    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .credentials {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔐 Password Reset</h1>
            </div>
            <div class="content">
                <h2>Hello {name},</h2>
                <p>Your password has been reset by an administrator.</p>
                
                <div class="credentials">
                    <h3>Your New Temporary Password:</h3>
                    <p><strong>{temp_password}</strong></p>
                </div>
                
                <p><strong>Please change your password immediately after logging in.</strong></p>
                
                <p>Login here: <a href="http://localhost:8000/login">http://localhost:8000/login</a></p>
            </div>
            <div class="footer">
                <p>TAI - Teaching Assistant Interface | Edo State Ministry of Education</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return await send_email(to_email, subject, html_body, html_body)

async def send_message_notification(to_email: str, from_name: str, subject: str, message_preview: str):
    """Send notification for new message"""
    email_subject = f"New Message from {from_name}"
    
    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>💬 New Message</h1>
            </div>
            <div class="content">
                <p>You have received a new message from <strong>{from_name}</strong>.</p>
                
                <div style="background: #f0f0f0; padding: 15px; border-radius: 5px;">
                    <p><strong>Subject:</strong> {subject}</p>
                    <p><strong>Preview:</strong> {message_preview[:100]}...</p>
                </div>
                
                <p>Login to TAI to read and reply: <a href="http://localhost:8000/login">http://localhost:8000/login</a></p>
            </div>
            <div class="footer">
                <p>TAI - Teaching Assistant Interface | Edo State Ministry of Education</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return await send_email(to_email, email_subject, html_body, html_body)