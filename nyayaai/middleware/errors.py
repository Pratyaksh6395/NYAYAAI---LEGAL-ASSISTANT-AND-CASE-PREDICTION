from flask import jsonify

def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"success": False, "message": getattr(e, 'description', "Bad Request")}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"success": False, "message": getattr(e, 'description', "Unauthorized")}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"success": False, "message": getattr(e, 'description', "Forbidden Access")}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": getattr(e, 'description', "Resource Not Found")}), 404

    @app.errorhandler(413)
    def request_entity_too_large(e):
        return jsonify({"success": False, "message": "File exceeds maximum permitted size (100MB)."}), 413

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({"success": False, "message": "Internal server error occurred."}), 500
