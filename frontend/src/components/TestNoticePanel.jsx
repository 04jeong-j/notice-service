import React, { useState } from 'react';
import { devAPI } from '../services/api';

function TestNoticePanel() {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    setLoading(true);
    setError('');
    setMessage('');

    try {
      const response = await devAPI.createTestNotice(title.trim(), content.trim());
      setMessage(
        `테스트 공지 발행 완료 (매칭 ${response.data.matchedCount}건, 알림 ${response.data.notified ? '발송' : '없음'})`
      );
      setTitle('');
      setContent('');
    } catch (err) {
      setError(err.response?.data?.error || '테스트 공지 발행 실패');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="test-notice-panel">
      <h3>테스트 공지 발행 (개발용)</h3>
      <p className="hint">
        등록한 키워드가 제목/본문에 포함되면 Discord/Telegram 알림이 즉시 발송됩니다.
      </p>
      <form onSubmit={handleSubmit} className="test-notice-form">
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="공지 제목 (예: [테스트] 장학금 신청 안내)"
          maxLength="255"
        />
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="공지 본문 (비우면 제목으로 매칭)"
          rows={3}
        />
        <button type="submit" disabled={loading} className="btn-secondary">
          {loading ? '발행 중...' : '테스트 공지 발행'}
        </button>
      </form>
      {message && <div className="success-message">{message}</div>}
      {error && <div className="error-message">{error}</div>}
    </div>
  );
}

export default TestNoticePanel;
