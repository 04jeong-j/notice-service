from flask import Blueprint, jsonify

bp = Blueprint('health', __name__, url_prefix='/api/v1')

@bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Notice Push Service',
        'version': '1.0.0'
    }), 200
