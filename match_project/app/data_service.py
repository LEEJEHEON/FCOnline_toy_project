import logging
import time
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from config.database import get_db_session, UserInfo, MatchInfo, MatchDetail, JsonData
from scripts.nexon_api_client import NexonFCClient

logger = logging.getLogger(__name__)

class DataService:
    """데이터 저장 및 조회 서비스"""
    
    def __init__(self):
        self.fc_client = NexonFCClient()
    
    def save_user_info(self, user_data: Dict) -> Optional[UserInfo]:
        """사용자 정보를 데이터베이스에 저장"""
        try:
            session = get_db_session()
            
            # 기존 사용자 정보 확인
            existing_user = session.query(UserInfo).filter(
                UserInfo.ouid == user_data.get('ouid')
            ).first()
            
            if existing_user:
                # 기존 정보 업데이트
                existing_user.nickname = user_data.get('nickname', existing_user.nickname)
                existing_user.level = user_data.get('level', existing_user.level)
                existing_user.rank_tier = user_data.get('rank_tier', existing_user.rank_tier)
                existing_user.rank_grade = user_data.get('rank_grade', existing_user.rank_grade)
                existing_user.rank_point = user_data.get('rank_point', existing_user.rank_point)
                existing_user.updated_at = datetime.now()
                user_info = existing_user
            else:
                # 새 사용자 정보 생성
                user_info = UserInfo(
                    ouid=user_data.get('ouid'),
                    nickname=user_data.get('nickname'),
                    level=user_data.get('level'),
                    rank_tier=user_data.get('rank_tier'),
                    rank_grade=user_data.get('rank_grade'),
                    rank_point=user_data.get('rank_point')
                )
                session.add(user_info)
            
            session.commit()
            logger.info(f"사용자 정보 저장 성공: {user_data.get('nickname')}")
            return user_info
            
        except IntegrityError as e:
            session.rollback()
            logger.error(f"사용자 정보 저장 실패 (중복): {e}")
            return None
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"사용자 정보 저장 실패: {e}")
            return None
        finally:
            session.close()
    
    def save_match_info(self, match_data: Dict, ouid: str) -> Optional[MatchInfo]:
        """매치 정보를 데이터베이스에 저장"""
        try:
            session = get_db_session()
            
            # 기존 매치 정보 확인
            existing_match = session.query(MatchInfo).filter(
                MatchInfo.match_id == match_data.get('matchId')
            ).first()
            
            if existing_match:
                logger.info(f"매치 정보 이미 존재: {match_data.get('matchId')}")
                return existing_match
            
            # 새 매치 정보 생성
            match_info = MatchInfo(
                match_id=match_data.get('matchId'),
                ouid=ouid,
                match_date=datetime.fromisoformat(match_data.get('matchDate').replace('Z', '+00:00')) if match_data.get('matchDate') else None,
                match_type=match_data.get('matchType'),
                match_result=match_data.get('matchResult'),
                match_data=match_data
            )
            
            session.add(match_info)
            session.commit()
            logger.info(f"매치 정보 저장 성공: {match_data.get('matchId')}")
            return match_info
            
        except IntegrityError as e:
            session.rollback()
            logger.error(f"매치 정보 저장 실패 (중복): {e}")
            return None
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"매치 정보 저장 실패: {e}")
            return None
        finally:
            session.close()
    
    def save_match_details(self, match_id: str, ouid: str, player_stats: Dict, team_stats: Dict) -> Optional[MatchDetail]:
        """매치 상세 정보를 데이터베이스에 저장"""
        try:
            session = get_db_session()
            
            # 기존 상세 정보 확인
            existing_detail = session.query(MatchDetail).filter(
                MatchDetail.match_id == match_id,
                MatchDetail.ouid == ouid
            ).first()
            
            if existing_detail:
                # 기존 정보 업데이트
                existing_detail.player_stats = player_stats
                existing_detail.team_stats = team_stats
                detail = existing_detail
            else:
                # 새 상세 정보 생성
                detail = MatchDetail(
                    match_id=match_id,
                    ouid=ouid,
                    player_stats=player_stats,
                    team_stats=team_stats
                )
                session.add(detail)
            
            session.commit()
            logger.info(f"매치 상세 정보 저장 성공: {match_id}")
            return detail
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"매치 상세 정보 저장 실패: {e}")
            return None
        finally:
            session.close()
    
    def save_match_detail(self, match_detail_data: Dict, match_id: str, ouid: str) -> Optional[MatchDetail]:
        """매치 상세 정보를 데이터베이스에 저장"""
        try:
            session = get_db_session()
            
            # 기존 매치 상세 정보 확인
            existing_detail = session.query(MatchDetail).filter(
                MatchDetail.match_id == match_id,
                MatchDetail.ouid == ouid
            ).first()
            
            if existing_detail:
                logger.info(f"매치 상세 정보 이미 존재: {match_id}")
                return existing_detail
            
            # 새 매치 상세 정보 생성
            match_detail = MatchDetail(
                match_id=match_id,
                ouid=ouid,
                player_stats=match_detail_data.get('playerStats', {}),
                team_stats=match_detail_data.get('teamStats', {})
            )
            
            session.add(match_detail)
            session.commit()
            logger.info(f"매치 상세 정보 저장 성공: {match_id}")
            return match_detail
            
        except IntegrityError as e:
            session.rollback()
            logger.error(f"매치 상세 정보 저장 실패 (중복): {e}")
            return None
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"매치 상세 정보 저장 실패: {e}")
            return None
        finally:
            session.close()
    
    def save_original_json_data(self, data_type: str, json_data: Dict) -> Optional[JsonData]:
        """원본 JSON 데이터를 JsonData 테이블에 저장"""
        try:
            session = get_db_session()
            
            # 새 JSON 데이터 저장
            json_record = JsonData(
                type=data_type,
                json_data=json_data
            )
            
            session.add(json_record)
            session.commit()
            logger.info(f"원본 JSON 데이터 저장 성공: {data_type}")
            return json_record
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"원본 JSON 데이터 저장 실패: {e}")
            return None
        finally:
            session.close()
    
    def save_user_info_with_original(self, user_data: Dict) -> Optional[UserInfo]:
        """사용자 정보 저장 + 원본 데이터 저장"""
        try:
            # 1. 원본 JSON 데이터 저장
            self.save_original_json_data("user_info", user_data)
            
            # 2. 기존 방식으로 사용자 정보 저장
            return self.save_user_info(user_data)
            
        except Exception as e:
            logger.error(f"사용자 정보 및 원본 데이터 저장 실패: {e}")
            return None
    
    def save_match_info_with_original(self, match_data: Dict, ouid: str) -> Optional[MatchInfo]:
        """매치 정보 저장 + 원본 데이터 저장"""
        try:
            # 1. 원본 JSON 데이터 저장
            self.save_original_json_data("match", match_data)
            
            # 2. 기존 방식으로 매치 정보 저장
            return self.save_match_info(match_data, ouid)
            
        except Exception as e:
            logger.error(f"매치 정보 및 원본 데이터 저장 실패: {e}")
            return None
    
    def save_match_detail_with_original(self, match_detail_data: Dict, match_id: str, ouid: str) -> Optional[MatchDetail]:
        """매치 상세 정보 저장 + 원본 데이터 저장"""
        try:
            # 1. 원본 JSON 데이터 저장
            self.save_original_json_data("match_detail", match_detail_data)
            
            # 2. 기존 방식으로 매치 상세 정보 저장
            return self.save_match_detail(match_detail_data, match_id, ouid)
            
        except Exception as e:
            logger.error(f"매치 상세 정보 및 원본 데이터 저장 실패: {e}")
            return None
    
    def get_user_info(self, ouid: str) -> Optional[UserInfo]:
        """사용자 정보 조회"""
        try:
            session = get_db_session()
            user_info = session.query(UserInfo).filter(UserInfo.ouid == ouid).first()
            return user_info
        except SQLAlchemyError as e:
            logger.error(f"사용자 정보 조회 실패: {e}")
            return None
        finally:
            session.close()
    
    def get_user_info_by_nickname(self, nickname: str) -> Optional[UserInfo]:
        """닉네임으로 사용자 정보 조회"""
        try:
            session = get_db_session()
            user_info = session.query(UserInfo).filter(UserInfo.nickname == nickname).first()
            return user_info
        except SQLAlchemyError as e:
            logger.error(f"닉네임으로 사용자 정보 조회 실패: {e}")
            return None
        finally:
            session.close()
    
    def get_match_history(self, ouid: str, limit: int = 50) -> List[MatchInfo]:
        """사용자의 매치 기록 조회"""
        try:
            session = get_db_session()
            matches = session.query(MatchInfo).filter(
                MatchInfo.ouid == ouid
            ).order_by(MatchInfo.match_date.desc()).limit(limit).all()
            return matches
        except SQLAlchemyError as e:
            logger.error(f"매치 기록 조회 실패: {e}")
            return []
        finally:
            session.close()
    
    def get_match_detail(self, match_id: str, ouid: str) -> Optional[MatchDetail]:
        """매치 상세 정보 조회"""
        try:
            session = get_db_session()
            detail = session.query(MatchDetail).filter(
                MatchDetail.match_id == match_id,
                MatchDetail.ouid == ouid
            ).first()
            return detail
        except SQLAlchemyError as e:
            logger.error(f"매치 상세 정보 조회 실패: {e}")
            return None
        finally:
            session.close()
    
    def get_matches_by_type(self, ouid: str, matchtype: str, limit: int = 50) -> List[MatchInfo]:
        """특정 OUID와 매치 타입으로 매치 기록 조회"""
        try:
            session = get_db_session()
            matches = session.query(MatchInfo).filter(
                MatchInfo.ouid == ouid,
                MatchInfo.match_type == matchtype
            ).order_by(MatchInfo.match_date.desc()).limit(limit).all()
            return matches
        except SQLAlchemyError as e:
            logger.error(f"매치 타입별 기록 조회 실패: {e}")
            return []
        finally:
            session.close()
    
    def fetch_and_save_user_data(self, nickname: str) -> Optional[Dict]:
        """API에서 사용자 데이터를 가져와서 데이터베이스에 저장"""
        try:
            # 1. 닉네임으로 ouid 조회
            ouid_data = self.fc_client.get_ouid_by_nickname(nickname)
            if 'error' in ouid_data or not ouid_data.get('ouid'):
                logger.error(f"OUID 조회 실패: {nickname}")
                return None
            
            ouid = ouid_data['ouid']

            # 2. 사용자 기본 정보 조회
            basic_info = self.fc_client.get_user_basic_info(ouid)
            if 'error' in basic_info:
                logger.error(f"사용자 기본 정보 조회 실패: {ouid}")
                return None
            # 3. 사용자 최고 등급 정보 조회
            max_division = self.fc_client.get_user_max_division(ouid)
            if 'error' in max_division:
                logger.error(f"사용자 최고 등급 정보 조회 실패: {ouid}")
                return None
            
            # 4. 데이터 통합
            user_data = {
                'ouid': ouid,
                'nickname': nickname,
                'level': basic_info.get('level', 0),
                'rank_tier': max_division[1].get('division', ''),
                'rank_grade': max_division[1].get('grade', ''),
                'rank_point': max_division[1].get('achievementDate', 0)
            }
            
            # 5. 원본 데이터와 함께 사용자 정보 저장
            user_info = self.save_user_info_with_original(user_data)
            if user_info:
                logger.info(f"사용자 데이터 저장 완료: {nickname}")
                return user_data
            else:
                logger.error(f"사용자 데이터 저장 실패: {nickname}")
                return None
                
        except Exception as e:
            logger.error(f"사용자 데이터 수집 중 오류: {nickname} - {e}")
            return None
    
    def fetch_and_save_match_data(self, ouid: str, limit: int = 10) -> List[Dict]:
        """API에서 매치 데이터를 가져와서 데이터베이스에 저장"""
        try:
            matches = []
            
            # 1. 매치 목록 조회
            match_list = self.fc_client.get_user_matches(ouid, limit=limit)
            if 'error' in match_list :
                logger.error(f"매치 목록 조회 실패: {ouid}")
                return matches

            # 2. 각 매치의 상세 정보 조회 및 저장
            for match_id in match_list:
                try:
                    # 매치 상세 정보 조회
                    match_detail = self.fc_client.get_match_detail(match_id)
                    if 'error' in match_detail:
                        logger.warning(f"매치 상세 정보 조회 실패: {match_id}")
                        continue
                    
                    # 매치 기본 정보 추출
                    match_info = {
                        'matchId': match_id,
                        'ouid': ouid,
                        'matchDate': match_detail.get('matchDate'),
                        'matchType': match_detail.get('matchType'),
                        'matchResult': match_detail.get('matchResult', '무')
                    }
                    
                    # 원본 데이터와 함께 매치 정보 저장
                    saved_match = self.save_match_info_with_original(match_info, ouid)
                    if saved_match:
                        matches.append(match_info)
                        
                        # 매치 상세 정보도 원본 데이터와 함께 저장
                        self.save_match_detail_with_original(match_detail, match_id, ouid)
                        
                except Exception as e:
                    logger.error(f"매치 데이터 처리 중 오류: {match_id} - {e}")
                    continue
                
                time.sleep(0.1)  # API 호출 간격 조절
            
            logger.info(f"매치 데이터 저장 완료: {ouid} - {len(matches)}개")
            return matches
            
        except Exception as e:
            logger.error(f"매치 데이터 수집 중 오류: {ouid} - {e}")
            return []
