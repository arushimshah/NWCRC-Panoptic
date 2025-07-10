/**
 * Main JavaScript file for UDS Test Results System
 * Path: /app/static/js/main.js
 */

// Initialize when document is ready
$(document).ready(function() {
    // Enable all tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
    
    // Enable all popovers
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    const popoverList = [...popoverTriggerList].map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));
    
    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        $('.alert-dismissible').fadeOut('slow');
    }, 5000);
    
    // Initialize common components
    initDatePickers();
    initTableSorting();
    
    // Add specific page initializations
    if ($('#substance-breakdown-chart').length) {
        initReportingCharts();
    }
    
    if ($('#patient-search-input').length) {
        initPatientSearch();
    }
});

/**
 * Initialize date picker inputs
 */
function initDatePickers() {
    // Simple initialization for date inputs
    // This can be expanded with more sophisticated date picker libraries if needed
    const dateInputs = document.querySelectorAll('input[type="date"]');
    
    // Set default values for date range pickers (if no value set)
    dateInputs.forEach(input => {
        if (input.classList.contains('start-date') && !input.value) {
            // Default to 30 days ago for start date
            const thirtyDaysAgo = new Date();
            thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);
            input.valueAsDate = thirtyDaysAgo;
        }
        
        if (input.classList.contains('end-date') && !input.value) {
            // Default to today for end date
            input.valueAsDate = new Date();
        }
    });
    
    // Add event listeners for date range form submission
    const dateRangeForm = document.querySelector('.date-range-form');
    if (dateRangeForm) {
        dateRangeForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Get date values
            const startDate = document.querySelector('input.start-date').value;
            const endDate = document.querySelector('input.end-date').value;
            
            // Trigger data refresh based on page type
            if (document.getElementById('substance-breakdown-chart')) {
                loadReportingData(startDate, endDate);
            } else if (document.querySelector('.test-table')) {
                loadTestData(startDate, endDate);
            }
        });
    }
}

/**
 * Initialize table sorting functionality
 */
function initTableSorting() {
    // Add click handlers to sortable table headers
    document.querySelectorAll('th.sortable').forEach(header => {
        header.addEventListener('click', function() {
            const table = this.closest('table');
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            
            // Get sort direction
            const isAscending = this.classList.contains('asc');
            
            // Update header classes
            table.querySelectorAll('th.sortable').forEach(th => {
                th.classList.remove('asc', 'desc');
            });
            
            this.classList.add(isAscending ? 'desc' : 'asc');
            
            // Get column index
            const columnIndex = Array.from(this.parentNode.children).indexOf(this);
            
            // Sort rows
            rows.sort((a, b) => {
                const aValue = a.children[columnIndex].textContent.trim();
                const bValue = b.children[columnIndex].textContent.trim();
                
                // Check if values are dates
                if (aValue.match(/^\d{4}-\d{2}-\d{2}/) && bValue.match(/^\d{4}-\d{2}-\d{2}/)) {
                    return isAscending ? 
                        new Date(aValue) - new Date(bValue) : 
                        new Date(bValue) - new Date(aValue);
                }
                
                // Check if values are numbers
                if (!isNaN(aValue) && !isNaN(bValue)) {
                    return isAscending ? 
                        parseFloat(aValue) - parseFloat(bValue) : 
                        parseFloat(bValue) - parseFloat(aValue);
                }
                
                // Default to string comparison
                return isAscending ? 
                    aValue.localeCompare(bValue) : 
                    bValue.localeCompare(aValue);
            });
            
            // Reorder rows
            rows.forEach(row => tbody.appendChild(row));
        });
    });
}

/**
 * Initialize patient search functionality for match resolution
 */
