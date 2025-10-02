from .email_handler import load_config, connect_imap, search_emails, flag_important, mark_otp_for_deletion
from .scheduler import setup_scheduler

def run_automation():
    print("DEBUG: Starting run_automation...")
    config = load_config()
    print(f"DEBUG: Config loaded: {config}")
    imap = connect_imap(config)
    print("DEBUG: IMAP connected.")
    viewed_otps = {}  # Track viewed OTPs

    print("Scanning inbox...")
    emails = search_emails(imap)
    print(f"DEBUG: Found {len(emails)} emails.")  

    # Flag important
    important = flag_important(imap, emails, config['important_keywords'])
    print(f"DEBUG: Found {len(important)} important emails.")  
    if important:
        print("Important Emails:")
        for imp in important:
            print(f"- {imp['subject']} from {imp['from']} on {imp['date']}")
    else:
        print("No important emails found.")

    # Mark OTPs (simulated viewing)
    mark_otp_for_deletion(imap, emails, config['otp_keywords'], viewed_otps)
    print(f"DEBUG: Marked {len(viewed_otps)} OTPs.")

    print("Automation running. Press Ctrl+C to stop.")
    setup_scheduler(imap, viewed_otps)

if __name__ == "__main__":
    run_automation()