#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FC온라인 API 테스트 스크립트
"""

import sys
import os

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.fc_online_client import FConlineClient

def test_fc_online_api():
    """FC온라인 API 테스트"""
    
    # API 키 설정
    API_KEY = "test_f05d51b987ae066c9a5828db63392b6bb51f3661dbc7fbb6dced7b157e9108f3efe8d04e6d233bd35cf2fabdeb93fb0d"
    
    # 테스트용 사용자 정보
    TEST_OUID = "2687027e43222ef982f06b5ef06c6de3"
    
    print("🎮 FC온라인 API 테스트 시작")
    print("=" * 60)
    
    try:
        # 클라이언트 인스턴스 생성
        client = FConlineClient(API_KEY)
        
        # 1. 사용 가능한 매치 타입 출력
        print("📋 1. 사용 가능한 매치 타입:")
        match_types = client.list_available_match_types()
        for mt, desc in match_types.items():
            print(f"  {mt}: {desc}")
        
        print("\n" + "=" * 60)
        
        # 2. 감독모드 매치 통계 조회
        print("📊 2. 감독모드 매치 통계 조회:")
        statistics = client.get_user_match_statistics(TEST_OUID, "40", "10")
        if statistics:
            print(f"  - 총 경기 수: {statistics['totalMatches']}")
            print(f"  - 총 골: {statistics['totalGoals']}")
            print(f"  - 총 어시스트: {statistics['totalAssists']}")
            print(f"  - 평균 평점: {statistics['averageRating']}")
            print(f"  - 승률: {statistics['winRate']}%")
            print(f"  - 전적: {statistics['matchResults']['승']}승 {statistics['matchResults']['무']}무 {statistics['matchResults']['패']}패")
        
        print("\n" + "=" * 60)
        
        # 3. 감독모드 매치 요약 정보 조회
        print("🔍 3. 감독모드 매치 요약 정보 조회:")
        summaries = client.get_match_summaries_by_type(TEST_OUID, "40", "5")
        if summaries:
            print(f"  - 총 {len(summaries)}개 매치 정보 조회 성공")
            for i, summary in enumerate(summaries[:3], 1):  # 처음 3개만 출력
                print(f"    매치 {i}: {summary.get('matchDate', 'N/A')} - 선수 {len(summary.get('player', []))}명")
        else:
            print("  - 매치 정보가 없습니다.")
        
        print("\n" + "=" * 60)
        
        # 4. 무작위매치 매치 정보 조회
        print("🎲 4. 무작위매치 매치 정보 조회:")
        random_matches = client.get_matches_by_type(TEST_OUID, "50", "3")
        if random_matches:
            print(f"  - 총 {len(random_matches)}개 매치 정보 조회 성공")
            for i, match in enumerate(random_matches[:2], 1):  # 처음 2개만 출력
                print(f"    매치 {i}: {match.get('matchId', 'N/A')} - {match.get('matchDate', 'N/A')}")
        else:
            print("  - 매치 정보가 없습니다.")
        
        print("\n" + "=" * 60)
        
        # 5. JSON 파일로 내보내기 테스트
        print("💾 5. JSON 파일로 내보내기 테스트:")
        success = client.export_matches_to_json(TEST_OUID, "40", "5", "test_matches.json")
        if success:
            print("  - 파일 내보내기 성공")
        else:
            print("  - 파일 내보내기 실패")
        
        print("\n" + "=" * 60)
        print("✅ 모든 테스트 완료!")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_fc_online_api()
