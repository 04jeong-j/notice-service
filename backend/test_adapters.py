"""어댑터 테스트 스크립트"""

from app.adapters import NoticeAdapterFactory

def test_all_adapters():
    board_codes = [
        'ACADEMIC',      # 학사 공지
        'SCHOLARSHIP',   # 장학 공지
        'EVENT',         # 행사 공지
        'CAMPUS',        # 생활 공지
        'EMPLOYMENT',    # 취업/창업
        'EXTERNAL',      # 외부 공지
        'JOBOFFER',      # 추천 채용
        'RECRUITMENT',   # 채용 공고
    ]

    print("=" * 60)
    print("🔍 삼육대 게시판 어댑터 테스트")
    print("=" * 60)

    for code in board_codes:
        try:
            adapter = NoticeAdapterFactory.get_adapter(code)
            print(f"\n✅ {code}: {adapter.__class__.__name__}")
            print(f"   URL: {adapter.url}")
            print(f"   Board Code: {adapter.board_code}")

            # 공지사항 수집 테스트
            notices = adapter.fetch_latest_notices()
            print(f"   수집된 공지: {len(notices)}개")
            if notices:
                print(f"   첫 번째 공지: {notices[0].title[:50]}...")

        except Exception as e:
            print(f"❌ {code}: 에러 - {e}")

    print("\n" + "=" * 60)
    print("✨ 테스트 완료!")
    print("=" * 60)

if __name__ == '__main__':
    test_all_adapters()
