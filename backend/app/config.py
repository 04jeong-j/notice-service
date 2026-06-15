import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://user:password@localhost:3306/notice_service'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')

    # 크롤러 설정
    CRAWLER_INTERVAL = int(os.getenv('CRAWLER_INTERVAL', 1800))  # 30분
    CRAWLER_TIMEOUT = int(os.getenv('CRAWLER_TIMEOUT', 10))

    # 알림 설정
    DISCORD_WEBHOOK_TIMEOUT = 5
    TELEGRAM_API_TIMEOUT = 5

    # 학교 웹사이트 설정
    UNIV_BASE_URL = os.getenv('UNIV_BASE_URL', 'https://www.syu.ac.kr')

    # IP 차단 시 Mock HTML 시뮬레이션 모드 (R-1 컨틴전시)
    SIMULATION_MODE = os.getenv('SIMULATION_MODE', 'false').lower() == 'true'
    MOCK_HTML_DIR = os.getenv('MOCK_HTML_DIR', os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 'mock_data'
    ))
