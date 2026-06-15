from flask import Blueprint, request, jsonify
from app.services import KeywordService

bp = Blueprint('keywords', __name__, url_prefix='/api/v1/users/<int:user_id>/keywords')

@bp.route('', methods=['GET'])
def get_keywords(user_id):
    """사용자 키워드 목록 조회 (FR-08)"""
    keywords = KeywordService.get_user_keywords(user_id)
    return jsonify(keywords), 200

@bp.route('', methods=['POST'])
def add_keyword(user_id):
    """키워드 등록 (FR-03)"""
    data = request.get_json()
    keyword_text = data.get('keywordText')

    if not keyword_text:
        return jsonify({'error': 'keywordText is required'}), 400

    result = KeywordService.add_keyword(user_id, keyword_text)
    if result['success']:
        return jsonify(result['keyword']), 201
    else:
        return jsonify({'error': result.get('error')}), 409

@bp.route('/<int:keyword_id>', methods=['PUT'])
def update_keyword(user_id, keyword_id):
    """키워드 수정 (FR-04)"""
    data = request.get_json()
    new_text = data.get('keywordText')

    if not new_text:
        return jsonify({'error': 'keywordText is required'}), 400

    result = KeywordService.update_keyword(keyword_id, new_text)
    if result['success']:
        return jsonify(result['keyword']), 200
    else:
        return jsonify({'error': result.get('error')}), 404

@bp.route('/<int:keyword_id>', methods=['DELETE'])
def delete_keyword(user_id, keyword_id):
    """키워드 삭제 (FR-05)"""
    result = KeywordService.delete_keyword(keyword_id)
    if result['success']:
        return '', 204
    else:
        return jsonify({'error': result.get('error')}), 404
