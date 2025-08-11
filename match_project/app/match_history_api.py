# FC온라인 매치 히스토리 API
import requests
import json
from typing import List, Dict, Optional
from datetime import datetime

class MatchHistoryAPI:
    """FC온라인 매치 히스토리 조회 API 클래스"""
    
    def __init__(self, api_key: str):
        """
        초기화
        
        Args:
            api_key (str): NEXON Open API 키
        """
        self.api_key = api_key
        self.base_url = "https://open.api.nexon.com/fconline/v1/user/match"
        self.headers = {
            "x-nxopen-api-key": api_key
        }
        
        # 매치 타입 정의
        self.match_types = {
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
    
    def get_match_history(self, ouid: str, matchtype: str = "40", offset: str = "0", limit: str = "100") -> Optional[Dict]:
        """
        사용자의 매치 히스토리를 가져옵니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입 (기본값: 40 - 감독모드)
            offset (str): 시작 위치 (기본값: 0)
            limit (str): 가져올 개수 (기본값: 100)
            
        Returns:
            Dict: 매치 히스토리 데이터 또는 None
        """
        try:
            params = {
                "ouid": ouid,
                "matchtype": matchtype,
                "offset": offset,
                "limit": limit
            }
            
            response = requests.get(self.base_url, headers=self.headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {self.match_types.get(matchtype, '알 수 없는 타입')} 매치 히스토리 조회 성공")
                return data
            else:
                print(f"❌ API 호출 실패: {response.status_code}")
                print(f"응답 내용: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ 오류 발생: {str(e)}")
            return None
    
    def get_match_ids(self, ouid: str, matchtype: str = "40", offset: str = "0", limit: str = "100") -> List[str]:
        """
        특정 매치 타입의 매치 ID 목록을 가져옵니다.
        
        Args:
            ouid (str): 사용자 고유 ID
            matchtype (str): 매치 타입
            offset (str): 시작 위치
            limit (str): 가져올 개수
            
        Returns:
            List[str]: 매치 ID 목록
        """
        data = self.get_match_history(ouid, matchtype, offset, limit)
        

        print(f"📊 {len(data)}개의 매치 ID를 가져왔습니다.")
        return data
    
    def get_match_type_info(self, matchtype: str) -> str:
        """
        매치 타입에 대한 설명을 반환합니다.
        
        Args:
            matchtype (str): 매치 타입
            
        Returns:
            str: 매치 타입 설명
        """
        return self.match_types.get(matchtype, "알 수 없는 타입")
    
    def list_match_types(self) -> Dict[str, str]:
        """
        지원하는 모든 매치 타입을 반환합니다.
        
        Returns:
            Dict[str, str]: 매치 타입과 설명
        """
        return self.match_types.copy()

# 테스트용 코드
if __name__ == "__main__":
    # API 키 설정
    API_KEY = "test_f05d51b987ae066c9a5828db63392b6bb51f3661dbc7fbb6dced7b157e9108f3efe8d04e6d233bd35cf2fabdeb93fb0d"
    
    # 테스트용 사용자 정보
    TEST_OUID = "2687027e43222ef982f06b5ef06c6de3"
    
    # API 인스턴스 생성
    match_api = MatchHistoryAPI(API_KEY)
    
    print("🎮 FC온라인 매치 히스토리 API 테스트")
    print("=" * 50)
    
    # 감독모드 매치 히스토리 조회
    print("🔍 감독모드 매치 히스토리 조회 중...")
    match_data = match_api.get_match_history(TEST_OUID, "40", "0", "10")
    
    if match_data:
        print(f"📊 총 매치 수: {match_data.get('count', 0)}")
        
        # 매치 ID 목록 가져오기
        match_ids = match_api.get_match_ids(TEST_OUID, "40", "0", "10")
        if match_ids:
            print("🏆 매치 ID 목록:")
            for i, match_id in enumerate(match_ids[:5], 1):
                print(f"  {i}. {match_id}")
    
    print("✅ 테스트 완료!")
