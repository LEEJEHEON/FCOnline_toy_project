import requests
import json
import os
from typing import Dict, Optional, List
from config.config import Config

class NexonFCClient:
    """Nexon FC Online API 클라이언트"""
    
    def __init__(self):
        self.base_url = Config.NEXON_BASE_URL
        self.headers = Config.API_HEADERS
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """API 요청을 수행하는 공통 메서드"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API 요청 실패: {e}")
            return {"error": str(e)}
    
    def get_match_types(self) -> List[Dict]:
        """매치 종류 데이터 로드"""
        try:
            # 프로젝트 루트 기준으로 상대 경로 설정
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            match_types_file = os.path.join(project_root, 'data', 'raw', 'kind_of_match.json')
            
            with open(match_types_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"매치 종류 데이터 로드 실패: {e}")
            return []
    
    def get_ouid_by_nickname(self, nickname: str) -> Dict:
        """닉네임으로 OUID 조회"""
        endpoint = "/id"
        params = {"nickname": nickname}
        return self._make_request(endpoint, params)
    
    def get_user_basic_info(self, ouid: str) -> Dict:
        """OUID로 사용자 기본 정보 조회"""
        endpoint = "/user/basic"
        params = {"ouid": ouid}
        return self._make_request(endpoint, params)
    
    def get_user_max_division(self, ouid: str) -> Dict:
        """OUID로 사용자 최고 등급 조회"""
        endpoint = "/user/maxdivision"
        params = {"ouid": ouid}
        return self._make_request(endpoint, params)
    
    def get_user_matches(self, ouid: str, matchtype: str = "40", offset: int = 0, limit: int = 100) -> Dict:
        """OUID로 사용자 매치 목록 조회"""
        endpoint = "/user/match"
        params = {
            "ouid": ouid,
            "matchtype": matchtype,
            "offset": offset,
            "limit": limit
        }
        return self._make_request(endpoint, params)
    
    def get_match_detail(self, matchid: str) -> Dict:
        """매치 ID로 매치 상세 정보 조회"""
        endpoint = "/match-detail"
        params = {"matchid": matchid}
        return self._make_request(endpoint, params)
