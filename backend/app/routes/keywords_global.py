from flask import Blueprint, jsonify
from app.services import KeywordService

bp = Blueprint('keywords_global', __name__, url_prefix='/api/v1/keywords')

@bp.route('/<int:keyword_id>', methods=['DELETE'])
def delete_keyword_global(keyword_id):
    """키워드 삭제 - OpenAPI 명세 경로 (FR-05)"""
    result = KeywordService.delete_keyword(keyword_id)
    if result['success']:
        return '', 204
    return jsonify({'error': result.get('error')}), 404
