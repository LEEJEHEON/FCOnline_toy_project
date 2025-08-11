# FC온라인 통합 클라이언트
import json
from typing import List, Dict, Optional
from datetime import datetime

from .match_history_api import MatchHistoryAPI
from .match_detail_api import MatchDetailAPI

class FConlineClient:
    """FC온라인 API 통합 클라이언트"""
    
    def __init__(self, api_key: str):
        """
        초기화
        
        Args:
            api_key (str): NEXON Open API 키
        """
        self.api_key = api_key
        self.match_history_api = MatchHistoryAPI(api_key)
        self.match_detail_api = MatchDetailAPI(api_key)
    
    def get_matches_by_type(self, ouid: str, matchtype: str, limit: str = "10") -> List[Dict]:
        """
        특정 매치 타입의 매치 목록과 상세 정보를 가져옵니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입
            limit (str): 가져올 매치 수
            
        Returns:
            List[Dict]: 매치 상세 정보 목록
        """
        print(f"🎯 {self.match_history_api.get_match_type_info(matchtype)} 매치 조회 시작...")
        
        # 1단계: 매치 ID 목록 가져오기
        match_ids = self.match_history_api.get_match_ids(ouid, matchtype, "0", limit)
        
        if not match_ids:
            print("❌ 매치 ID를 가져올 수 없습니다.")
            return []
        
        # 2단계: 각 매치의 상세 정보 가져오기
        print(f"🔍 {len(match_ids)}개 매치의 상세 정보를 가져오는 중...")
        match_details = self.match_detail_api.get_multiple_match_details(match_ids)

        return match_details
    
    def get_match_summaries_by_type(self, ouid: str, matchtype: str, limit: str = "10", current_nickname: str = None) -> List[Dict]:
        """
        특정 매치 타입의 매치 요약 정보를 가져옵니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입
            limit (str): 가져올 매치 수
            current_nickname (str): 현재 사용자 닉네임 (상대방 식별용)
            
        Returns:
            List[Dict]: 매치 요약 정보 목록
        """
        match_details = self.get_matches_by_type(ouid, matchtype, limit)
        
        summaries = []
        for match_detail in match_details:
            summary = self.match_detail_api.extract_match_summary(match_detail, current_nickname)
            if summary:
                summaries.append(summary)
        
        return summaries
    
    def get_user_match_statistics(self, ouid: str, matchtype: str = "40", limit: str = "100") -> Dict:
        """
        사용자의 특정 매치 타입에 대한 통계 정보를 계산합니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입
            limit (str): 분석할 매치 수
            
        Returns:
            Dict: 통계 정보
        """
        print(f"📊 {self.match_history_api.get_match_type_info(matchtype)} 통계 분석 시작...")
        
        summaries = self.get_match_summaries_by_type(ouid, matchtype, limit)
        
        if not summaries:
            return {}
        
        # 통계 계산
        total_matches = len(summaries)
        total_goals = 0
        total_assists = 0
        total_rating = 0
        match_results = {"승": 0, "무": 0, "패": 0}
        
        for summary in summaries:
            # 선수별 통계 집계
            for player in summary.get('player', []):
                total_goals += player.get('goal', 0)
                total_assists += player.get('assist', 0)
                total_rating += player.get('rating', 0)
            
            # 매치 결과 집계 (첫 번째 선수 정보에서 가져옴)
            if summary.get('player'):
                first_player = summary['player'][0]
                if 'matchResult' in first_player:
                    result = first_player['matchResult']
                    if result in match_results:
                        match_results[result] += 1
        
        # 평균 계산
        avg_rating = total_rating / total_matches if total_matches > 0 else 0
        
        statistics = {
            'matchType': matchtype,
            'matchTypeName': self.match_history_api.get_match_type_info(matchtype),
            'totalMatches': total_matches,
            'totalGoals': total_goals,
            'totalAssists': total_assists,
            'averageRating': round(avg_rating, 2),
            'matchResults': match_results,
            'winRate': round((match_results["승"] / total_matches) * 100, 1) if total_matches > 0 else 0
        }
        
        print(f"✅ 통계 분석 완료: {total_matches}경기")
        return statistics
    
    def export_matches_to_json(self, ouid: str, matchtype: str, limit: str = "10", filename: str = None) -> bool:
        """
        특정 매치 타입의 매치 정보를 JSON 파일로 내보냅니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입
            limit (str): 가져올 매치 수
            filename (str): 출력 파일명
            
        Returns:
            bool: 내보내기 성공 여부
        """
        if not filename:
            match_type_name = self.match_history_api.get_match_type_info(matchtype)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"matches_{match_type_name}_{timestamp}.json"
        
        match_details = self.get_matches_by_type(ouid, matchtype, limit)
        
        if match_details:
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    json.dump(match_details, f, ensure_ascii=False, indent=4)
                print(f"💾 매치 정보가 '{filename}' 파일로 저장되었습니다.")
                return True
            except Exception as e:
                print(f"❌ 파일 저장 실패: {str(e)}")
                return False
        else:
            print("❌ 저장할 매치 정보가 없습니다.")
            return False
    
    def list_available_match_types(self) -> Dict[str, str]:
        """
        사용 가능한 모든 매치 타입을 반환합니다.
        
        Returns:
            Dict[str, str]: 매치 타입과 설명
        """
        return self.match_history_api.list_match_types()

# 테스트용 코드
if __name__ == "__main__":
    # API 키 설정
    API_KEY = "test_f05d51b987ae066c9a5828db63392b6bb51f3661dbc7fbb6dced7b157e9108f3efe8d04e6d233bd35cf2fabdeb93fb0d"
    
    # 테스트용 사용자 정보
    TEST_OUID = "2687027e43222ef982f06b5ef06c6de3"
    
    # 클라이언트 인스턴스 생성
    client = FConlineClient(API_KEY)
    
    print("🎮 FC온라인 통합 클라이언트 테스트")
    print("=" * 50)
    
    # 사용 가능한 매치 타입 출력
    print("📋 사용 가능한 매치 타입:")
    for mt, desc in client.list_available_match_types().items():
        print(f"  {mt}: {desc}")
    
    print("\n" + "=" * 50)
    
    # 감독모드 매치 조회
    print("🔍 감독모드 매치 조회 및 통계 분석...")
    statistics = client.get_user_match_statistics(TEST_OUID, "40", "10")
    
    if statistics:
        print(f"📊 통계 결과:")
        print(f"  - 총 경기 수: {statistics['totalMatches']}")
        print(f"  - 총 골: {statistics['totalGoals']}")
        print(f"  - 총 어시스트: {statistics['totalAssists']}")
        print(f"  - 평균 평점: {statistics['averageRating']}")
        print(f"  - 승률: {statistics['winRate']}%")
        print(f"  - 전적: {statistics['matchResults']['승']}승 {statistics['matchResults']['무']}무 {statistics['matchResults']['패']}패")
    
    print("\n" + "=" * 50)
    print("✅ 테스트 완료!")
