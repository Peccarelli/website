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

// Only allow a bare page name (like "projects.html") as a post-login destination.
// Anything with a slash, colon, or leading dot (other sites, javascript: URLs,
// "../" paths) falls back to the homepage.
function getSafeReturnPage(raw) {
    const fallback = "index.html";
    if (typeof raw !== "string") return fallback;
    if (!/^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(raw)) return fallback;
    if (raw === "login.html") return fallback;
    return raw;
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
