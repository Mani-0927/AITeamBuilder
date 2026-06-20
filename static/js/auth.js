// Authentication Helpers
const TOKEN_KEY = "hackmatch_token";

function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}

function setToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

function removeToken() {
    localStorage.removeItem(TOKEN_KEY);
}

function isLoggedIn() {
    return !!getToken();
}

function logout() {
    removeToken();
    window.location.href = "index.html";
}

// Wrapper for fetch that automatically adds auth headers
async function authFetch(url, options = {}) {
    const token = getToken();
    
    // Ensure headers exist
    options.headers = options.headers || {};
    
    if (token) {
        options.headers["Authorization"] = `Bearer ${token}`;
    }
    
    // If body is object and not FormData, stringify it
    if (options.body && typeof options.body === "object" && !(options.body instanceof FormData)) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(options.body);
    }
    
    try {
        const response = await fetch(url, options);
        
        // Handle unauthorized
        if (response.status === 401) {
            // Avoid infinite loops if we are already on index.html
            if (!window.location.pathname.endsWith("index.html") && !window.location.pathname.endsWith("/")) {
                removeToken();
                window.location.href = "index.html";
            }
        }
        
        return response;
    } catch (error) {
        console.error("Fetch request failed:", error);
        throw error;
    }
}

// Check auth status on protected pages
function checkAuth() {
    if (!isLoggedIn()) {
        const path = window.location.pathname;
        if (!path.endsWith("index.html") && path !== "/") {
            window.location.href = "index.html";
        }
    } else {
        // If logged in and on index.html, redirect to dashboard.html
        const path = window.location.pathname;
        if (path.endsWith("index.html") || path === "/") {
            window.location.href = "dashboard.html";
        }
    }
}
