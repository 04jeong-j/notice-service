from flask import Blueprint, request, jsonify
from app import db
from app.models import User

bp = Blueprint('users', __name__, url_prefix='/api/v1/users')

@bp.route('', methods=['POST'])
def create_user():
    """사용자 등록 (알림 수신처 설정)"""
    data = request.get_json()
    token = data.get('token')

    if not token:
        return jsonify({'error': 'token is required'}), 400

    try:
        user = User(token=token)
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """알림 수신처 연동 상태 조회"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(user.to_dict()), 200
