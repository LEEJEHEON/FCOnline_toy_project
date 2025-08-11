# FC온라인 매치 상세 정보 API
import requests
import json
from typing import Dict, Optional, List
from datetime import datetime

class MatchDetailAPI:
    """FC온라인 매치 상세 정보 조회 API 클래스"""
    
    def __init__(self, api_key: str):
        """
        초기화
        
        Args:
            api_key (str): NEXON Open API 키
        """
        self.api_key = api_key
        self.base_url = "https://open.api.nexon.com/fconline/v1/match-detail"
        self.headers = {
            "x-nxopen-api-key": api_key
        }
    
    def get_match_detail(self, match_id: str) -> Optional[Dict]:
        """
        특정 매치의 상세 정보를 가져옵니다.
        
        Args:
            match_id (str): 매치 ID
            
        Returns:
            Dict: 매치 상세 정보 또는 None
        """
        try:
            params = {"matchid": match_id}
            response = requests.get(self.base_url, headers=self.headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 매치 ID {match_id} 상세 정보 조회 성공")
                return data
            else:
                print(f"❌ API 호출 실패: {response.status_code}")
                print(f"응답 내용: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ 오류 발생: {str(e)}")
            return None
    
    def get_multiple_match_details(self, match_ids: List[str]) -> List[Dict]:
        """
        여러 매치의 상세 정보를 가져옵니다.
        
        Args:
            match_ids (List[str]): 매치 ID 목록
            
        Returns:
            List[Dict]: 매치 상세 정보 목록
        """
        match_details = []
        
        for i, match_id in enumerate(match_ids, 1):
            print(f"🔍 매치 {i}/{len(match_ids)} 조회 중... (ID: {match_id})")
            detail = self.get_match_detail(match_id)
            
            if detail:
                match_details.append(detail)
            else:
                print(f"⚠️ 매치 ID {match_id} 조회 실패")
        
        print(f"📊 총 {len(match_details)}개 매치 정보를 성공적으로 가져왔습니다.")
        return match_details
    
    def save_match_detail_to_file(self, match_id: str, output_file: str = None) -> bool:
        """
        매치 상세 정보를 파일로 저장합니다.
        
        Args:
            match_id (str): 매치 ID
            output_file (str): 출력 파일명 (기본값: match_{match_id}.json)
            
        Returns:
            bool: 저장 성공 여부
        """
        if not output_file:
            output_file = f"match_{match_id}.json"
        
        detail = self.get_match_detail(match_id)
        
        if detail:
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(detail, f, ensure_ascii=False, indent=4)
                print(f"💾 매치 정보가 '{output_file}' 파일로 저장되었습니다.")
                return True
            except Exception as e:
                print(f"❌ 파일 저장 실패: {str(e)}")
                return False
        else:
            print("❌ 저장할 매치 정보가 없습니다.")
            return False
    
    def extract_match_summary(self, match_detail: Dict, current_nickname: str = None) -> Dict:
        """
        매치 상세 정보에서 핵심 요약 정보를 추출합니다.
        
        Args:
            match_detail (Dict): 매치 상세 정보
            current_nickname (str): 현재 사용자 닉네임 (상대방 식별용)
            
        Returns:
            Dict: 매치 요약 정보
        """
        try:
            match_info_list = match_detail.get('matchInfo', [])
            if not match_info_list:
                return {}
            
            # 현재 사용자의 매치 정보 찾기
            current_match_info = None
            opponent_nickname = None
            
            for match_info in match_info_list:
                if match_info.get('nickname') == current_nickname:
                    current_match_info = match_info
                else:
                    opponent_nickname = match_info.get('nickname')
            
            # 현재 사용자 정보가 없으면 첫 번째 정보 사용
            if not current_match_info:
                current_match_info = match_info_list[0]
                opponent_nickname = match_info_list[1].get('nickname') if len(match_info_list) > 1 else None
            
            summary = {
                'matchId': match_detail.get('matchId'),
                'matchDate': current_match_info.get('matchDate'),
                'matchType': current_match_info.get('matchType'),
                'matchTypeName': self._get_match_type_name(str(current_match_info.get('matchType'))),
                'matchResult': current_match_info.get('matchDetail', {}).get('matchResult'),
                'opponentNickname': opponent_nickname,
                'score': current_match_info.get('shoot', {}).get('goalTotal'),
                'conceded': None,  # 상대방 득점은 나중에 계산
                'rating': current_match_info.get('matchDetail', {}).get('averageRating'),
                'possession': current_match_info.get('matchDetail', {}).get('possession'),
                'shootTotal': current_match_info.get('shoot', {}).get('shootTotal'),
                'effectiveShootTotal': current_match_info.get('shoot', {}).get('effectiveShootTotal'),
                'passTry': current_match_info.get('pass', {}).get('passTry'),
                'passSuccess': current_match_info.get('pass', {}).get('passSuccess'),
                'dribble': current_match_info.get('matchDetail', {}).get('dribble'),
                'foul': current_match_info.get('matchDetail', {}).get('foul'),
                'yellowCards': current_match_info.get('matchDetail', {}).get('yellowCards'),
                'redCards': current_match_info.get('matchDetail', {}).get('redCards'),
                'player': []
            }
            
            # 상대방 득점 계산
            if opponent_nickname and len(match_info_list) > 1:
                for match_info in match_info_list:
                    if match_info.get('nickname') == opponent_nickname:
                        summary['conceded'] = match_info.get('shoot', {}).get('goalTotal')
                        break
            
            # 선수 정보 추출
            players = current_match_info.get('player', [])
            for player in players:
                player_summary = {
                    'spId': player.get('spId'),
                    'spPosition': player.get('spPosition'),
                    'spGrade': player.get('spGrade'),
                    'status': player.get('status'),
                    'goal': player.get('status', {}).get('goal'),
                    'assist': player.get('status', {}).get('assist'),
                    'shoot': player.get('status', {}).get('shoot'),
                    'effectiveShoot': player.get('status', {}).get('effectiveShoot'),
                    'passTry': player.get('status', {}).get('passTry'),
                    'passSuccess': player.get('status', {}).get('passSuccess'),
                    'dribbleTry': player.get('status', {}).get('dribbleTry'),
                    'dribbleSuccess': player.get('status', {}).get('dribbleSuccess'),
                    'tackleTry': player.get('status', {}).get('tackleTry'),
                    'tackle': player.get('status', {}).get('tackle'),
                    'intercept': player.get('status', {}).get('intercept'),
                    'blockTry': player.get('status', {}).get('blockTry'),
                    'block': player.get('status', {}).get('block'),
                    'spRating': player.get('status', {}).get('spRating')
                }
                summary['player'].append(player_summary)
            
            return summary
            
        except Exception as e:
            print(f"❌ 매치 요약 정보 추출 실패: {str(e)}")
            return {}
    
    def _get_match_type_name(self, match_type: str) -> str:
        """
        매치 타입 코드를 한글 이름으로 변환합니다.
        
        Args:
            match_type (str): 매치 타입 코드
            
        Returns:
            str: 매치 타입 한글 이름
        """
        match_type_names = {
            "30": "공식경기",
            "40": "감독모드",
            "50": "무작위매치",
            "52": "친선경기",
            "60": "클럽대항전",
            "70": "리그친선",
            "80": "공식친선경기",
            "204": "볼타",
            "214": "볼타",
            "224": "볼타",
            "234": "볼타",
            "244": "볼타",
            "254": "볼타",
            "264": "볼타",
            "274": "볼타",
            "284": "볼타",
            "294": "볼타"
        }
        
        return match_type_names.get(str(match_type), "알 수 없는 타입")

# 테스트용 코드
if __name__ == "__main__":
    # API 키 설정
    API_KEY = "test_f05d51b987ae066c9a5828db63392b6bb51f3661dbc7fbb6dced7b157e9108f3efe8d04e6d233bd35cf2fabdeb93fb0d"
    
    # 테스트용 매치 ID
    TEST_MATCH_ID = "6898bcffbf17c04322d359cd"
    
    # API 인스턴스 생성
    match_detail_api = MatchDetailAPI(API_KEY)
    
    print("⚽ FC온라인 매치 상세 정보 API 테스트")
    print("=" * 50)
    
    # 단일 매치 상세 정보 조회
    print(f"🔍 매치 ID {TEST_MATCH_ID} 상세 정보 조회 중...")
    match_detail = match_detail_api.get_match_detail(TEST_MATCH_ID)
    
    if match_detail:
        print(f"✅ 매치 정보 조회 성공!")
        
        # 매치 요약 정보 추출
        summary = match_detail_api.extract_match_summary(match_detail)
        if summary:
            print(f"📊 매치 요약:")
            print(f"  - 매치 타입: {summary.get('matchTypeName', 'N/A')}")
            print(f"  - 매치 시간: {summary.get('matchTime', 'N/A')}")
            print(f"  - 선수 수: {len(summary.get('player', []))}")
            print(f"  - 평균 평점: {summary.get('averageRating', 'N/A')}")
        
        # 파일로 저장
        match_detail_api.save_match_detail_to_file(TEST_MATCH_ID, "match_detail.json")
    
    print("✅ 테스트 완료!")
