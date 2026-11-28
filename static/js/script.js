// static/js/script.js

document.addEventListener('DOMContentLoaded', function () {

    // 1. Automatically dismiss flash alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            if (typeof bootstrap !== 'undefined') {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                bsAlert.close();
            }
        }, 5000);
    });

    // 2. Image preview when selecting a file in Report Item forms
    const imageInput = document.querySelector('input[type="file"][name="image"]');
    if (imageInput) {
        imageInput.addEventListener('change', function (event) {
            const file = event.target.files[0];
            if (file) {
                let previewContainer = document.getElementById('image-preview-box');
                if (!previewContainer) {
                    previewContainer = document.createElement('div');
                    previewContainer.id = 'image-preview-box';
                    previewContainer.className = 'mt-3 text-center';
                    imageInput.parentNode.appendChild(previewContainer);
                }

                const reader = new FileReader();
                reader.onload = function (e) {
                    previewContainer.innerHTML = `
                        <small class="text-muted d-block mb-1">Image Preview:</small>
                        <img src="${e.target.result}" class="img-thumbnail rounded shadow-sm" style="max-height: 180px;" alt="Selected Image">
                    `;
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // 3. Add loading state spinner to submit buttons on form submission
    const forms = document.querySelectorAll('form');
    forms.forEach(function (form) {
        form.addEventListener('submit', function () {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !form.classList.contains('no-spinner')) {
                setTimeout(() => {
                    submitBtn.disabled = true;
                    submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Processing...`;
                }, 50);
            }
        });
    });

});