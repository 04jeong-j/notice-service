import React, { useState, useEffect } from 'react';
import { userAPI } from '../services/api';

function UserStatusPanel({ userId }) {
  const [userInfo, setUserInfo] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await userAPI.getUser(userId);
        setUserInfo(response.data);
      } catch (err) {
        setError('연동 정보를 불러올 수 없습니다.');
      }
    };
    fetchUser();
  }, [userId]);

  if (error) {
    return <div className="user-status error-message">{error}</div>;
  }

  if (!userInfo) {
    return <div className="user-status loading">연동 정보 로딩 중...</div>;
  }

  const maskedToken = userInfo.token.length > 40
    ? `${userInfo.token.slice(0, 30)}...`
    : userInfo.token;

  return (
    <div className="user-status">
      <h3>📡 알림 수신처 연동 상태</h3>
      <p><strong>수신처:</strong> {maskedToken}</p>
      <p><strong>등록 일시:</strong> {new Date(userInfo.createdAt).toLocaleString('ko-KR')}</p>
      <p className="status-badge success">연동됨</p>
    </div>
  );
}

export default UserStatusPanel;
