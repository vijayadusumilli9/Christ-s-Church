/* ================= NAVIGATION LOGIC ================= */

function toggleMenu() {
    // 1. Find the navigation list (ul)
    const nav = document.getElementById('nav-links');
    
    // 2. Add or remove the 'active' class
    // In CSS, .active sets 'display: flex' so the menu appears
    nav.classList.toggle('active');
}

/* ================= AUTO-CLOSE MENU ================= */
// When a user clicks a link on mobile, close the menu automatically
document.addEventListener("DOMContentLoaded", function() {
    const navLinks = document.querySelectorAll('#nav-links a');
    const nav = document.getElementById('nav-links');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            if (nav.classList.contains('active')) {
                nav.classList.remove('active');
            }
        });
    });
});