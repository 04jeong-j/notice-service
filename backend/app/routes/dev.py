import time
from flask import Blueprint, request, jsonify
from app.adapters.base_adapter import RawNoticeDto
from app.services.crawler_service import CrawlerService

bp = Blueprint('dev', __name__, url_prefix='/api/v1/dev')

@bp.route('/test-notices', methods=['POST'])
def create_test_notice():
    """개발용: 테스트 공지를 DB에 저장하고 즉시 매칭·알림 실행"""
    data = request.get_json() or {}
    title = (data.get('title') or '').strip()
    content = (data.get('content') or title).strip()
    board_code = (data.get('boardCode') or 'TEST').strip().upper()

    if not title:
        return jsonify({'error': 'title is required'}), 400

    native_id = data.get('nativeId') or f"test-{int(time.time() * 1000)}"
    url = data.get('url') or f"https://example.com/test/{native_id}"

    dto = RawNoticeDto(
        board_code=board_code,
        native_id=str(native_id),
        title=title,
        content=content,
        url=url
    )

    result = CrawlerService.ingest_notices([dto])
    notices = result['notices']

    if not notices:
        return jsonify({
            'error': 'Duplicate notice (board_code + native_id already exists)',
            'boardCode': board_code,
            'nativeId': str(native_id)
        }), 409

    notice = notices[0]
    return jsonify({
        'noticeId': notice.id,
        'boardCode': notice.board_code,
        'nativeId': notice.native_id,
        'title': notice.title,
        'matchedCount': result['matched_count'],
        'notified': result['matched_count'] > 0
    }), 201
