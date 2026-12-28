/**
 * FEEDBACK.JS
 * Handles service feedback and rating functionality
 * - Display rating modal when user clicks on a service
 * - Submit feedback to backend
 * - Display average ratings and feedback on service details
 */

console.log("📦 feedback.js EXECUTED");

let currentServiceForFeedback = null; // Track which service is being rated

// =========================
// FEEDBACK MODAL MANAGEMENT
// =========================

/**
 * Open feedback modal for a service
 */
function openFeedbackModal(serviceId, serviceName) {
    console.log(`Opening feedback modal for service: ${serviceName} (ID: ${serviceId})`);
    
    currentServiceForFeedback = serviceId;
    
    // Create modal HTML if it doesn't exist
    if (!document.getElementById("feedback-modal")) {
        createFeedbackModal();
    }
    
    // Update modal title
    document.getElementById("feedback-service-name").textContent = serviceName;
    
    // Show the modal
    const modal = document.getElementById("feedback-modal");
    modal.style.display = "flex";
    
    // Load user's existing feedback if any
    loadUserFeedback(serviceId);
    
    // Load and display overall rating
    loadAndDisplayOverallRating(serviceId);
    
    // Reset form
    resetFeedbackForm();
}

/**
 * Close feedback modal
 */
function closeFeedbackModal() {
    const modal = document.getElementById("feedback-modal");
    if (modal) {
        modal.style.display = "none";
    }
    currentServiceForFeedback = null;
}

/**
 * Create feedback modal HTML
 */
