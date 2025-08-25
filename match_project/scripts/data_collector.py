#!/usr/bin/env python3
"""
FC온라인 데이터 수집기
주기적으로 API에서 데이터를 가져와서 AWS RDS에 저장
"""

import os
import sys
import logging
import time
import schedule
from datetime import datetime, timedelta
from typing import List, Dict
import json

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.data_service import DataService
from config.database import init_database, test_connection

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_collector.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataCollector:
    """데이터 수집 및 저장 관리자"""
    
    def __init__(self):
        self.data_service = DataService()
        self.active_users = []  # 활성 사용자 목록
        
    def initialize_database(self):
        """데이터베이스 초기화"""
        try:
            logger.info("데이터베이스 초기화 시작...")
            init_database()
            logger.info("데이터베이스 초기화 완료")
            return True
        except Exception as e:
            logger.error(f"데이터베이스 초기화 실패: {e}")
            return False
    
    def test_database_connection(self):
        """데이터베이스 연결 테스트"""
        try:
            if test_connection():
                logger.info("데이터베이스 연결 테스트 성공")
                return True
            else:
                logger.error("데이터베이스 연결 테스트 실패")
                return False
        except Exception as e:
            logger.error(f"데이터베이스 연결 테스트 중 오류: {e}")
            return False
    
    def load_active_users(self, file_path: str = 'active_users.json'):
        """활성 사용자 목록 로드"""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.active_users = json.load(f)
                logger.info(f"활성 사용자 {len(self.active_users)}명 로드됨")
            else:
                logger.warning(f"활성 사용자 파일이 없습니다: {file_path}")
                self.active_users = []
        except Exception as e:
            logger.error(f"활성 사용자 로드 실패: {e}")
            self.active_users = []
    
    def save_active_users(self, file_path: str = 'active_users.json'):
        """활성 사용자 목록 저장"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.active_users, f, ensure_ascii=False, indent=2)
            logger.info("활성 사용자 목록 저장 완료")
        except Exception as e:
            logger.error(f"활성 사용자 목록 저장 실패: {e}")
    
    def add_active_user(self, nickname: str):
        """활성 사용자 추가"""
        if nickname not in self.active_users:
            self.active_users.append(nickname)
            self.save_active_users()
            logger.info(f"활성 사용자 추가: {nickname}")
    
    def remove_active_user(self, nickname: str):
        """활성 사용자 제거"""
        if nickname in self.active_users:
            self.active_users.remove(nickname)
            self.save_active_users()
            logger.info(f"활성 사용자 제거: {nickname}")
    
    def collect_user_data(self, nickname: str) -> bool:
        """사용자 데이터 수집 및 저장"""
        try:
            logger.info(f"사용자 데이터 수집 시작: {nickname}")
            
            # 1. 사용자 기본 정보 수집 및 저장
            user_data = self.data_service.fetch_and_save_user_data(nickname)
            if not user_data:
                logger.error(f"사용자 데이터 수집 실패: {nickname}")
                return False
            
            ouid = user_data['ouid']
            logger.info(f"사용자 정보 저장 완료: {nickname} (OUID: {ouid})")
            
            # 2. 매치 데이터 수집 및 저장
            matches = self.data_service.fetch_and_save_match_data(ouid, limit=50)
            logger.info(f"매치 데이터 저장 완료: {nickname} - {len(matches)}개")
            
            return True
            
        except Exception as e:
            logger.error(f"사용자 데이터 수집 중 오류: {nickname} - {e}")
            return False
    
    def collect_all_active_users(self):
        """모든 활성 사용자의 데이터 수집"""
        logger.info(f"활성 사용자 데이터 수집 시작: {len(self.active_users)}명")
        
        success_count = 0
        for nickname in self.active_users:
            try:
                if self.collect_user_data(nickname):
                    success_count += 1
                time.sleep(1)  # API 호출 간격 조절
            except Exception as e:
                logger.error(f"사용자 데이터 수집 실패: {nickname} - {e}")
        
        logger.info(f"활성 사용자 데이터 수집 완료: {success_count}/{len(self.active_users)} 성공")
    
    def update_user_data(self, nickname: str):
        """특정 사용자 데이터 업데이트"""
        try:
            logger.info(f"사용자 데이터 업데이트 시작: {nickname}")
            
            # 1. 사용자 정보 업데이트
            user_data = self.data_service.fetch_and_save_user_data(nickname)
            if not user_data:
                logger.error(f"사용자 정보 업데이트 실패: {nickname}")
                return False
            
            ouid = user_data['ouid']
            
            # 2. 최신 매치 데이터만 업데이트 (최근 10개)
            matches = self.data_service.fetch_and_save_match_data(ouid, limit=10)
            logger.info(f"사용자 데이터 업데이트 완료: {nickname} - {len(matches)}개 매치")
            
            return True
            
        except Exception as e:
            logger.error(f"사용자 데이터 업데이트 중 오류: {nickname} - {e}")
            return False
    
    def cleanup_old_data(self, days: int = 30):
        """오래된 데이터 정리"""
        try:
            logger.info(f"{days}일 이전 데이터 정리 시작...")
            
            # 여기에 오래된 데이터 삭제 로직 구현
            # (데이터 보존 정책에 따라 구현)
            
            logger.info("오래된 데이터 정리 완료")
            
        except Exception as e:
            logger.error(f"데이터 정리 중 오류: {e}")
    
    def generate_daily_report(self):
        """일일 수집 보고서 생성"""
        try:
            from config.database import get_db_session, UserInfo, MatchInfo
            
            session = get_db_session()
            
            # 오늘 수집된 데이터 통계
            today = datetime.now().date()
            
            new_users = session.query(UserInfo).filter(
                UserInfo.created_at >= today
            ).count()
            
            new_matches = session.query(MatchInfo).filter(
                MatchInfo.created_at >= today
            ).count()
            
            session.close()
            
            report = {
                'date': today.isoformat(),
                'new_users': new_users,
                'new_matches': new_matches,
                'active_users_count': len(self.active_users),
                'collection_status': 'completed'
            }
            
            # 보고서 저장
            report_file = f"daily_report_{today.isoformat()}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            logger.info(f"일일 보고서 생성 완료: {report_file}")
            return report
            
        except Exception as e:
            logger.error(f"일일 보고서 생성 실패: {e}")
            return None

def main():
    """메인 실행 함수"""
    logger.info("FC온라인 데이터 수집기 시작")
    
    # 데이터 수집기 초기화
    collector = DataCollector()
    
    # 데이터베이스 연결 테스트
    if not collector.test_database_connection():
        logger.error("데이터베이스 연결 실패. 프로그램을 종료합니다.")
        return
    
    # 활성 사용자 로드
    collector.load_active_users()
    
    # 스케줄 설정
 #   schedule.every().day.at("13:50").do(collector.collect_all_active_users)  # 새벽 2시 전체 수집
    schedule.every(6).hours.do(collector.collect_all_active_users)  # 6시간마다 업데이트
    schedule.every().day.at("23:59").do(collector.generate_daily_report)  # 일일 보고서
    
    logger.info("스케줄 설정 완료. 데이터 수집을 시작합니다.")
    
    collector.collect_all_active_users()
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 1분마다 스케줄 확인
            
    except KeyboardInterrupt:
        logger.info("사용자에 의해 프로그램이 중단되었습니다.")
    except Exception as e:
        logger.error(f"예상치 못한 오류 발생: {e}")
    finally:
        logger.info("데이터 수집기를 종료합니다.")

if __name__ == "__main__":
    main()
