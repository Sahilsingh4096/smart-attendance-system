// Admin Dashboard JavaScript

document.addEventListener('DOMContentLoaded', () => {
    // Check authentication
    checkAuth();
    
    // Tab switching
    setupTabs();
    
    // Register form
    setupRegisterForm();
    
    // Logout button
    setupLogout();
    
    // Load initial data
    loadRegisteredUsers();
    loadAttendance();
});

function setupTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            
            // Remove active class from all tabs
            tabButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            // Add active class to clicked tab
            btn.classList.add('active');
            document.getElementById(targetTab + 'Tab').classList.add('active');
            
            // Load data when switching to attendance tab
            if (targetTab === 'attendance') {
                loadAttendance();
            } else if (targetTab === 'users') {
                loadRegisteredUsers();
            }
        });
    });
}

function setupRegisterForm() {
    const form = document.getElementById('registerForm');
    const registerBtn = document.getElementById('registerBtn');
    
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const name = document.getElementById('userName').value.trim();
        const samples = parseInt(document.getElementById('samples').value) || 30;
        const cameraIndex = parseInt(document.getElementById('cameraIndex').value) || 0;
        
        if (!name) {
            showStatus('Please enter a name', 'error');
            return;
        }
        
        registerBtn.disabled = true;
        registerBtn.textContent = 'Registering...';
        showStatus('Starting registration. Please wait...', 'info');
        
        try {
            const response = await fetch('/api/register-user', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    name: name,
                    samples: samples,
                    camera_index: cameraIndex
                })
            });
            
            const data = await response.json();
            
            if (response.ok && data.success) {
                showStatus(data.message, 'success');
                form.reset();
                // Reload users list
                setTimeout(() => {
                    loadRegisteredUsers();
                }, 1000);
            } else {
                showStatus(data.error || 'Registration failed', 'error');
            }
        } catch (error) {
            showStatus('An error occurred: ' + error.message, 'error');
        } finally {
            registerBtn.disabled = false;
            registerBtn.textContent = 'Register User';
        }
    });
}

function setupLogout() {
    const logoutBtn = document.getElementById('logoutBtn');
    logoutBtn.addEventListener('click', async () => {
        try {
            const response = await fetch('/logout', {
                method: 'POST'
            });
            
            const data = await response.json();
            if (data.success) {
                window.location.href = '/login';
            }
        } catch (error) {
            console.error('Logout error:', error);
            window.location.href = '/login';
        }
    });
}

async function checkAuth() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        
        if (!data.authenticated) {
            window.location.href = '/login';
        }
    } catch (error) {
        console.error('Auth check error:', error);
        window.location.href = '/login';
    }
}

async function loadRegisteredUsers() {
    try {
        const response = await fetch('/api/registered');
        const data = await response.json();
        
        const usersList = document.getElementById('registeredUsersList');
        if (data.users && data.users.length > 0) {
            usersList.innerHTML = data.users.map(user => `
                <li class="user-item">
                    <span class="user-name">${user}</span>
                    <button class="btn-delete" onclick="deleteUser('${user}')" title="Delete user">🗑️ Delete</button>
                </li>
            `).join('');
        } else {
            usersList.innerHTML = '<li>No users registered yet</li>';
        }
    } catch (error) {
        console.error('Error loading registered users:', error);
        document.getElementById('registeredUsersList').innerHTML = '<li>Error loading users</li>';
    }
}

async function deleteUser(name) {
    if (!confirm(`Are you sure you want to delete user "${name}"?\n\nThis will:\n- Delete all face images\n- Remove from recognition system\n- Retrain the model\n\nThis action cannot be undone!`)) {
        return;
    }
    
    try {
        const response = await fetch('/api/delete-user', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name: name })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showStatus(data.message, 'success');
            // Reload users list
            setTimeout(() => {
                loadRegisteredUsers();
            }, 1000);
        } else {
            showStatus(data.error || 'Failed to delete user', 'error');
        }
    } catch (error) {
        showStatus('An error occurred: ' + error.message, 'error');
    }
}

async function loadAttendance() {
    try {
        const response = await fetch('/api/attendance');
        const data = await response.json();
        
        const container = document.getElementById('attendanceTableContainer');
        
        if (data.attendance && data.attendance.length > 0) {
            // Sort by timestamp (newest first)
            const sorted = [...data.attendance].reverse();
            
            let html = '<table><thead><tr><th>Name</th><th>Timestamp</th></tr></thead><tbody>';
            sorted.forEach(item => {
                html += `<tr><td>${item.Name || 'Unknown'}</td><td>${item.Timestamp || ''}</td></tr>`;
            });
            html += '</tbody></table>';
            
            container.innerHTML = html;
        } else {
            container.innerHTML = '<p>No attendance records yet</p>';
        }
    } catch (error) {
        console.error('Error loading attendance:', error);
        document.getElementById('attendanceTableContainer').innerHTML = '<p>Error loading attendance</p>';
    }
}

function showStatus(message, type) {
    const statusDiv = document.getElementById('statusMessage');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    statusDiv.style.display = 'block';
    
    // Auto-hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            statusDiv.style.display = 'none';
        }, 5000);
    }
}

// Auto-refresh attendance every 30 seconds
setInterval(() => {
    if (document.getElementById('attendanceTab').classList.contains('active')) {
        loadAttendance();
    }
}, 30000);

