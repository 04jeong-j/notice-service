import React, { useState } from 'react';
import { userAPI } from '../services/api';

function NotificationSetup({ onUserRegistered }) {
  const [platform, setPlatform] = useState('discord');
  const [token, setToken] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await userAPI.register(token);
      onUserRegistered(response.data.userId);
    } catch (err) {
      setError(err.response?.data?.error || '등록 실패. 다시 시도하세요.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="setup-container">
      <h1>🔔 알림 수신처 설정</h1>
      <form onSubmit={handleSubmit} className="setup-form">
        <div className="form-group">
          <label>알림 플랫폼 선택</label>
          <select value={platform} onChange={(e) => setPlatform(e.target.value)}>
            <option value="discord">Discord 웹훅</option>
            <option value="telegram">Telegram 채널</option>
          </select>
        </div>

        <div className="form-group">
          <label>
            {platform === 'discord' ? 'Discord 웹훅 URL' : 'Telegram 채널 ID'}
          </label>
          <input
            type="text"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder={
              platform === 'discord'
                ? 'https://discord.com/api/webhooks/...'
                : 'Channel ID 입력'
            }
            required
          />
        </div>

        {error && <div className="error-message">{error}</div>}

        <button type="submit" disabled={loading} className="btn-primary">
          {loading ? '등록 중...' : '등록하기'}
        </button>
      </form>
    </div>
  );
}

export default NotificationSetup;
