// Simple shared-password authentication for internal tools
// Password: JaxRetailOps

const AUTH_KEY = "jp_tools_auth";
const CORRECT_PASSWORD = "JaxRetailOps";

function isLoggedIn() {
    return sessionStorage.getItem(AUTH_KEY) === "true";
}

function login(password) {
    if (password === CORRECT_PASSWORD) {
        sessionStorage.setItem(AUTH_KEY, "true");
        return true;
    }
    return false;
}

function logout() {
    sessionStorage.removeItem(AUTH_KEY);
}

function requireLogin() {
    if (!isLoggedIn()) {
        // Redirect to login, preserving the current page so we can return after login
        const returnUrl = encodeURIComponent(window.location.pathname.split("/").pop() || "index.html");
        window.location.href = `login.html?return=${returnUrl}`;
        return false;
    }
    return true;
}

function showProtectedContent() {
    if (isLoggedIn()) {
        document.querySelectorAll(".protected").forEach(el => {
            el.style.display = "block";
        });
        document.querySelectorAll(".login-prompt").forEach(el => {
            el.style.display = "none";
        });
    } else {
        document.querySelectorAll(".protected").forEach(el => {
            el.style.display = "none";
        });
        document.querySelectorAll(".login-prompt").forEach(el => {
            el.style.display = "block";
        });
    }
}

// Run on page load
document.addEventListener("DOMContentLoaded", showProtectedContent);