function initPatientSearch() {
    const searchInput = document.getElementById('patient-search-input');
    const searchResults = document.getElementById('patient-search-results');
    
    // Add event listener for search input
    searchInput.addEventListener('input', debounce(function() {
        const query = this.value.trim();
        
        if (query.length < 3) {
            searchResults.innerHTML = '<p class="text-muted">Enter at least 3 characters to search</p>';
            return;
        }
        
        // Show loading indicator
        searchResults.innerHTML = '<p class="text-muted"><i class="fas fa-spinner fa-spin"></i> Searching...</p>';
        
        // Fetch search results
        fetch(`/patient-match/search-patients?query=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                if (data.length === 0) {
                    searchResults.innerHTML = '<p class="text-muted">No patients found</p>';
                    return;
                }
                
                // Render results
                let resultsHtml = '<div class="list-group">';
                data.forEach(patient => {
                    resultsHtml += `
                        <button type="button" class="list-group-item list-group-item-action patient-result" 
                                data-patient-id="${patient.patient_id}" 
                                data-patient-name="${patient.first_name} ${patient.last_name}"
                                data-patient-dob="${patient.date_of_birth}">
                            <strong>${patient.last_name}, ${patient.first_name}</strong>
                            <br>
                            <small>DOB: ${patient.date_of_birth} | ID: ${patient.patient_id}</small>
                        </button>
                    `;
                });
                resultsHtml += '</div>';
                
                searchResults.innerHTML = resultsHtml;
                
                // Add click listeners to results
                document.querySelectorAll('.patient-result').forEach(result => {
                    result.addEventListener('click', function() {
                        const patientId = this.dataset.patientId;
                        const patientName = this.dataset.patientName;
                        
                        // Determine which form we're working with
                        const unmatchedForm = this.closest('.unmatched-resolution-form');
                        const multipleMatchForm = this.closest('.multiple-match-resolution-form');
                        
                        if (unmatchedForm) {
                            unmatchedForm.querySelector('input[name="patient_id"]').value = patientId;
                            unmatchedForm.querySelector('.selected-patient').textContent = patientName;
                            unmatchedForm.querySelector('.selected-patient-container').classList.remove('d-none');
                            unmatchedForm.querySelector('.resolve-btn').disabled = false;
                        } else if (multipleMatchForm) {
                            multipleMatchForm.querySelector('input[name="selected_patient_id"]').value = patientId;
                            multipleMatchForm.querySelector('.selected-patient').textContent = patientName;
                            multipleMatchForm.querySelector('.selected-patient-container').classList.remove('d-none');
                            multipleMatchForm.querySelector('.resolve-btn').disabled = false;
                        }
                        
                        // Clear search results
                        searchResults.innerHTML = '';
                        searchInput.value = '';
                    });
                });
            })
            .catch(error => {
                searchResults.innerHTML = `<p class="text-danger">Error: ${error.message}</p>`;
            });
    }, 300));
}

/**
 * Initialize charts on the reporting page
 */
function initReportingCharts() {
    // Load initial data
    const startDate = document.querySelector('input.start-date').value;
    const endDate = document.querySelector('input.end-date').value;
    
    loadReportingData(startDate, endDate);
}

/**
 * Load reporting data and update charts
 * @param {string} startDate - Start date in YYYY-MM-DD format
 * @param {string} endDate - End date in YYYY-MM-DD format
 */
function loadReportingData(startDate, endDate) {
    // Show loading indicators
    document.querySelectorAll('.chart-container').forEach(container => {
        container.innerHTML = '<div class="text-center my-5"><i class="fas fa-spinner fa-spin fa-2x"></i><p class="mt-2">Loading data...</p></div>';
    });
    
    // Load substance breakdown data
    fetch(`/reporting/substance-breakdown?start_date=${startDate}&end_date=${endDate}`)
        .then(response => response.json())
        .then(data => {
            renderSubstanceBreakdownChart(data);
        })
        .catch(error => {
            console.error('Error loading substance breakdown data:', error);
            document.getElementById('substance-breakdown-chart').innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-circle me-2"></i>
                    Error loading data: ${error.message}
                </div>
            `;
        });
    
    // Load monthly breakdown data
    fetch(`/reporting/monthly-breakdown?start_date=${startDate}&end_date=${endDate}`)
        .then(response => response.json())
        .then(data => {
            renderMonthlyBreakdownChart(data);
        })
        .catch(error => {
            console.error('Error loading monthly breakdown data:', error);
            document.getElementById('monthly-breakdown-chart').innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-circle me-2"></i>
                    Error loading data: ${error.message}
                </div>
            `;
        });
    
    // Load statistics
    fetch(`/reporting/statistics?start_date=${startDate}&end_date=${endDate}`)
        .then(response => response.json())
        .then(data => {
            renderStatistics(data);
        })
        .catch(error => {
            console.error('Error loading statistics:', error);
            document.getElementById('statistics-container').innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-circle me-2"></i>
                    Error loading data: ${error.message}
                </div>
            `;
        });
}

/**
 * Render substance breakdown chart
 * @param {Object} data - Substance breakdown data
 */
function renderSubstanceBreakdownChart(data) {
    const ctx = document.getElementById('substance-breakdown-chart').getContext('2d');
    
    // Clear any existing chart
    if (window.substanceChart) {
        window.substanceChart.destroy();
    }
    
    // Create new chart
    window.substanceChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.substances,
            datasets: [{
                label: 'Positive Tests',
                data: data.counts,
                backgroundColor: 'rgba(220, 53, 69, 0.7)',
                borderColor: 'rgba(220, 53, 69, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Positive Tests by Substance',
                    font: {
                        size: 16
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const count = context.raw;
                            const percent = data.percentages[context.dataIndex];
                            return `${count} tests (${percent}% of total)`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Positive Tests'
                    }
                }
            }
        }
    });
}

