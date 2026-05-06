from flask import Flask, render_template, jsonify, request, redirect, url_for
from api.db_service import DBService
from api.config_manager import ConfigManager
from api.ai_tuner import AITuningService

app = Flask(__name__)
ai_tuner = AITuningService(provider="mock")
db_service = DBService()
config_mgr = ConfigManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ai-tuning')
def ai_tuning_page():
    return render_template('ai_tuning.html')

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    success = False
    if request.method == 'POST':
        new_config = {
            'host': request.form.get('host'),
            'port': request.form.get('port'),
            'service_name': request.form.get('service_name'),
            'user': request.form.get('user'),
            'password': request.form.get('password')
        }
        config_mgr.save_db_config(new_config)
        success = True
    
    config = config_mgr.get_db_config()
    return render_template('settings.html', config=config, success=success)

@app.route('/api/dashboard')
def dashboard_api():
    return jsonify(db_service.get_dashboard_summary())

@app.route('/api/drcp')
def drcp_api():
    return jsonify(db_service.get_drcp_status())

@app.route('/api/sql')
def sql_api():
    return jsonify(db_service.get_top_sql())

@app.route('/api/locks')
def locks_api():
    return jsonify(db_service.get_blocking_sessions())

@app.route('/api/needs_tuning')
def needs_tuning_api():
    return jsonify(db_service.get_needs_tuning_queries())

@app.route('/api/ai_tune/<sql_id>')
def do_ai_tune(sql_id):
    # 실제로는 sql_text를 DB에서 조회하거나 파라미터로 받아서 넘김
    suggestions = ai_tuner.get_tuning_suggestions(sql_id, "mock sql text")
    return jsonify(suggestions)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
