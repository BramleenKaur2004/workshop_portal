/**
 * Departmental Workshop & Speaker Portal - Client-Side Form Validation
 * Provides instant inline validation hints for accessible and friendly UX.
 */

document.addEventListener('DOMContentLoaded', () => {
    const forms = document.querySelectorAll('.validated-form');

    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');

        // Attach real-time validation listeners
        inputs.forEach(input => {
            input.addEventListener('input', () => validateField(input));
            input.addEventListener('blur', () => validateField(input));
            input.addEventListener('change', () => validateField(input));
        });

        // Form submission validation interceptor
        form.addEventListener('submit', (e) => {
            let formValid = true;
            let firstInvalid = null;

            inputs.forEach(input => {
                const isValid = validateField(input);
                if (!isValid) {
                    formValid = false;
                    if (!firstInvalid) {
                        firstInvalid = input;
                    }
                }
            });

            // Special cross-field validations for workshops
            const startTimeInput = form.querySelector('input[name="start_time"]');
            const endTimeInput = form.querySelector('input[name="end_time"]');
            if (startTimeInput && endTimeInput && startTimeInput.value && endTimeInput.value) {
                const timeValid = validateTimeRange(startTimeInput, endTimeInput);
                if (!timeValid) {
                    formValid = false;
                    if (!firstInvalid) firstInvalid = endTimeInput;
                }
            }

            if (!formValid) {
                e.preventDefault();
                if (firstInvalid) {
                    firstInvalid.focus();
                }
            }
        });
    });

    /**
     * Validates an individual field and updates its inline hint.
     */
    function validateField(input) {
        // Skip hidden inputs or csrf tokens
        if (input.type === 'hidden' || input.name === 'csrfmiddlewaretoken') {
            return true;
        }

        const hintElement = document.getElementById(`error_${input.name}`);
        let errorMessage = '';

        const val = input.value ? input.value.trim() : '';

        // 1. Required validation
        if (input.hasAttribute('required') && !val && input.type !== 'file') {
            errorMessage = 'This field is required.';
        }

        // 2. Email format validation
        if (!errorMessage && input.type === 'email' && val) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(val)) {
                errorMessage = 'Please enter a valid email address (e.g., scholar@dept.edu).';
            }
        }

        // 3. Date validation (Cannot be in the past)
        if (!errorMessage && input.name === 'session_date' && val) {
            const selectedDate = new Date(val + 'T00:00:00');
            const today = new Date();
            today.setHours(0, 0, 0, 0);

            if (selectedDate < today) {
                errorMessage = 'Session date cannot be in the past.';
            }
        }

        // 4. Seat limit validation (1 to 500)
        if (!errorMessage && input.name === 'seat_limit' && val) {
            const seats = parseInt(val, 10);
            if (isNaN(seats) || seats < 1) {
                errorMessage = 'Seat limit must be at least 1 seat.';
            } else if (seats > 500) {
                errorMessage = 'Seat limit cannot exceed auditorium capacity (500).';
            }
        }

        // 5. File upload validation (Format & size for profile photo)
        if (input.type === 'file' && input.files && input.files.length > 0) {
            const file = input.files[0];
            const allowedExts = ['jpg', 'jpeg', 'png', 'webp'];
            const ext = file.name.split('.').pop().toLowerCase();
            const maxBytes = 2 * 1024 * 1024; // 2 MB

            if (!allowedExts.includes(ext)) {
                errorMessage = `Unsupported image format. Allowed formats: ${allowedExts.join(', ')}.`;
            } else if (file.size > maxBytes) {
                const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
                errorMessage = `Image is too large (${sizeMB} MB). Max allowed size is 2 MB.`;
            }
        }

        // 6. Time validation if both start and end exist
        if (input.name === 'end_time' || input.name === 'start_time') {
            const form = input.closest('form');
            const startInput = form.querySelector('input[name="start_time"]');
            const endInput = form.querySelector('input[name="end_time"]');
            if (startInput && endInput && startInput.value && endInput.value) {
                validateTimeRange(startInput, endInput);
            }
        }

        // Update UI styling and hint
        if (errorMessage) {
            input.classList.add('is-invalid');
            input.setAttribute('aria-invalid', 'true');
            if (hintElement) {
                hintElement.textContent = errorMessage;
                hintElement.style.display = 'block';
            }
            return false;
        } else {
            input.classList.remove('is-invalid');
            input.removeAttribute('aria-invalid');
            if (hintElement && input.name !== 'end_time') {
                hintElement.textContent = '';
                hintElement.style.display = 'none';
            }
            return true;
        }
    }

    /**
     * Cross-field validation for start_time, end_time, and duration constraints.
     */
    function validateTimeRange(startInput, endInput) {
        const hintElement = document.getElementById('error_end_time');
        const startVal = startInput.value;
        const endVal = endInput.value;

        if (!startVal || !endVal) return true;

        const [sHours, sMins] = startVal.split(':').map(Number);
        const [eHours, eMins] = endVal.split(':').map(Number);

        const startTotalMinutes = sHours * 60 + sMins;
        const endTotalMinutes = eHours * 60 + eMins;
        const durationMinutes = endTotalMinutes - startTotalMinutes;

        let errorMsg = '';

        if (endTotalMinutes <= startTotalMinutes) {
            errorMsg = 'End time must be after start time.';
        } else if (durationMinutes < 30) {
            errorMsg = 'Workshop duration must be at least 30 minutes.';
        } else if (durationMinutes > 480) {
            errorMsg = 'Workshop duration cannot exceed 8 hours.';
        }

        if (errorMsg) {
            endInput.classList.add('is-invalid');
            endInput.setAttribute('aria-invalid', 'true');
            if (hintElement) {
                hintElement.textContent = errorMsg;
                hintElement.style.display = 'block';
            }
            return false;
        } else {
            endInput.classList.remove('is-invalid');
            endInput.removeAttribute('aria-invalid');
            if (hintElement) {
                hintElement.textContent = '';
                hintElement.style.display = 'none';
            }
            return true;
        }
    }
});
