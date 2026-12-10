
from flask import Blueprint

from app.services.analytics_service import AnalyticsService
from app.utils.responses import success_response


analytics_bp = Blueprint("analytics", __name__)


# ---------------------------------------------------------
# GET /api/v1/analytics/overview
# ---------------------------------------------------------

@analytics_bp.route("/analytics/overview", methods=["GET"])
def get_analytics_overview():
    """Retrieve overall college analytics."""

    overview = AnalyticsService.get_overview()

    return success_response(
        data=overview,
        message="Analytics overview retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/analytics/students/<student_id>/performance
# ---------------------------------------------------------

@analytics_bp.route(
    "/analytics/students/<int:student_id>/performance",
    methods=["GET"],
)
def get_student_performance(student_id):
    """Retrieve academic performance analytics for a student."""

    performance = AnalyticsService.get_student_performance(
        student_id
    )

    return success_response(
        data=performance,
        message="Student performance analytics retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/analytics/courses/<course_id>/performance
# ---------------------------------------------------------

@analytics_bp.route(
    "/analytics/courses/<int:course_id>/performance",
    methods=["GET"],
)
def get_course_performance(course_id):
    """Retrieve academic performance analytics for a course."""

    performance = AnalyticsService.get_course_performance(
        course_id
    )

    return success_response(
        data=performance,
        message="Course performance analytics retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/analytics/semesters/<semester_id>/performance
# ---------------------------------------------------------

@analytics_bp.route(
    "/analytics/semesters/<int:semester_id>/performance",
    methods=["GET"],
)
def get_semester_performance(semester_id):
    """Retrieve academic performance analytics for a semester."""

    performance = AnalyticsService.get_semester_performance(
        semester_id
    )

    return success_response(
        data=performance,
        message="Semester performance analytics retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/analytics/students/<student_id>/attendance
# ---------------------------------------------------------

@analytics_bp.route(
    "/analytics/students/<int:student_id>/attendance",
    methods=["GET"],
)
def get_student_attendance(student_id):
    """Retrieve attendance analytics for a student."""

    attendance = AnalyticsService.get_student_attendance(
        student_id
    )

    return success_response(
        data=attendance,
        message="Student attendance analytics retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/analytics/courses/<course_id>/attendance
# ---------------------------------------------------------

@analytics_bp.route(
    "/analytics/courses/<int:course_id>/attendance",
    methods=["GET"],
)
def get_course_attendance(course_id):
    """Retrieve attendance analytics for a course."""

    attendance = AnalyticsService.get_course_attendance(
        course_id
    )

    return success_response(
        data=attendance,
        message="Course attendance analytics retrieved successfully.",
    )
