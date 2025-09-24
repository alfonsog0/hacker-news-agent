#!/usr/bin/env python3
"""
email_sender.py - Send digest via email
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import markdown
from dotenv import load_dotenv

load_dotenv()

def send_digest(markdown_file_path: str, subject_override: str = None):
    """Send the markdown digest via email"""
    
    # Email configuration from env vars
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")  # App password for Gmail
    recipient_emails = os.getenv("RECIPIENT_EMAILS", "").split(",")
    
    if not all([sender_email, sender_password, recipient_emails[0]]):
        print("⚠️  Email not configured. Set SENDER_EMAIL, SENDER_PASSWORD, RECIPIENT_EMAILS")
        return False
    
    try:
        # Read markdown content
        with open(markdown_file_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
        
        # Convert to HTML for better email formatting
        html_content = markdown.markdown(markdown_content)
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject_override or "🚀 Your Daily HN Tech Digest"
        message["From"] = sender_email
        message["To"] = ", ".join(recipient_emails)
        
        # Add both plain text and HTML versions
        text_part = MIMEText(markdown_content, "plain")
        html_part = MIMEText(html_content, "html")
        
        message.attach(text_part)
        message.attach(html_part)
        
        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_emails, message.as_string())
        
        print(f"✅ Email sent successfully to {len(recipient_emails)} recipients")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

def main():
    """Test email sending with latest digest"""
    import glob
    
    # Find latest digest file
    digest_files = glob.glob("sample_output/digest_*.md")
    if not digest_files:
        print("No digest files found. Run agent.py first.")
        return
    
    latest_digest = max(digest_files)
    print(f"Sending {latest_digest}...")
    send_digest(latest_digest)

if __name__ == "__main__":
    main()