// static/js/main.js
// ============================================================
// Small progressive-enhancement scripts. The app works fully
// without JS (forms are real HTML forms posting to Flask) - this
// file only adds nice-to-have polish.
// ============================================================

document.addEventListener('DOMContentLoaded', function () {

  // Auto-dismiss flash messages after 5 seconds so they don't
  // clutter the screen on longer sessions.
  const flashes = document.querySelectorAll('.flash');
  flashes.forEach(function (el) {
    setTimeout(function () {
      el.style.transition = 'opacity 0.4s ease';
      el.style.opacity = '0';
      setTimeout(function () { el.remove(); }, 400);
    }, 5000);
  });

  // Confirm before destructive admin actions (delete user, etc.)
  const confirmForms = document.querySelectorAll('[data-confirm]');
  confirmForms.forEach(function (form) {
    form.addEventListener('submit', function (e) {
      const message = form.getAttribute('data-confirm');
      if (!confirm(message)) {
        e.preventDefault();
      }
    });
  });

});

// Draws a tree-ring style progress circle used on the dashboard for
// level progress. Called inline from dashboard.html with the user's
// current percentage. Using SVG (not an image) keeps it crisp at any size.
function drawTreeRing(percent) {
  const radius = 60;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (percent / 100) * circumference;
  return { circumference, offset, radius };
}
