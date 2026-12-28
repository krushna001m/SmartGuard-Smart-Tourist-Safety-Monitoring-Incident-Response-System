from backend.models.db_schema import db
from datetime import datetime
from sqlalchemy import func


class ServiceFeedback(db.Model):
    """
    Model for storing user feedback/ratings on services.
    - Allows users to rate services from 1-5 stars
    - Stores optional comments
    - Enforces one feedback per user per service
    - Tracks creation timestamp
    """
    __tablename__ = "service_feedback"

    id = db.Column(db.Integer, primary_key=True)

    # Foreign Keys
    service_id = db.Column(
        db.Integer,
        db.ForeignKey("service.id"),
        nullable=False
    )
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    # Rating (1-5 stars)
    rating = db.Column(
        db.Integer,
        nullable=False,
        # SQLAlchemy doesn't enforce CHECK constraints directly
        # Validation should happen in the route
    )

    # Optional comment/review text
    comment = db.Column(db.Text, nullable=True)

    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Unique constraint: one feedback per user per service
    __table_args__ = (
        db.UniqueConstraint('service_id', 'user_id', name='unique_service_user_feedback'),
    )

    def __repr__(self):
        return f"<ServiceFeedback service_id={self.service_id} user_id={self.user_id} rating={self.rating}>"

    def to_dict(self):
        """Convert feedback to dictionary for JSON response"""
        return {
            "id": self.id,
            "service_id": self.service_id,
            "user_id": self.user_id,
            "rating": self.rating,
            "comment": self.comment,
            "created_at": (self.created_at.isoformat() + "Z") if self.created_at else None
        }


# ========================================
# HELPER FUNCTIONS
# ========================================

def get_service_average_rating(service_id):
    """
    Get average rating for a service
    Returns: dict with average_rating and total_feedbacks
    """
    result = db.session.query(
        func.avg(ServiceFeedback.rating).label('avg_rating'),
        func.count(ServiceFeedback.id).label('total_feedbacks')
    ).filter(ServiceFeedback.service_id == service_id).first()

    if result and result[1] > 0:  # total_feedbacks > 0
        return {
            "average_rating": round(float(result[0]), 2),
            "total_feedbacks": int(result[1])
        }
    else:
        return {
            "average_rating": 0.0,
            "total_feedbacks": 0
        }


def get_all_feedbacks_for_service(service_id, limit=10, offset=0):
    """
    Get all feedbacks for a service (paginated)
    Returns: list of feedback dictionaries with user info
    """
    from backend.models.db_schema import User
    
    feedbacks = db.session.query(ServiceFeedback, User).join(
        User, ServiceFeedback.user_id == User.id
    ).filter(
        ServiceFeedback.service_id == service_id
    ).order_by(
        ServiceFeedback.created_at.desc()
    ).limit(limit).offset(offset).all()

    result = []
    for feedback, user in feedbacks:
        feedback_dict = feedback.to_dict()
        feedback_dict["user_name"] = user.name
        result.append(feedback_dict)

    return result


def check_user_already_rated(service_id, user_id):
    """
    Check if user has already rated a service
    Returns: ServiceFeedback object if exists, None otherwise
    """
    return ServiceFeedback.query.filter_by(
        service_id=service_id,
        user_id=user_id
    ).first()


def add_or_update_feedback(service_id, user_id, rating, comment=None):
    """
    Add new feedback or update existing one
    Returns: dict with success status and feedback data
    """
    # Validate rating
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return {
            "success": False,
            "error": "Rating must be between 1 and 5"
        }

    try:
        existing_feedback = check_user_already_rated(service_id, user_id)

        if existing_feedback:
            # Update existing feedback
            existing_feedback.rating = rating
            existing_feedback.comment = comment
            db.session.commit()
            return {
                "success": True,
                "message": "Feedback updated successfully",
                "feedback": existing_feedback.to_dict()
            }
        else:
            # Create new feedback
            new_feedback = ServiceFeedback(
                service_id=service_id,
                user_id=user_id,
                rating=rating,
                comment=comment
            )
            db.session.add(new_feedback)
            db.session.commit()
            return {
                "success": True,
                "message": "Feedback added successfully",
                "feedback": new_feedback.to_dict()
            }

    except Exception as e:
        db.session.rollback()
        return {
            "success": False,
            "error": str(e)
        }


def get_user_feedback_for_service(service_id, user_id):
    """
    Get user's feedback for a specific service
    Returns: ServiceFeedback object or None
    """
    return ServiceFeedback.query.filter_by(
        service_id=service_id,
        user_id=user_id
    ).first()
