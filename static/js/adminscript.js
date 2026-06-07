/* Admin Login JS */
document.getElementById('toggleKey').addEventListener('click', function() {
        const passcode = document.getElementById('password-input');
        const toggleIcon = document.getElementById('toggleKey');

        if (passcode.type === 'password') {
            passcode.type = 'text';
            toggleIcon.classList.remove('fa-eye');
            toggleIcon.classList.add('fa-eye-slash');
        } else {
            passcode.type = 'password';
            toggleIcon.classList.remove('fa-eye-slash');
            toggleIcon.classList.add('fa-eye');
        }
    });

/* Admin Dashbaord JS */
document.addEventListener('DOMContentLoaded', function() {
            const sidebarLinks = document.querySelectorAll('.admin-sidebar-nav-link');

            // For a static HTML file, we'll activate the "Dashboard" link by default.
            // In a real application, you would determine the active page dynamically
            // based on the URL path (e.g., window.location.pathname) or server-side rendering.
            const currentPageIdentifier = 'dashboard'; // Example: 'manage-vehicles' if on that page

            sidebarLinks.forEach(link => {
                // Remove active class from all links first
                link.classList.remove('active');

                // Check if the link's data-page attribute matches the current page identifier
                if (link.dataset.page === currentPageIdentifier) {
                    link.classList.add('active');
                }
            });
        });


/*Admin report & analytics JS */
document.addEventListener('DOMContentLoaded', function() {
            // --- Sidebar Active State Logic ---
            const sidebarLinks = document.querySelectorAll('.admin-sidebar-nav-link');
            const currentPageIdentifier = 'reports'; // This page's identifier

            sidebarLinks.forEach(link => {
                link.classList.remove('active');
                if (link.dataset.page === currentPageIdentifier) {
                    link.classList.add('active');
                }
            });

            // --- Report Filters Logic ---
            const dateRangeSelect = document.getElementById('dateRange');
            const customDateRangeDiv = document.getElementById('customDateRange');
            const customEndDateDiv = document.getElementById('customEndDate');
            const applyFiltersBtn = document.getElementById('applyFiltersBtn');

            // Function to toggle custom date range visibility
            function toggleCustomDateRange() {
                if (dateRangeSelect.value === 'custom') {
                    customDateRangeDiv.style.display = 'block';
                    customEndDateDiv.style.display = 'block';
                } else {
                    customDateRangeDiv.style.display = 'none';
                    customEndDateDiv.style.display = 'none';
                }
            }

            // Initial call to set visibility on page load
            toggleCustomDateRange();

            // Event listener for date range change
            dateRangeSelect.addEventListener('change', toggleCustomDateRange);

            // Event listener for Apply Filters button
            applyFiltersBtn.addEventListener('click', function() {
                const selectedDateRange = dateRangeSelect.value;
                const startDate = document.getElementById('startDate').value;
                const endDate = document.getElementById('endDate').value;
                const vehicleTypeFilter = document.getElementById('vehicleTypeFilter').value;

                // In a real application, you would collect these filter values
                // and send them to your backend API to fetch filtered report data.
                console.log('Applying Filters:');
                console.log('  Date Range:', selectedDateRange);
                if (selectedDateRange === 'custom') {
                    console.log('    Start Date:', startDate);
                    console.log('    End Date:', endDate);
                }
                console.log('  Vehicle Type:', vehicleTypeFilter);

                alert('Filters applied! (Data would be fetched and updated here)');
            });
        });

/*Admin system setting JS */
document.addEventListener('DOMContentLoaded', function() {
            // --- Sidebar Active State Logic ---
            const sidebarLinks = document.querySelectorAll('.admin-sidebar-nav-link');
            const currentPageIdentifier = 'settings'; // This page's identifier

            sidebarLinks.forEach(link => {
                link.classList.remove('active');
                if (link.dataset.page === currentPageIdentifier) {
                    link.classList.add('active');
                }
            });

            // --- System Settings Form Logic ---
            const systemSettingsForm = document.getElementById('systemSettingsForm');

            systemSettingsForm.addEventListener('submit', function(event) {
                event.preventDefault(); // Prevent default form submission

                // Collect all form data
                const formData = new FormData(systemSettingsForm);
                const settings = {};
                for (let [key, value] of formData.entries()) {
                    // Handle checkboxes specifically (checked = 'on' or undefined)
                    if (systemSettingsForm.elements[key].type === 'checkbox') {
                        settings[key] = systemSettingsForm.elements[key].checked;
                    } else {
                        settings[key] = value;
                    }
                }

                // In a real application, you would send this 'settings' object
                // to your backend API to save the configurations.
                console.log('Saving System Settings:', settings);

                // Simulate a success message (replace with actual backend response handling)
                alert('System settings saved successfully!');
                // In a real app, you might show a toast notification or redirect
            });
        });