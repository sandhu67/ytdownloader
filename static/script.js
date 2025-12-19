// Handle form submission and show status
document.getElementById('download-form').addEventListener('submit', function(event) {
    // Optional: Prevent default if you want to handle via AJAX, but for now, let it submit
    document.getElementById('status').textContent = 'Fetching streams... Please wait.';
});

// You can add more JS here, like download progress or error handling