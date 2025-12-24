// API base URL
const API_BASE_URL = '/api';

// Global variables
let patients = [];
let expenses = [];

// DOM elements
const patientForm = document.getElementById('patientForm');
const expenseForm = document.getElementById('expenseForm');
const patientsList = document.getElementById('patientsList');
const expensesList = document.getElementById('expensesList');
const reportContent = document.getElementById('reportContent');
const patientModal = document.getElementById('patientModal');
const notification = document.getElementById('notification');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeTabs();
    initializeForms();
    initializeModal();
    loadPatients();
    loadExpenses();
    
    // Set default date to today
    document.getElementById('arrivalDate').valueAsDate = new Date();
    document.getElementById('expenseDate').valueAsDate = new Date();
});

// Tab functionality
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.getAttribute('data-tab');
            
            // Remove active class from all tabs and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked tab and corresponding content
            button.classList.add('active');
            document.getElementById(targetTab).classList.add('active');
            
            // Load data when switching to specific tabs
            if (targetTab === 'expenses') {
                loadPatientsForDropdown();
            } else if (targetTab === 'reports') {
                loadPatientsForDropdown();
            }
        });
    });
}

// Form initialization
function initializeForms() {
    patientForm.addEventListener('submit', handlePatientSubmit);
    expenseForm.addEventListener('submit', handleExpenseSubmit);
    
    // Report patient selection
    document.getElementById('reportPatient').addEventListener('change', handleReportPatientChange);
}

