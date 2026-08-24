// ============================================
// TAI - Admin Dashboard JavaScript
// ============================================

// Check authentication on page load
document.addEventListener('DOMContentLoaded', function() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        window.location.href = '/login';
        return;
    }
    
    // Load data based on current page
    const currentPage = window.location.pathname;
    
    if (currentPage.includes('/admin/dashboard')) {
        loadDashboardStats();
    } else if (currentPage.includes('/admin/teachers')) {
        loadTeachers();
    } else if (currentPage.includes('/admin/register-teacher')) {
        loadSchools();
    } else if (currentPage.includes('/admin/schools')) {
        loadSchoolsList();
    }
});

// ============================================
// DASHBOARD FUNCTIONS
// ============================================

async function loadDashboardStats() {
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/admin/stats', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success) {
            const stats = data.stats;
            
            // Update stat cards
            document.getElementById('totalTeachers').textContent = stats.total_teachers || 0;
            document.getElementById('activeTeachers').textContent = stats.active_teachers || 0;
            document.getElementById('totalSchools').textContent = stats.total_schools || 0;
            document.getElementById('todayAttendance').textContent = stats.today_attendance || 0;
            
            // Update recent teachers list
            const recentList = document.getElementById('recentTeachers');
            if (recentList && stats.recent_teachers) {
                recentList.innerHTML = stats.recent_teachers.map(teacher => `
                    <tr>
                        <td>${teacher.name}</td>
                        <td>${teacher.teacher_code}</td>
                        <td>${formatDate(teacher.created_at)}</td>
                    </tr>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
    }
}

// ============================================
// TEACHER MANAGEMENT FUNCTIONS
// ============================================

async function loadTeachers() {
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/admin/teachers', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success) {
            const tableBody = document.getElementById('teachersTableBody');
            if (tableBody) {
                tableBody.innerHTML = data.teachers.map(teacher => `
                    <tr>
                        <td>${teacher.first_name} ${teacher.surname}</td>
                        <td>${teacher.teacher_code}</td>
                        <td>${teacher.email}</td>
                        <td>${teacher.school_name || 'N/A'}</td>
                        <td>
                            <span class="badge ${teacher.is_active ? 'bg-success' : 'bg-danger'}">
                                ${teacher.is_active ? 'Active' : 'Inactive'}
                            </span>
                        </td>
                        <td>
                            <button class="btn btn-sm btn-info" onclick="viewTeacher(${teacher.id})">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning" onclick="editTeacher(${teacher.id})">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm ${teacher.is_active ? 'btn-danger' : 'btn-success'}" 
                                    onclick="toggleTeacherStatus(${teacher.id}, ${!teacher.is_active})">
                                <i class="fas ${teacher.is_active ? 'fa-ban' : 'fa-check'}"></i>
                            </button>
                        </td>
                    </tr>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading teachers:', error);
    }
}

async function viewTeacher(teacherId) {
    window.location.href = `/admin/teacher-profile/${teacherId}`;
}

async function editTeacher(teacherId) {
    window.location.href = `/admin/edit-teacher/${teacherId}`;
}

async function toggleTeacherStatus(teacherId, activate) {
    if (!confirm(`Are you sure you want to ${activate ? 'activate' : 'deactivate'} this teacher?`)) {
        return;
    }
    
    try {
        const token = localStorage.getItem('access_token');
        const endpoint = activate ? 'activate' : 'deactivate';
        const response = await fetch(`/api/admin/teachers/${teacherId}/${endpoint}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert(data.message);
            loadTeachers(); // Reload the list
        } else {
            alert('Failed to update teacher status');
        }
    } catch (error) {
        console.error('Error toggling teacher status:', error);
        alert('An error occurred. Please try again.');
    }
}

// ============================================
// TEACHER REGISTRATION FUNCTIONS
// ============================================

async function loadSchools() {
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/admin/schools', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success && data.schools) {
            const select = document.getElementById('school_id');
            if (select) {
                // Clear existing options (except the first one)
                while (select.options.length > 1) {
                    select.remove(1);
                }
                
                data.schools.forEach(school => {
                    const option = document.createElement('option');
                    option.value = school.id;
                    option.textContent = school.name;
                    select.appendChild(option);
                });
            }
        }
    } catch (error) {
        console.error('Error loading schools:', error);
    }
}

// Register Teacher Form Handler
document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', handleTeacherRegistration);
    }
});

async function handleTeacherRegistration(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    
    // Build the data object matching the API schema
    const data = {
        first_name: formData.get('first_name'),
        surname: formData.get('surname'),
        other_name: formData.get('other_name') || null,
        gender: formData.get('gender'),
        marital_status: formData.get('marital_status') || null,
        date_of_birth: formData.get('date_of_birth') || null,
        phone: formData.get('phone'),
        home_address: formData.get('home_address') || null,
        school_id: parseInt(formData.get('school_id')),
        lga: formData.get('lga'),
        employment_date: formData.get('employment_date') || null,
        subjects_assigned: formData.get('subjects_assigned') ? 
            formData.get('subjects_assigned').split(',').map(s => s.trim()).filter(s => s) : [],
        classes_assigned: formData.get('classes_assigned') ? 
            formData.get('classes_assigned').split(',').map(s => s.trim()).filter(s => s) : [],
        email: formData.get('email'),
        username: formData.get('username'),
        password: formData.get('password')
    };
    
    const submitBtn = document.getElementById('submitBtn');
    const msgDiv = document.getElementById('formMessage');
    
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Registering...';
    msgDiv.innerHTML = '';
    
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/teachers/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            msgDiv.innerHTML = `<div class="alert alert-success">${result.message}</div>`;
            e.target.reset();
            // Reset the school select to default
            const schoolSelect = document.getElementById('school_id');
            if (schoolSelect) schoolSelect.value = '';
            
            // Scroll to message
            msgDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
            let errorMsg = result.detail || 'Registration failed';
            if (typeof errorMsg === 'object') {
                errorMsg = JSON.stringify(errorMsg);
            }
            msgDiv.innerHTML = `<div class="alert alert-danger">Error: ${errorMsg}</div>`;
        }
    } catch (error) {
        msgDiv.innerHTML = `<div class="alert alert-danger">Connection error: ${error.message}</div>`;
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Register Teacher';
    }
}

// ============================================
// SCHOOL MANAGEMENT FUNCTIONS
// ============================================

async function loadSchoolsList() {
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/admin/schools', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success && data.schools) {
            const tableBody = document.getElementById('schoolsTableBody');
            if (tableBody) {
                tableBody.innerHTML = data.schools.map(school => `
                    <tr>
                        <td>${school.name}</td>
                        <td>${school.address || 'N/A'}</td>
                        <td>${school.lga || 'N/A'}</td>
                        <td>${school.principal_name || 'N/A'}</td>
                        <td>${school.phone || 'N/A'}</td>
                        <td>${school.email || 'N/A'}</td>
                    </tr>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading schools:', error);
    }
}


// ============================================
// SCHOOL MANAGEMENT FUNCTIONS
// ============================================

async function loadSchoolsList() {
    try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/admin/schools', {  // ← Fixed: added /admin
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        
        if (data.success && data.schools) {
            const tableBody = document.getElementById('schoolsTableBody');
            if (tableBody) {
                tableBody.innerHTML = data.schools.map(school => `
                    <tr>
                        <td>${school.id}</td>
                        <td><strong>${school.name}</strong></td>
                        <td>${school.address || 'N/A'}</td>
                        <td>${school.lga || 'N/A'}</td>
                        <td>${school.principal_name || 'N/A'}</td>
                        <td>${school.phone || 'N/A'}</td>
                        <td>${school.email || 'N/A'}</td>
                        <td>
                            <button class="btn btn-sm btn-warning" onclick="editSchool(${school.id})">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="deleteSchool(${school.id})">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    </tr>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading schools:', error);
    }
}

// Make functions globally accessible
window.loadSchoolsList = loadSchoolsList;

// ============================================
// UTILITY FUNCTIONS
// ============================================

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-NG', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    } catch {
        return dateString;
    }
}

function formatDateTime(dateString) {
    if (!dateString) return 'N/A';
    try {
        const date = new Date(dateString);
        return date.toLocaleString('en-NG', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch {
        return dateString;
    }
}

// ============================================
// LOGOUT FUNCTION
// ============================================

function logout() {
    localStorage.removeItem('access_token');
    window.location.href = '/login';
}

// ============================================
// INITIALIZATION
// ============================================

// Make functions globally accessible
window.loadDashboardStats = loadDashboardStats;
window.loadTeachers = loadTeachers;
window.loadSchools = loadSchools;
window.loadSchoolsList = loadSchoolsList;
window.viewTeacher = viewTeacher;
window.editTeacher = editTeacher;
window.toggleTeacherStatus = toggleTeacherStatus;
window.handleTeacherRegistration = handleTeacherRegistration;
window.logout = logout;
window.formatDate = formatDate;
window.formatDateTime = formatDateTime;