/**
 * Render monthly breakdown chart
 * @param {Array} data - Monthly breakdown data
 */
function renderMonthlyBreakdownChart(data) {
    const ctx = document.getElementById('monthly-breakdown-chart').getContext('2d');
    
    // Clear any existing chart
    if (window.monthlyChart) {
        window.monthlyChart.destroy();
    }
    
    // Extract data for chart
    const labels = data.map(item => {
        const [year, month] = item.month.split('-');
        return `${getMonthName(parseInt(month))} ${year}`;
    });
    
    const totalTests = data.map(item => item.total_tests);
    const positiveTests = data.map(item => item.positive_tests);
    const negativeTests = data.map(item => item.negative_tests);
    
    // Create new chart
    window.monthlyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Total Tests',
                    data: totalTests,
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    borderColor: 'rgba(0, 123, 255, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                },
                {
                    label: 'Positive Tests',
                    data: positiveTests,
                    backgroundColor: 'rgba(220, 53, 69, 0.1)',
                    borderColor: 'rgba(220, 53, 69, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                },
                {
                    label: 'Negative Tests',
                    data: negativeTests,
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    borderColor: 'rgba(40, 167, 69, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Monthly Test Results',
                    font: {
                        size: 16
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Number of Tests'
                    }
                }
            }
        }
    });
}

/**
 * Render statistics
 * @param {Object} data - Statistics data
 */
function renderStatistics(data) {
    const container = document.getElementById('statistics-container');
    
    // Create HTML for statistics
    let html = `
        <div class="card mb-4">
            <div class="card-header">
                <h5 class="mb-0">Test Statistics</h5>
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-md-4">
                        <div class="stats-box text-center p-3 border rounded mb-3">
                            <h3>${data.total_tests}</h3>
                            <p class="mb-0">Total Tests</p>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="stats-box text-center p-3 border rounded mb-3 text-danger">
                            <h3>${data.positive_tests}</h3>
                            <p class="mb-0">Positive Tests</p>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="stats-box text-center p-3 border rounded mb-3 text-success">
                            <h3>${data.negative_tests}</h3>
                            <p class="mb-0">Negative Tests</p>
                        </div>
                    </div>
                </div>
                
                <h6 class="mt-4 mb-3">Status Breakdown</h6>
                <div class="row">
                    <div class="col-md-3">
                        <div class="stats-box text-center p-2 border rounded mb-3">
                            <h4>${data.status_breakdown.immediate_matches}</h4>
                            <p class="mb-0 small">Immediate Matches</p>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-box text-center p-2 border rounded mb-3">
                            <h4>${data.status_breakdown.multiple_matches}</h4>
                            <p class="mb-0 small">Multiple Matches</p>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-box text-center p-2 border rounded mb-3">
                            <h4>${data.status_breakdown.unmatched}</h4>
                            <p class="mb-0 small">Unmatched</p>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-box text-center p-2 border rounded mb-3">
                            <h4>${data.status_breakdown.resolved}</h4>
                            <p class="mb-0 small">Resolved</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Update container
    container.innerHTML = html;
}

/**
 * Get month name from month number (1-12)
 * @param {number} monthNum - Month number (1-12)
 * @returns {string} Month name
 */
function getMonthName(monthNum) {
    const months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ];
    return months[monthNum - 1];
}

/**
 * Handle form submission for resolving unmatched test
 * @param {number} unmatchedTestId - ID of the unmatched test
 * @param {number} patientId - ID of the selected patient
 */
function resolveUnmatchedTest(unmatchedTestId, patientId) {
    // Validate input
    if (!patientId) {
        alert('Please select a patient before resolving.');
        return;
    }
    
    // Show loading indicator
    document.querySelector(`#unmatched-${unmatchedTestId} .resolve-btn`).innerHTML = '<i class="fas fa-spinner fa-spin"></i> Resolving...';
    
    // Prepare data
    const data = {
        unmatchedTestId: unmatchedTestId,
        patientId: patientId
    };
    
    // Send request
    fetch('/patient-match/resolve-unmatched', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Show success message
            document.querySelector(`#unmatched-${unmatchedTestId}`).innerHTML = `
                <div class="alert alert-success">
                    <i class="fas fa-check-circle me-2"></i>${data.message}
                </div>
            `;
            
            // Remove card after 3 seconds
            setTimeout(() => {
                document.querySelector(`#unmatched-${unmatchedTestId}`).remove();
                
                // Check if there are no more unmatched tests
                if (document.querySelectorAll('.unmatched-card').length === 0) {
                    document.querySelector('#unmatched-container').innerHTML = `
                        <div class="alert alert-info">
                            <i class="fas fa-info-circle me-2"></i>No unmatched tests to resolve.
                        </div>
                    `;
                }
            }, 3000);
        } else {
            // Show error message
            document.querySelector(`#unmatched-${unmatchedTestId} .resolve-btn`).innerHTML = 'Resolve';
            document.querySelector(`#unmatched-${unmatchedTestId}`).insertAdjacentHTML('beforeend', `
                <div class="alert alert-danger mt-2">
                    <i class="fas fa-times-circle me-2"></i>${data.message}
                </div>
            `);
        }
    })
    .catch(error => {
        console.error('Error resolving unmatched test:', error);
        document.querySelector(`#unmatched-${unmatchedTestId} .resolve-btn`).innerHTML = 'Resolve';
        document.querySelector(`#unmatched-${unmatchedTestId}`).insertAdjacentHTML('beforeend', `
            <div class="alert alert-danger mt-2">
                <i class="fas fa-times-circle me-2"></i>Error: ${error.message}
            </div>
        `);
    });
}

