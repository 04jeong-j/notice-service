from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List
import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
import time
import random

@dataclass
class RawNoticeDto:
    board_code: str
    native_id: str
    title: str
    content: str
    url: str

class NoticeAdapter(ABC):
    def __init__(self):
        self.board_code = None
        self.url = None
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    @abstractmethod
    def fetch_latest_notices(self) -> List[RawNoticeDto]:
        """게시판에서 최신 공지사항을 파싱하여 반환"""
        pass

    def _fetch_page(self, url=None) -> BeautifulSoup:
        """페이지 HTML 가져오기 (시뮬레이션 모드 지원)"""
        from app.config import Config

        if Config.SIMULATION_MODE:
            return self._load_mock_html()

        try:
            self._random_delay()
            from app.config import Config
            timeout = Config.CRAWLER_TIMEOUT
            response = requests.get(url or self.url, headers=self.headers, timeout=timeout)
            response.encoding = 'utf-8'
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"Error fetching {url or self.url}: {e}")
            return None

    def _load_mock_html(self, force=False) -> BeautifulSoup:
        """R-1 컨틴전시: Mock HTML 파일로 크롤링 시뮬레이션"""
        from app.config import Config

        board_file = os.path.join(
            Config.MOCK_HTML_DIR,
            f'{self.board_code.lower()}.html' if self.board_code else 'default.html'
        )
        fallback = os.path.join(Config.MOCK_HTML_DIR, 'default.html')

        for path in [board_file, fallback]:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    print(f"[SIMULATION] Loading mock HTML: {path}")
                    return BeautifulSoup(f.read(), 'html.parser')

        if force:
            print("[SIMULATION] No mock HTML found")
        return None

    def _parse_table_rows(self, soup: BeautifulSoup) -> List[dict]:
        """공지 목록 파싱 (삼육대 itembx 우선, 구형 테이블 fallback)"""
        itembx_notices = self._parse_syu_itembx(soup)
        if itembx_notices:
            return itembx_notices
        return self._parse_legacy_table_rows(soup)

    def _parse_syu_itembx(self, soup: BeautifulSoup, limit: int = 10) -> List[dict]:
        """삼육대 syu.ac.kr 게시판 목록 (a.itembx) 파싱"""
        notices = []
        seen_ids = set()

        for item in soup.select('a.itembx')[:limit]:
            try:
                href = self._normalize_url(item.get('href', ''))
                if not href:
                    continue

                native_id = self._extract_native_id_from_url(href)
                if not native_id or native_id in seen_ids:
                    continue
                seen_ids.add(native_id)

                title = self._extract_itembx_title(item)
                if not title:
                    continue

                content = self._fetch_detail_content(href, title)
                notices.append({
                    'native_id': native_id[:50],
                    'title': title[:255],
                    'url': href,
                    'content': content
                })
            except Exception as e:
                print(f"Error parsing itembx: {e}")
                continue

        return notices

    def _extract_itembx_title(self, item) -> str:
        cate = item.select_one('.md_cate')
        tit = item.select_one('.tit')
        h3 = item.find('h3')

        parts = []
        if cate:
            parts.append(cate.get_text(strip=True))
        if tit:
            parts.append(tit.get_text(strip=True))
        elif h3:
            parts.append(h3.get_text(strip=True))

        title = ' '.join(parts).strip()
        return re.sub(r'\s+', ' ', title) if title else item.get_text(strip=True)

    def _normalize_url(self, href: str) -> str:
        href = (href or '').strip()
        if not href:
            return ''
        if href.startswith('/'):
            return urljoin('https://www.syu.ac.kr', href)
        if not href.startswith('http'):
            return urljoin('https://www.syu.ac.kr/blog/', href)
        return href.split('?')[0].split('#')[0]

    def _extract_native_id_from_url(self, url: str) -> str:
        path = urlparse(url).path.rstrip('/')
        if not path:
            return ''
        slug = unquote(path.split('/')[-1])
        return slug or path.split('/')[-1]

    def _parse_legacy_table_rows(self, soup: BeautifulSoup) -> List[dict]:
        """구형 테이블 형식 공지사항 파싱 (Mock HTML / 구 게시판)"""
        notices = []
        try:
            table = soup.find('table', {'class': ['board-table', 'list', 'type1']})
            if not table:
                table = soup.find('table')

            if table:
                rows = table.find_all('tr')[1:]
                for row in rows[:10]:
                    try:
                        cells = row.find_all('td')
                        if len(cells) < 2:
                            continue

                        title_cell = cells[1].find('a')
                        if title_cell:
                            title = title_cell.get_text(strip=True)
                            href = self._normalize_url(title_cell.get('href', ''))

                            native_id = cells[0].get_text(strip=True) or self._extract_native_id_from_url(href)
                            if not native_id:
                                native_id = str(len(notices))

                            content = self._fetch_detail_content(href, title)

                            notices.append({
                                'native_id': native_id[:50],
                                'title': title[:255],
                                'url': href,
                                'content': content
                            })
                    except Exception as e:
                        print(f"Error parsing row: {e}")
                        continue
        except Exception as e:
            print(f"Error parsing table: {e}")

        return notices

    def _fetch_detail_content(self, url: str, title: str) -> str:
        """공지 상세 페이지에서 본문 추출 (FR-06 본문 매칭)"""
        from app.config import Config

        if Config.SIMULATION_MODE:
            detail_path = os.path.join(Config.MOCK_HTML_DIR, 'detail.html')
            if os.path.exists(detail_path):
                with open(detail_path, 'r', encoding='utf-8') as f:
                    soup = BeautifulSoup(f.read(), 'html.parser')
                    content = self._extract_content_from_soup(soup)
                    if content:
                        return content

        soup = self._fetch_page(url)
        if not soup:
            return title

        content = self._extract_content_from_soup(soup)
        return content if content else title

    def _extract_content_from_soup(self, soup: BeautifulSoup) -> str:
        """상세 페이지 본문 영역 파싱"""
        entry = soup.select_one('.entry-content, .elementor-widget-theme-post-content')
        if entry:
            text = entry.get_text(separator=' ', strip=True)
            if len(text) > 20:
                return text[:5000]

        content_selectors = [
            {'name': 'div', 'class_': ['board-content', 'view-content', 'entry-content', 'post-content']},
            {'name': 'article', 'class_': None},
            {'name': 'div', 'class_': ['content', 'article']},
        ]

        for selector in content_selectors:
            tag = selector['name']
            classes = selector['class_']
            if classes:
                elem = soup.find(tag, class_=classes)
            else:
                elem = soup.find(tag)

            if elem:
                text = elem.get_text(separator=' ', strip=True)
                if len(text) > 20:
                    return text[:5000]

        main = soup.find(id=['content', 'article', 'board-view'])
        if main:
            text = main.get_text(separator=' ', strip=True)
            if text:
                return text[:5000]

        return ''

    def _random_delay(self):
        """서버 부하 방지용 무작위 지연 (1~3초)"""
        time.sleep(random.uniform(1, 3))