// Modal functionality
function initializeModal() {
    const modal = document.getElementById('patientModal');
    const closeBtn = document.querySelector('.close');
    
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// Patient form submission
async function handlePatientSubmit(event) {
    event.preventDefault();
    
    const formData = {
        name: document.getElementById('patientName').value,
        arrival_date: document.getElementById('arrivalDate').value,
        country_of_origin: document.getElementById('countryOfOrigin').value,
        treatment_type: document.getElementById('treatmentType').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/patients`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('Patient added successfully!', 'success');
            patientForm.reset();
            document.getElementById('arrivalDate').valueAsDate = new Date();
            loadPatients();
        } else {
            showNotification(data.error || 'Error adding patient', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Expense form submission
async function handleExpenseSubmit(event) {
    event.preventDefault();
    
    const formData = {
        patient_id: parseInt(document.getElementById('expensePatient').value),
        expense_type: document.getElementById('expenseType').value,
        amount: parseFloat(document.getElementById('expenseAmount').value),
        expense_date: document.getElementById('expenseDate').value,
        description: document.getElementById('expenseDescription').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/expenses`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('Expense added successfully!', 'success');
            expenseForm.reset();
            document.getElementById('expenseDate').valueAsDate = new Date();
            loadExpenses();
            loadPatients(); // Refresh to update totals
        } else {
            showNotification(data.error || 'Error adding expense', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Load patients
async function loadPatients() {
    try {
        const response = await fetch(`${API_BASE_URL}/patients`);
        const data = await response.json();
        
        if (response.ok) {
            patients = data.patients;
            displayPatients();
        } else {
            showNotification('Error loading patients', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Display patients
function displayPatients() {
    patientsList.innerHTML = '';
    
    if (patients.length === 0) {
        patientsList.innerHTML = '<p style="text-align: center; color: #718096;">No patients found. Add a patient to get started.</p>';
        return;
    }
    
    patients.forEach(patient => {
        const patientCard = document.createElement('div');
        patientCard.className = 'patient-card';
        patientCard.onclick = () => showPatientDetails(patient.id);
        
        patientCard.innerHTML = `
            <h3><i class="fas fa-user"></i> ${patient.name}</h3>
            <p><i class="fas fa-calendar"></i> Arrived: ${formatDate(patient.arrival_date)}</p>
            <p><i class="fas fa-globe"></i> From: ${patient.country_of_origin || 'Not specified'}</p>
            <p><i class="fas fa-stethoscope"></i> Treatment: ${patient.treatment_type || 'Not specified'}</p>
            <div class="total-expenses">
                <i class="fas fa-dollar-sign"></i> Total Expenses: Loading...
            </div>
        `;
        
        patientsList.appendChild(patientCard);
        
        // Load total expenses for this patient
        loadPatientTotal(patient.id, patientCard);
    });
}

// Load patient total expenses
async function loadPatientTotal(patientId, cardElement) {
    try {
        const response = await fetch(`${API_BASE_URL}/patients/${patientId}/total`);
        const data = await response.json();
        
        if (response.ok) {
            const totalElement = cardElement.querySelector('.total-expenses');
            totalElement.innerHTML = `<i class="fas fa-dollar-sign"></i> Total Expenses: $${data.total_expenses.toFixed(2)}`;
        }
    } catch (error) {
        console.error('Error loading patient total:', error);
    }
}

// Show patient details in modal
async function showPatientDetails(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patients/${patientId}`);
        const data = await response.json();
        
        if (response.ok) {
            const patient = data.patient;
            const detailsContainer = document.getElementById('patientDetails');
            
            detailsContainer.innerHTML = `
                <h2><i class="fas fa-user"></i> ${patient.name}</h2>
                <div style="margin: 20px 0;">
                    <p><strong>Arrival Date:</strong> ${formatDate(patient.arrival_date)}</p>
                    <p><strong>Country of Origin:</strong> ${patient.country_of_origin || 'Not specified'}</p>
                    <p><strong>Treatment Type:</strong> ${patient.treatment_type || 'Not specified'}</p>
                </div>
                
                <div class="report-summary">
                    <div class="summary-card">
                        <h3>$${patient.total_expenses.toFixed(2)}</h3>
                        <p>Total Expenses</p>
                    </div>
                    <div class="summary-card">
                        <h3>$${patient.expenses_by_type.housing.toFixed(2)}</h3>
                        <p>Housing</p>
                    </div>
                    <div class="summary-card">
                        <h3>$${patient.expenses_by_type.personal.toFixed(2)}</h3>
                        <p>Personal</p>
                    </div>
                    <div class="summary-card">
                        <h3>$${patient.expenses_by_type.treatment.toFixed(2)}</h3>
                        <p>Treatment</p>
                    </div>
                </div>
                
                <h3><i class="fas fa-list"></i> Expenses</h3>
                <div class="expenses-list">
                    ${patient.expenses.map(expense => `
                        <div class="expense-item">
                            <div class="expense-info">
                                <h4>${expense.description || 'No description'}</h4>
                                <p>${formatDate(expense.expense_date)}</p>
                            </div>
                            <div>
                                <span class="expense-amount">$${expense.amount.toFixed(2)}</span>
                                <span class="expense-type ${expense.expense_type}">${expense.expense_type}</span>
                            </div>
                        </div>
                    `).join('')}
                </div>
            `;
            
            patientModal.style.display = 'block';
        } else {
            showNotification('Error loading patient details', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Load expenses
async function loadExpenses() {
    try {
        const response = await fetch(`${API_BASE_URL}/expenses`);
        const data = await response.json();
        
        if (response.ok) {
            expenses = data.expenses;
            displayExpenses();
        } else {
            showNotification('Error loading expenses', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Display expenses
function displayExpenses() {
    expensesList.innerHTML = '';
    
    if (expenses.length === 0) {
        expensesList.innerHTML = '<p style="text-align: center; color: #718096;">No expenses found. Add an expense to get started.</p>';
        return;
    }
    
    // Sort expenses by date (newest first)
    const sortedExpenses = expenses.sort((a, b) => new Date(b.expense_date) - new Date(a.expense_date));
    
    sortedExpenses.slice(0, 10).forEach(expense => { // Show only last 10 expenses
        const expenseItem = document.createElement('div');
        expenseItem.className = 'expense-item';
        
        // Find patient name
        const patient = patients.find(p => p.id === expense.patient_id);
        const patientName = patient ? patient.name : 'Unknown Patient';
        
        expenseItem.innerHTML = `
            <div class="expense-info">
                <h4>${expense.description || 'No description'}</h4>
                <p><i class="fas fa-user"></i> ${patientName} • ${formatDate(expense.expense_date)}</p>
            </div>
            <div>
                <span class="expense-amount">$${expense.amount.toFixed(2)}</span>
                <span class="expense-type ${expense.expense_type}">${expense.expense_type}</span>
            </div>
        `;
        
        expensesList.appendChild(expenseItem);
    });
}

// Load patients for dropdown
async function loadPatientsForDropdown() {
    const expensePatientSelect = document.getElementById('expensePatient');
    const reportPatientSelect = document.getElementById('reportPatient');
    
    // Clear existing options (except first one)
    expensePatientSelect.innerHTML = '<option value="">Select a patient</option>';
    reportPatientSelect.innerHTML = '<option value="">Select a patient</option>';
    
    patients.forEach(patient => {
        const option1 = document.createElement('option');
        option1.value = patient.id;
        option1.textContent = patient.name;
        expensePatientSelect.appendChild(option1);
        
        const option2 = document.createElement('option');
        option2.value = patient.id;
        option2.textContent = patient.name;
        reportPatientSelect.appendChild(option2);
    });
}

// Handle report patient change
async function handleReportPatientChange(event) {
    const patientId = event.target.value;
    
    if (!patientId) {
        reportContent.innerHTML = '';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/patients/${patientId}`);
        const data = await response.json();
        
        if (response.ok) {
            const patient = data.patient;
            displayPatientReport(patient);
        } else {
            showNotification('Error loading patient report', 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Display patient report
function displayPatientReport(patient) {
    reportContent.innerHTML = `
        <h3><i class="fas fa-user"></i> ${patient.name} - Expense Report</h3>
        
        <div class="report-summary">
            <div class="summary-card">
                <h3>$${patient.total_expenses.toFixed(2)}</h3>
                <p>Total Expenses</p>
            </div>
            <div class="summary-card">
                <h3>$${patient.expenses_by_type.housing.toFixed(2)}</h3>
                <p>Housing Expenses</p>
            </div>
            <div class="summary-card">
                <h3>$${patient.expenses_by_type.personal.toFixed(2)}</h3>
                <p>Personal Expenses</p>
            </div>
            <div class="summary-card">
                <h3>$${patient.expenses_by_type.treatment.toFixed(2)}</h3>
                <p>Treatment Expenses</p>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h4><i class="fas fa-list"></i> Detailed Expenses</h4>
            <div class="expenses-list">
                ${patient.expenses.map(expense => `
                    <div class="expense-item">
                        <div class="expense-info">
                            <h4>${expense.description || 'No description'}</h4>
                            <p>${formatDate(expense.expense_date)}</p>
                        </div>
                        <div>
                            <span class="expense-amount">$${expense.amount.toFixed(2)}</span>
                            <span class="expense-type ${expense.expense_type}">${expense.expense_type}</span>
                        </div>
                    </div>
                `).join('')}
            </div>
        </div>
    `;
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function showNotification(message, type = 'success') {
    const notificationText = document.getElementById('notificationText');
    notificationText.textContent = message;
    
    notification.className = `notification ${type}`;
    notification.style.display = 'flex';
    
    // Auto hide after 5 seconds
    setTimeout(() => {
        notification.style.display = 'none';
    }, 5000);
}

// Close notification
document.getElementById('closeNotification').addEventListener('click', () => {
    notification.style.display = 'none';
});

