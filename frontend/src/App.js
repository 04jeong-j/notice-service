import React, { useState, useEffect } from 'react';
import Header from './components/common/Header';
import Footer from './components/common/Footer';
import NotificationSetup from './components/NotificationSetup';
import KeywordManager from './components/KeywordManager';
import HistoryDashboard from './components/HistoryDashboard';
import UserStatusPanel from './components/UserStatusPanel';
import TestNoticePanel from './components/TestNoticePanel';
import './styles/index.css';

function App() {
  const [userId, setUserId] = useState(null);
  const [activeTab, setActiveTab] = useState('setup');

  useEffect(() => {
    const storedUserId = localStorage.getItem('userId');
    if (storedUserId) {
      setUserId(parseInt(storedUserId));
    }
  }, []);

  const handleUserRegistered = (id) => {
    setUserId(id);
    localStorage.setItem('userId', id.toString());
    setActiveTab('keywords');
  };

  return (
    <div className="app">
      <Header />
      <main className="main-content">
        {!userId ? (
          <NotificationSetup onUserRegistered={handleUserRegistered} />
        ) : (
          <div className="tabs">
            <UserStatusPanel userId={userId} />
            <div className="tab-buttons">
              <button
                className={`tab-btn ${activeTab === 'keywords' ? 'active' : ''}`}
                onClick={() => setActiveTab('keywords')}
              >
                키워드 관리
              </button>
              <button
                className={`tab-btn ${activeTab === 'history' ? 'active' : ''}`}
                onClick={() => setActiveTab('history')}
              >
                알림 이력
              </button>
              <button
                className={`tab-btn ${activeTab === 'test' ? 'active' : ''}`}
                onClick={() => setActiveTab('test')}
              >
                테스트 공지
              </button>
            </div>

            <div className="tab-content">
              {activeTab === 'keywords' && <KeywordManager userId={userId} />}
              {activeTab === 'history' && <HistoryDashboard userId={userId} />}
              {activeTab === 'test' && <TestNoticePanel />}
            </div>
          </div>
        )}
      </main>
      <Footer />
    </div>
  );
}

export default App;
