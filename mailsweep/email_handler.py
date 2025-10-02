import imaplib
import email
from email.header import decode_header
from datetime import datetime, timedelta
import yaml

def load_config(config_file='config/config.yaml'):
    print("DEBUG: Loading config...")
    with open(config_file, 'r') as file:
        return yaml.safe_load(file)

def connect_imap(config):
    print(f"DEBUG: Connecting to {config['imap_server']}...")
    imap = imaplib.IMAP4_SSL(config['imap_server'])
    imap.login(config['email'], config['app_password'])
    imap.select('inbox')
    return imap

def search_emails(imap, criteria='ALL'):
    print("DEBUG: Searching emails...")
    from datetime import datetime, timedelta
    since_date = (datetime.now() - timedelta(days=30)).strftime('%d-%b-%Y')  # Last 30 days
    status, messages = imap.search(None, f'(SINCE "{since_date}")')  # Filter recent emails
    if status != 'OK':
        print("No messages found!")
        return []
    return messages[0].split(b' ')

def fetch_email(imap, email_id):
    print(f"DEBUG: Fetching email ID {email_id}...")
    status, msg = imap.fetch(email_id, '(RFC822)')
    if status != 'OK':
        print("Failed to fetch email!")
        return None
    return email.message_from_bytes(msg[0][1])

def decode_text(text):
    decoded = decode_header(text)[0]
    if isinstance(decoded[0], bytes):
        return decoded[0].decode(decoded[1] or 'utf-8')
    return decoded[0]

def get_email_text(msg):
    body = ""
    charset = 'utf-8'  # Default charset
    if msg.get_content_type():
        content_type = msg.get('Content-Type', '')
        import re
        match = re.search(r'charset=([^\s;]+)', content_type)
        if match:
            charset = match.group(1).strip('"\'')
    if msg.is_multipart():
        for part in msg.get_payload():
            if part.get_content_type() == 'text/plain':
                payload = part.get_payload(decode=True)
                if payload:
                    try:
                        body = payload.decode(charset)
                    except (UnicodeDecodeError, LookupError):
                        body = payload.decode('utf-8', errors='ignore')  # Fallback, ignore bad bytes
                break
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            try:
                body = payload.decode(charset)
            except (UnicodeDecodeError, LookupError):
                body = payload.decode('utf-8', errors='ignore')
    return decode_text(msg['Subject'] or ''), body


def flag_important(imap, emails, keywords):
    print(f"DEBUG: Flagging important emails with keywords {keywords}...")
    important = []
    for email_id in emails:
        msg = fetch_email(imap, email_id)
        if msg:
            subject, body = get_email_text(msg)
            if any(keyword.lower() in subject.lower() or keyword.lower() in body.lower() for keyword in keywords):
                important.append({
                    'id': email_id,
                    'subject': subject,
                    'from': decode_text(msg['From']),
                    'date': msg['Date']
                })
    return important

def mark_otp_for_deletion(imap, emails, otp_keywords, viewed_otps):
    print(f"DEBUG: Marking OTPs with keywords {otp_keywords}...")
    for email_id in emails:
        msg = fetch_email(imap, email_id)
        if msg:
            subject, body = get_email_text(msg)
            if any(keyword.lower() in subject.lower() or keyword.lower() in body.lower() for keyword in otp_keywords):
                viewed_otps[email_id.decode()] = datetime.now()