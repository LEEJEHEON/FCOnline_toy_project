import logging
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from config.database import get_db_session, UserInfo, MatchInfo, MatchDetail
from app.fc_online_client import FConlineClient

logger = logging.getLogger(__name__)

class DataService:
    """데이터 저장 및 조회 서비스"""
    
    def __init__(self):
        self.fc_client = FConlineClient('test_f05d51b987ae066c9a5828db63392b6b45d149a41b0bb9d3a06379a3a349ea98efe8d04e6d233bd35cf2fabdeb93fb0d')
    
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
    
    def fetch_and_save_user_data(self, nickname: str) -> Optional[Dict]:
        """API에서 사용자 데이터를 가져와서 데이터베이스에 저장"""
        try:
            # 1. 닉네임으로 ouid 조회
            ouid_data = self.fc_client.get_ouid_by_nickname(nickname)
            if not ouid_data or not ouid_data.get('ouid'):
                logger.error(f"OUID 조회 실패: {nickname}")
                return None
            
            ouid = ouid_data['ouid']
            
            # 2. 사용자 정보 조회
            user_info = self.fc_client.get_user_info(ouid)
            if not user_info:
                logger.error(f"사용자 정보 조회 실패: {ouid}")
                return None
            
            # 3. 데이터베이스에 저장
            saved_user = self.save_user_info({
                'ouid': ouid,
                'nickname': nickname,
                **user_info
            })
            
            if saved_user:
                logger.info(f"사용자 데이터 저장 완료: {nickname}")
                return {
                    'ouid': ouid,
                    'nickname': nickname,
                    'user_info': user_info,
                    'saved': True
                }
            
            return None
            
        except Exception as e:
            logger.error(f"사용자 데이터 수집 및 저장 실패: {e}")
            return None
    
    def fetch_and_save_match_data(self, ouid: str, limit: int = 20) -> List[Dict]:
        """API에서 매치 데이터를 가져와서 데이터베이스에 저장"""
        try:
            # 1. API에서 매치 기록 조회
            matches = self.fc_client.get_match_history(ouid, limit)
            if not matches:
                logger.warning(f"매치 기록 없음: {ouid}")
                return []
            
            saved_matches = []
            
            for match in matches:
                # 2. 매치 정보 저장
                saved_match = self.save_match_info(match, ouid)
                if saved_match:
                    saved_matches.append(saved_match)
                    
                    # 3. 매치 상세 정보 조회 및 저장 (선택적)
                    try:
                        match_detail = self.fc_client.get_match_detail(match['matchId'])
                        if match_detail:
                            self.save_match_details(
                                match['matchId'], 
                                ouid, 
                                match_detail.get('playerStats', {}),
                                match_detail.get('teamStats', {})
                            )
                    except Exception as e:
                        logger.warning(f"매치 상세 정보 저장 실패: {match['matchId']} - {e}")
            
            logger.info(f"매치 데이터 저장 완료: {len(saved_matches)}개")
            return [match.match_data for match in saved_matches]
            
        except Exception as e:
            logger.error(f"매치 데이터 수집 및 저장 실패: {e}")
            return []
