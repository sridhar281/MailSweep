import schedule
import time
from datetime import datetime, timedelta

def delete_expired_otps(imap, viewed_otps):
    print("DEBUG: Checking for expired OTPs...")  # Debug
    to_delete = []
    for email_id_str, view_time in list(viewed_otps.items()):
        if datetime.now() - view_time > timedelta(hours=1):
            to_delete.append(email_id_str.encode())  # Back to bytes
    
    for email_id in to_delete:
        print(f"DEBUG: Deleting email ID {email_id}...")  # Debug
        imap.store(email_id, '+FLAGS', '\\Deleted')
        del viewed_otps[email_id_str]
    
    imap.expunge()
    print(f"DEBUG: Deleted {len(to_delete)} expired OTPs.")

def setup_scheduler(imap, viewed_otps):
    print("DEBUG: Starting scheduler...")  # Debug
    schedule.every(1).minutes.do(delete_expired_otps, imap, viewed_otps)
    while True:
        schedule.run_pending()
        time.sleep(1)