from flask import Blueprint, jsonify
from app.models import NotificationHistory

bp = Blueprint('histories', __name__, url_prefix='/api/v1/users/<int:user_id>/histories')

def _to_openapi_item(history: NotificationHistory) -> dict:
    """OpenAPI 3.0 명세 응답 형식"""
    return {
        'historyId': history.id,
        'noticeTitle': history.notice.title if history.notice else '',
        'noticeUrl': history.notice.url if history.notice else '',
        'matchedKeyword': history.keyword.keyword_text if history.keyword else '',
        'status': history.status,
        'sentAt': history.sent_at.isoformat()
    }

@bp.route('', methods=['GET'])
def get_notification_histories(user_id):
    """유저별 알림 발송 이력 조회 (OpenAPI: array 응답)"""
    try:
        histories = NotificationHistory.query.filter_by(
            user_id=user_id
        ).order_by(
            NotificationHistory.sent_at.desc()
        ).limit(100).all()

        return jsonify([_to_openapi_item(h) for h in histories]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
