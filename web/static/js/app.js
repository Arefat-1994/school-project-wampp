/**
 * School Management System - Frontend JavaScript
 * Handles theme toggling, mobile menu, animations, and interactive features
 */

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initMobileMenu();
    initSidebarToggle();
    initFlashMessages();
    initAnimations();
    initFilterForms();
});

/* ============================================================
   THEME MANAGEMENT
   ============================================================ */

function initTheme() {
    const toggle = document.getElementById('themeToggle');
    const saved = localStorage.getItem('sms_theme') || 'dark';
    document.documentElement.setAttribute('data-theme', saved);

    if (toggle) {
        toggle.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', next);
            localStorage.setItem('sms_theme', next);
        });
    }
}

/* ============================================================
   SIDEBAR & MOBILE MENU
   ============================================================ */

function initSidebarToggle() {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');

    if (!toggle || !sidebar) return;

    toggle.addEventListener('click', () => {
        sidebar.classList.toggle('collapsed');
        if (mainContent) mainContent.classList.toggle('expanded');

        // Save preference
        const isCollapsed = sidebar.classList.contains('collapsed');
        localStorage.setItem('sms_sidebar_collapsed', isCollapsed);
    });

    // Restore preference
    if (localStorage.getItem('sms_sidebar_collapsed') === 'true') {
        sidebar.classList.add('collapsed');
        if (mainContent) mainContent.classList.add('expanded');
    }
}

function initMobileMenu() {
    const toggle = document.getElementById('mobileMenuToggle');
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');

    if (!toggle || !sidebar) return;

    const openMenu = () => {
        sidebar.classList.add('open');
        if (overlay) overlay.classList.add('open');
        document.body.style.overflow = 'hidden';
    };

    const closeMenu = () => {
        sidebar.classList.remove('open');
        if (overlay) overlay.classList.remove('open');
        document.body.style.overflow = '';
    };

    toggle.addEventListener('click', () => {
        sidebar.classList.contains('open') ? closeMenu() : openMenu();
    });

    if (overlay) {
        overlay.addEventListener('click', closeMenu);
    }

    // Close on nav link click (mobile)
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            if (window.innerWidth <= 768) closeMenu();
        });
    });
}

/* ============================================================
   FLASH MESSAGES
   ============================================================ */

function initFlashMessages() {
    // Auto-dismiss after 5 seconds
    document.querySelectorAll('.flash-message').forEach(msg => {
        setTimeout(() => {
            msg.style.animation = 'slideUp 0.3s ease forwards';
            setTimeout(() => msg.remove(), 300);
        }, 5000);
    });

    // Add slideUp keyframe if not exists
    if (!document.querySelector('#flash-anim-style')) {
        const style = document.createElement('style');
        style.id = 'flash-anim-style';
        style.textContent = `
            @keyframes slideUp {
                from { opacity: 1; transform: translateY(0); }
                to { opacity: 0; transform: translateY(-10px); }
            }
        `;
        document.head.appendChild(style);
    }
}

/* ============================================================
   SCROLL ANIMATIONS
   ============================================================ */

function initAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Animate stat cards and cards
    document.querySelectorAll('.stat-card, .card, .announcement-card').forEach((el, i) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = `opacity 0.5s ease ${i * 0.08}s, transform 0.5s ease ${i * 0.08}s`;
        observer.observe(el);
    });
}

/* ============================================================
   FILTER FORMS - Auto Submit
   ============================================================ */

function initFilterForms() {
    document.querySelectorAll('.auto-submit').forEach(select => {
        select.addEventListener('change', () => {
            select.closest('form').submit();
        });
    });
}

/* ============================================================
   MODAL MANAGEMENT
   ============================================================ */

function openModal(id) {
    const modal = document.getElementById(id);
    if (modal) {
        modal.classList.add('open');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(id) {
    const modal = document.getElementById(id);
    if (modal) {
        modal.classList.remove('open');
        document.body.style.overflow = '';
    }
}

// Close modal on backdrop click
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-backdrop')) {
        e.target.classList.remove('open');
        document.body.style.overflow = '';
    }
});

// Close modal on Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-backdrop.open').forEach(m => {
            m.classList.remove('open');
        });
        document.body.style.overflow = '';
    }
});

/* ============================================================
   CONFIRM DELETE
   ============================================================ */

function confirmDelete(formId, name) {
    if (confirm(`Are you sure you want to delete "${name}"? This cannot be undone.`)) {
        document.getElementById(formId).submit();
    }
}

/* ============================================================
   DYNAMIC GRADE-SUBJECT LOADING (for teacher forms)
   ============================================================ */

async function loadSubjects(gradeSelect, subjectSelectId) {
    const grade = gradeSelect.value;
    const subjectSelect = document.getElementById(subjectSelectId);
    if (!grade || !subjectSelect) return;

    try {
        const response = await fetch(`/api/subjects/${encodeURIComponent(grade)}`);
        const subjects = await response.json();

        subjectSelect.innerHTML = '<option value="">Select Subject</option>';
        subjects.forEach(s => {
            const opt = document.createElement('option');
            opt.value = s.subject_name;
            opt.textContent = s.subject_name;
            subjectSelect.appendChild(opt);
        });
    } catch (err) {
        console.error('Failed to load subjects:', err);
    }
}

/* ============================================================
   ADD TEACHER ASSIGNMENT ROW
   ============================================================ */

let assignmentRowCount = 0;

function addAssignmentRow() {
    assignmentRowCount++;
    const container = document.getElementById('assignmentRows');
    if (!container) return;

    const row = document.createElement('div');
    row.className = 'form-row align-center';
    row.id = `assignRow_${assignmentRowCount}`;
    row.innerHTML = `
        <div class="form-group">
            <label class="form-label">Grade</label>
            <select name="assign_grade[]" class="form-select" onchange="loadSubjects(this, 'subj_${assignmentRowCount}')">
                <option value="">Select Grade</option>
                <option value="KG O">KG O</option>
                <option value="KG 1">KG 1</option>
                <option value="KG 2">KG 2</option>
                <option value="KG 3">KG 3</option>
                <option value="Grade 1">Grade 1</option>
                <option value="Grade 2">Grade 2</option>
                <option value="Grade 3">Grade 3</option>
                <option value="Grade 4">Grade 4</option>
                <option value="Grade 5">Grade 5</option>
                <option value="Grade 6">Grade 6</option>
                <option value="Grade 7">Grade 7</option>
                <option value="Grade 8">Grade 8</option>
                <option value="Grade 9">Grade 9</option>
                <option value="Grade 10">Grade 10</option>
                <option value="Grade 11 Natural">Grade 11 Natural</option>
                <option value="Grade 11 Social">Grade 11 Social</option>
                <option value="Grade 12 Natural">Grade 12 Natural</option>
                <option value="Grade 12 Social">Grade 12 Social</option>
            </select>
        </div>
        <div class="form-group">
            <label class="form-label">Subject</label>
            <select name="assign_subject[]" id="subj_${assignmentRowCount}" class="form-select">
                <option value="">Select subject after grade</option>
            </select>
        </div>
        <div class="form-group" style="align-self: flex-end;">
            <button type="button" class="btn btn-danger btn-sm" onclick="removeAssignmentRow('assignRow_${assignmentRowCount}')">✕</button>
        </div>
    `;
    container.appendChild(row);
}

function removeAssignmentRow(rowId) {
    const row = document.getElementById(rowId);
    if (row) row.remove();
}