function createFeedbackModal() {
    const modalHTML = `
        <div id="feedback-modal" class="feedback-modal-overlay" style="display: none;">
            <div class="feedback-modal-content">
                <div class="feedback-modal-header">
                    <h2>Rate Service: <span id="feedback-service-name">Service Name</span></h2>
                    <button class="feedback-modal-close" onclick="closeFeedbackModal()">×</button>
                </div>
                
                <div class="feedback-modal-body">
                    <!-- Overall Rating Display -->
                    <div id="overall-rating-display" class="overall-rating-section">
                        <p class="rating-label">Overall Service Rating:</p>
                        <div id="overall-rating-content" class="rating-content">
                            <p>Loading rating...</p>
                        </div>
                    </div>
                    
                    <!-- Rating Stars -->
                    <div class="rating-section">
                        <label for="rating">Your Rating:</label>
                        <div class="star-rating">
                            ${[1, 2, 3, 4, 5].map(star => `
                                <span class="star" data-value="${star}" onclick="setRating(${star})">★</span>
                            `).join('')}
                        </div>
                        <p class="rating-display">Please select a rating</p>
                    </div>
                    
                    <!-- Comment -->
                    <div class="comment-section">
                        <label for="feedback-comment">Comment (Optional):</label>
                        <textarea 
                            id="feedback-comment" 
                            placeholder="Share your experience with this service..."
                            rows="4"
                            maxlength="500"
                        ></textarea>
                        <small id="char-count">0/500 characters</small>
                    </div>
                    
                    <!-- Error Message -->
                    <div id="feedback-error" class="feedback-error" style="display: none;"></div>
                </div>
                
                <div class="feedback-modal-footer">
                    <button class="btn-secondary" onclick="closeFeedbackModal()">Cancel</button>
                    <button class="btn-primary" id="submit-feedback-btn" onclick="submitFeedback()">
                        Submit Feedback
                    </button>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Attach character counter for comment
    const commentInput = document.getElementById("feedback-comment");
    commentInput.addEventListener("input", function() {
        document.getElementById("char-count").textContent = `${this.value.length}/500 characters`;
    });
}

/**
 * Set rating by clicking stars
 */
function setRating(rating) {
    // Update star display
    const stars = document.querySelectorAll(".star");
    stars.forEach((star, index) => {
        if (index < rating) {
            star.classList.add("selected");
        } else {
            star.classList.remove("selected");
        }
    });
    
    // Store rating
    document.getElementById("feedback-form-rating").value = rating;
    
    // Update display
    const ratingText = ['', 'Poor', 'Fair', 'Good', 'Very Good', 'Excellent'];
    document.querySelector(".rating-display").textContent = `Rating: ${rating}/5 (${ratingText[rating]})`;
}

/**
 * Reset feedback form
 */
function resetFeedbackForm() {
    document.getElementById("feedback-comment").value = "";
    document.getElementById("char-count").textContent = "0/500 characters";
    document.getElementById("feedback-error").style.display = "none";
    document.getElementById("feedback-error").textContent = "";
    
    // Reset stars
    document.querySelectorAll(".star").forEach(star => {
        star.classList.remove("selected");
    });
    document.querySelector(".rating-display").textContent = "Please select a rating";
    
    // Create hidden input for rating if it doesn't exist
    if (!document.getElementById("feedback-form-rating")) {
        const input = document.createElement("input");
        input.id = "feedback-form-rating";
        input.type = "hidden";
        input.value = "0";
        document.body.appendChild(input);
    } else {
        document.getElementById("feedback-form-rating").value = "0";
    }
}

/**
 * Submit feedback to backend
 */
function submitFeedback() {
    const rating = parseInt(document.getElementById("feedback-form-rating").value);
    const comment = document.getElementById("feedback-comment").value.trim();
    const errorDiv = document.getElementById("feedback-error");
    
    // Validation
    if (rating < 1 || rating > 5) {
        errorDiv.textContent = "Please select a rating between 1 and 5 stars.";
        errorDiv.style.display = "block";
        return;
    }
    
    if (!currentServiceForFeedback) {
        errorDiv.textContent = "Service not found. Please try again.";
        errorDiv.style.display = "block";
        return;
    }
    
    // Disable submit button
    const submitBtn = document.getElementById("submit-feedback-btn");
    submitBtn.disabled = true;
    submitBtn.textContent = "Submitting...";
    
    // Send to backend
    fetch("/api/feedback/add", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            service_id: currentServiceForFeedback,
            rating: rating,
            comment: comment || null
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show success message
            errorDiv.textContent = "Thank you! Your feedback has been submitted.";
            errorDiv.style.color = "#27ae60";
            errorDiv.style.display = "block";
            
            // Reload overall rating after successful submission
            loadAndDisplayOverallRating(currentServiceForFeedback);
            
            // Close modal after 2 seconds
            setTimeout(() => {
                closeFeedbackModal();
            }, 2000);
        } else {
            throw new Error(data.error || "Failed to submit feedback");
        }
    })
    .catch(error => {
        console.error("Error submitting feedback:", error);
        errorDiv.textContent = "Error: " + error.message;
        errorDiv.style.color = "#e74c3c";
        errorDiv.style.display = "block";
    })
    .finally(() => {
        // Re-enable submit button
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit Feedback";
    });
}

// =========================
// LOAD USER'S EXISTING FEEDBACK
// =========================

/**
 * Load and display overall service rating
 */
function loadAndDisplayOverallRating(serviceId) {
    fetch(`/api/feedback/rating/${serviceId}`)
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const { average_rating, total_feedbacks } = data;
            const container = document.getElementById("overall-rating-content");
            
            if (!container) {
                console.warn("Overall rating container not found");
                return;
            }
            
            let html = '';
            
            if (total_feedbacks > 0) {
                html = `
                    <div class="rating-badge">
                        <div class="rating-stars">${displayRatingStars(average_rating)}</div>
                        <div class="rating-stats">
                            <span class="rating-value">${average_rating.toFixed(1)}/5.0</span>
                            <span class="rating-count">(${total_feedbacks} ${total_feedbacks === 1 ? 'person rated' : 'people rated'})</span>
                        </div>
                    </div>
                `;
            } else {
                html = `
                    <div class="no-rating">
                        <p>No ratings yet. Be the first to rate this service!</p>
                    </div>
                `;
            }
            
            container.innerHTML = html;
        }
    })
    .catch(error => {
        console.error("Error fetching overall rating:", error);
        const container = document.getElementById("overall-rating-content");
        if (container) {
            container.innerHTML = '<p class="error-text">Unable to load rating</p>';
        }
    });
}

/**
 * Load user's existing feedback for a service
 */
function loadUserFeedback(serviceId) {
    fetch(`/api/feedback/user/${serviceId}`)
    .then(response => response.json())
    .then(data => {
        if (data.success && data.feedback) {
            const feedback = data.feedback;
            // Pre-fill the form with user's existing feedback
            setRating(feedback.rating);
            document.getElementById("feedback-comment").value = feedback.comment || "";
            document.getElementById("char-count").textContent = `${(feedback.comment || "").length}/500 characters`;
        }
    })
    .catch(error => {
        console.error("Error loading user feedback:", error);
    });
}

// =========================
// DISPLAY SERVICE RATINGS ON MAP
// =========================

/**
 * Get service rating and display on popup/marker
 */
function getServiceRating(serviceId, callback) {
    fetch(`/api/feedback/rating/${serviceId}`)
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            callback({
                average_rating: data.average_rating,
                total_feedbacks: data.total_feedbacks
            });
        }
    })
    .catch(error => {
        console.error("Error fetching service rating:", error);
    });
}

/**
 * Display rating stars in HTML (for use in popups/details)
 */
function displayRatingStars(rating) {
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 !== 0;
    let starsHTML = '';
    
    // Add full stars
    for (let i = 0; i < fullStars; i++) {
        starsHTML += '★';
    }
    
    // Add half star if needed
    if (hasHalfStar) {
        starsHTML += '½';
    }
    
    // Add empty stars
    const emptyStars = 5 - Math.ceil(rating);
    for (let i = 0; i < emptyStars; i++) {
        starsHTML += '☆';
    }
    
    return starsHTML;
}

/**
 * Create rating display HTML
 */
function createRatingDisplay(rating, totalFeedbacks) {
    return `
        <div class="service-rating-display">
            <div class="rating-stars">${displayRatingStars(rating)}</div>
            <span class="rating-value">${rating.toFixed(1)}/5.0</span>
            <span class="rating-count">(${totalFeedbacks} ${totalFeedbacks === 1 ? 'rating' : 'ratings'})</span>
        </div>
    `;
}

// =========================
// DISPLAY ALL FEEDBACKS (for service details)
// =========================

/**
 * Get and display all feedbacks for a service
 */
function displayServiceFeedbacks(serviceId, containerId = "feedbacks-container") {
    const container = document.getElementById(containerId);
    if (!container) {
        console.warn(`Container with id "${containerId}" not found`);
        return;
    }
    
    container.innerHTML = '<p>Loading feedbacks...</p>';
    
    fetch(`/api/feedback/service/${serviceId}?limit=10&offset=0`)
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const { average_rating, total_feedbacks, feedbacks } = data;
            
            let html = createRatingDisplay(average_rating, total_feedbacks);
            
            if (feedbacks.length > 0) {
                html += '<div class="feedbacks-list">';
                feedbacks.forEach(feedback => {
                    html += `
                        <div class="feedback-item">
                            <div class="feedback-header">
                                <strong>${feedback.user_name}</strong>
                                <span class="feedback-rating">${displayRatingStars(feedback.rating)}</span>
                            </div>
                            <div class="feedback-date">${new Date(feedback.created_at).toLocaleDateString()}</div>
                            ${feedback.comment ? `<div class="feedback-comment">${escapeHtml(feedback.comment)}</div>` : ''}
                        </div>
                    `;
                });
                html += '</div>';
            } else {
                html += '<p class="no-feedbacks">No feedbacks yet. Be the first to rate this service!</p>';
            }
            
            container.innerHTML = html;
        } else {
            container.innerHTML = '<p class="error">Failed to load feedbacks</p>';
        }
    })
    .catch(error => {
        console.error("Error fetching feedbacks:", error);
        container.innerHTML = '<p class="error">Error loading feedbacks</p>';
    });
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
