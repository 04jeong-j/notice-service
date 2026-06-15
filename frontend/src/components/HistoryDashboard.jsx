import React, { useState, useEffect } from 'react';
import { historyAPI } from '../services/api';
import { STATUS_COLORS } from '../utils/constants';

const PAGE_SIZE = 20;

function HistoryDashboard({ userId }) {
  const [allHistories, setAllHistories] = useState([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchHistories();
  }, [userId]);

  const fetchHistories = async () => {
    setLoading(true);
    try {
      const response = await historyAPI.getHistories(userId);
      setAllHistories(response.data);
      setPage(1);
    } catch (err) {
      console.error('히스토리 로드 실패:', err);
    } finally {
      setLoading(false);
    }
  };

  const totalPages = Math.max(1, Math.ceil(allHistories.length / PAGE_SIZE));
  const histories = allHistories.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const getStatusBadge = (status) => {
    const color = STATUS_COLORS[status] || '#999';
    return (
      <span
        style={{
          backgroundColor: color,
          color: 'white',
          padding: '4px 8px',
          borderRadius: '4px',
          fontSize: '12px'
        }}
      >
        {status}
      </span>
    );
  };

  return (
    <div className="history-dashboard">
      <h2>📋 알림 발송 이력</h2>

      {loading && <p className="loading">로딩 중...</p>}

      {histories.length === 0 && !loading ? (
        <p className="empty-message">발송 이력이 없습니다.</p>
      ) : (
        <>
          <table className="history-table">
            <thead>
              <tr>
                <th>공지 제목</th>
                <th>매칭 키워드</th>
                <th>발송 일시</th>
                <th>상태</th>
              </tr>
            </thead>
            <tbody>
              {histories.map((history) => (
                <tr key={history.historyId}>
                  <td>
                    <a href={history.noticeUrl} target="_blank" rel="noopener noreferrer">
                      {history.noticeTitle}
                    </a>
                  </td>
                  <td>{history.matchedKeyword}</td>
                  <td>{new Date(history.sentAt).toLocaleString('ko-KR')}</td>
                  <td>{getStatusBadge(history.status)}</td>
                </tr>
              ))}
            </tbody>
          </table>

          {allHistories.length > PAGE_SIZE && (
            <div className="pagination">
              <button
                disabled={page === 1}
                onClick={() => setPage(page - 1)}
                className="btn-secondary"
              >
                ← 이전
              </button>
              <span className="page-info">
                {page} / {totalPages}
              </span>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage(page + 1)}
                className="btn-secondary"
              >
                다음 →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default HistoryDashboard;