/**
 * Handle form submission for resolving multiple match test
 * @param {number} multipleMatchId - ID of the multiple match test
 * @param {number} selectedPatientId - ID of the selected patient
 */
function resolveMultipleMatch(multipleMatchId, selectedPatientId) {
    // Validate input
    if (!selectedPatientId) {
        alert('Please select a patient before resolving.');
        return;
    }
    
    // Show loading indicator
    document.querySelector(`#multiple-match-${multipleMatchId} .resolve-btn`).innerHTML = '<i class="fas fa-spinner fa-spin"></i> Resolving...';
    
    // Prepare data
    const data = {
        multipleMatchId: multipleMatchId,
        selectedPatientId: selectedPatientId
    };
    
    // Send request
    fetch('/patient-match/resolve-multiple', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Show success message
            document.querySelector(`#multiple-match-${multipleMatchId}`).innerHTML = `
                <div class="alert alert-success">
                    <i class="fas fa-check-circle me-2"></i>${data.message}
                </div>
            `;
            
            // Remove card after 3 seconds
            setTimeout(() => {
                document.querySelector(`#multiple-match-${multipleMatchId}`).remove();
                
                // Check if there are no more multiple matches
                if (document.querySelectorAll('.multiple-match-card').length === 0) {
                    document.querySelector('#multiple-match-container').innerHTML = `
                        <div class="alert alert-info">
                            <i class="fas fa-info-circle me-2"></i>No multiple matches to resolve.
                        </div>
                    `;
                }
            }, 3000);
        } else {
            // Show error message
            document.querySelector(`#multiple-match-${multipleMatchId} .resolve-btn`).innerHTML = 'Resolve';
            document.querySelector(`#multiple-match-${multipleMatchId}`).insertAdjacentHTML('beforeend', `
                <div class="alert alert-danger mt-2">
                    <i class="fas fa-times-circle me-2"></i>${data.message}
                </div>
            `);
        }
    })
    .catch(error => {
        console.error('Error resolving multiple match:', error);
        document.querySelector(`#multiple-match-${multipleMatchId} .resolve-btn`).innerHTML = 'Resolve';
        document.querySelector(`#multiple-match-${multipleMatchId}`).insertAdjacentHTML('beforeend', `
            <div class="alert alert-danger mt-2">
                <i class="fas fa-times-circle me-2"></i>Error: ${error.message}
            </div>
        `);
    });
}

/**
 * Format test status for display
 * @param {string} status - Test status
 * @returns {string} Formatted status
 */
function formatStatus(status) {
    switch (status) {
        case 'immediate_match':
            return 'Immediate Match';
        case 'multiple_matches':
            return 'Multiple Matches';
        case 'unmatched':
            return 'Unmatched';
        case 'resolved':
            return 'Resolved';
        default:
            return status.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
}

/**
 * Debounce function to limit the rate at which a function can fire
 * @param {Function} func - Function to debounce
 * @param {number} wait - Milliseconds to wait
 * @returns {Function} Debounced function
 */
function debounce(func, wait) {
    let timeout;
    return function() {
        const context = this;
        const args = arguments;
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            func.apply(context, args);
        }, wait);
    };
}