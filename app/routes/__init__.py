
from app.routes.health_routes import health_bp
from app.routes.student_routes import student_bp
from app.routes.department_routes import department_bp
from app.routes.course_routes import course_bp
from app.routes.docs_routes import docs_bp
from app.routes.semester_routes import semester_bp
from app.routes.enrollment_routes import enrollment_bp
from app.routes.attendance_routes import attendance_bp
from app.routes.result_routes import result_bp
from app.routes.analytics_routes import analytics_bp


def register_blueprints(app):
    app.register_blueprint(
        health_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        student_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        department_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        course_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        semester_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        enrollment_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        attendance_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        result_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        analytics_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(docs_bp)
