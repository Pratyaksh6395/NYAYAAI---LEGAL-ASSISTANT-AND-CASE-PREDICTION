import os
import dns.resolver
from pathlib import Path
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from config import Config
from models.db import DatabaseManager
from middleware.errors import register_error_handlers

# Configure DNS resolver for Windows / MongoDB SRV lookup
try:
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '8.8.4.4', '1.1.1.1']
except Exception:
    pass

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object(config_class)

    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Initialize Database Connection
    with app.app_context():
        DatabaseManager.initialize()

    # Register Error Handlers
    register_error_handlers(app)

    # Register Route Blueprints
    from routes.auth_routes import auth_bp
    from routes.complaint_routes import complaint_bp
    from routes.evidence_routes import evidence_bp
    from routes.assessment_routes import assessment_bp
    from routes.case_routes import case_bp
    from routes.hearing_routes import hearing_bp
    from routes.notification_routes import notification_bp
    from routes.ai_routes import ai_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(complaint_bp)
    app.register_blueprint(evidence_bp)
    app.register_blueprint(assessment_bp)
    app.register_blueprint(case_bp)
    app.register_blueprint(hearing_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(ai_bp)

    # Root and Static File Serving Routes
    templates_dir = Path(__file__).resolve().parent / 'templates'
    static_dir = Path(__file__).resolve().parent / 'static'

    @app.route('/')
    def index():
        return send_from_directory(templates_dir, 'index.html')

    @app.route('/index.html')
    def index_page():
        return send_from_directory(templates_dir, 'index.html')

    @app.route('/login.html')
    def login_page():
        return send_from_directory(templates_dir, 'login.html')

    @app.route('/judiciary.html')
    def judiciary_page():
        return send_from_directory(templates_dir, 'judiciary.html')

    @app.route('/dashboard.html')
    def dashboard_page():
        return send_from_directory(templates_dir, 'judiciary.html')

    @app.route('/style.css')
    def root_style():
        return send_from_directory(static_dir / 'css', 'style.css')

    @app.route('/script.js')
    def root_script():
        return send_from_directory(static_dir / 'js', 'script.js')

    @app.route('/logo.jpg')
    def root_logo():
        return send_from_directory(static_dir / 'assets', 'logo.jpg')

    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(static_dir / 'assets', 'logo.jpg', mimetype='image/jpeg')

    @app.route('/api/health')
    def health_check():
        return jsonify({
            "status": "healthy",
            "service": "NyayaAI Judicial & Evidence Assessment Platform",
            "version": "1.0.0",
            "fallback_mode": DatabaseManager.is_fallback()
        }), 200

    return app

if __name__ == '__main__':
    import sys
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    app = create_app()
    port = int(os.getenv('PORT', 5000))
    print(f"[NyayaAI] Starting NyayaAI Platform Backend on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
