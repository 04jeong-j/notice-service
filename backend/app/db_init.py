from urllib.parse import urlparse

import pymysql


def _parse_mysql_url(database_url: str) -> dict:
    """mysql+pymysql://user:pass@host:port/dbname 파싱"""
    url = database_url.replace('mysql+pymysql://', 'mysql://')
    parsed = urlparse(url)
    return {
        'host': parsed.hostname or 'localhost',
        'port': parsed.port or 3306,
        'user': parsed.username or 'root',
        'password': parsed.password or '',
        'database': (parsed.path or '/').lstrip('/'),
    }


def ensure_database_exists(database_url: str) -> None:
    """MariaDB/MySQL에 데이터베이스가 없으면 생성 (에러 1049 방지)"""
    if not database_url.startswith('mysql'):
        return

    cfg = _parse_mysql_url(database_url)
    db_name = cfg['database']
    if not db_name:
        return

    conn = pymysql.connect(
        host=cfg['host'],
        port=cfg['port'],
        user=cfg['user'],
        password=cfg['password'],
        charset='utf8mb4',
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
    finally:
        conn.close()
