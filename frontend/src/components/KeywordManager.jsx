import React, { useState, useEffect } from 'react';
import { keywordAPI } from '../services/api';

function KeywordManager({ userId }) {
  const [keywords, setKeywords] = useState([]);
  const [newKeyword, setNewKeyword] = useState('');
  const [editingId, setEditingId] = useState(null);
  const [editText, setEditText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchKeywords();
  }, [userId]);

  const fetchKeywords = async () => {
    try {
      const response = await keywordAPI.getKeywords(userId);
      setKeywords(response.data);
    } catch (err) {
      setError('키워드 목록 로드 실패');
    }
  };

  const handleAddKeyword = async (e) => {
    e.preventDefault();
    if (!newKeyword.trim()) return;

    setLoading(true);
    setError('');
    try {
      await keywordAPI.addKeyword(userId, newKeyword.trim());
      setNewKeyword('');
      await fetchKeywords();
    } catch (err) {
      setError(err.response?.data?.error || '키워드 추가 실패');
    } finally {
      setLoading(false);
    }
  };

  const handleStartEdit = (kw) => {
    setEditingId(kw.keywordId);
    setEditText(kw.keywordText);
    setError('');
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setEditText('');
  };

  const handleUpdateKeyword = async (keywordId) => {
    if (!editText.trim()) return;

    setLoading(true);
    setError('');
    try {
      await keywordAPI.updateKeyword(userId, keywordId, editText.trim());
      setEditingId(null);
      setEditText('');
      await fetchKeywords();
    } catch (err) {
      setError(err.response?.data?.error || '키워드 수정 실패');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteKeyword = async (keywordId) => {
    if (window.confirm('정말 삭제하시겠습니까?')) {
      try {
        await keywordAPI.deleteKeyword(keywordId);
        await fetchKeywords();
      } catch (err) {
        setError('키워드 삭제 실패');
      }
    }
  };

  return (
    <div className="keyword-manager">
      <h2>🔍 관심 키워드 관리</h2>

      <form onSubmit={handleAddKeyword} className="keyword-form">
        <input
          type="text"
          value={newKeyword}
          onChange={(e) => setNewKeyword(e.target.value)}
          placeholder="키워드 입력 (최대 100자)"
          maxLength="100"
        />
        <button type="submit" disabled={loading} className="btn-primary">
          {loading ? '추가 중...' : '등록'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      <div className="keywords-list">
        {keywords.length === 0 ? (
          <p className="empty-message">등록된 키워드가 없습니다.</p>
        ) : (
          keywords.map((kw) => (
            <div key={kw.keywordId} className="keyword-tag">
              {editingId === kw.keywordId ? (
                <>
                  <input
                    type="text"
                    value={editText}
                    onChange={(e) => setEditText(e.target.value)}
                    maxLength="100"
                    className="keyword-edit-input"
                  />
                  <button
                    onClick={() => handleUpdateKeyword(kw.keywordId)}
                    className="btn-primary btn-small"
                    disabled={loading}
                  >
                    저장
                  </button>
                  <button onClick={handleCancelEdit} className="btn-secondary btn-small">
                    취소
                  </button>
                </>
              ) : (
                <>
                  <span>{kw.keywordText}</span>
                  <button
                    onClick={() => handleStartEdit(kw)}
                    className="btn-edit"
                    title="수정"
                  >
                    ✎
                  </button>
                  <button
                    onClick={() => handleDeleteKeyword(kw.keywordId)}
                    className="btn-delete"
                    title="삭제"
                  >
                    ✕
                  </button>
                </>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default KeywordManager;
