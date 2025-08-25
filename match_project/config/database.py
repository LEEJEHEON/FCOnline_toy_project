import os
from sqlalchemy import create_engine, Column, String, Integer, DateTime, text, JSON, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from dotenv import load_dotenv
import logging


# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 데이터베이스 연결 설정
class DatabaseConfig:
    def __init__(self):
        # .env 파일의 경로 지정 (같은 폴더에 있을 경우)
        load_dotenv(dotenv_path='env_db.env')

        self.host = os.getenv('DB_HOST', 'jerry-mysql-database.c76g0uckyqcs.ap-northeast-2.rds.amazonaws.com')
        self.port = os.getenv('DB_PORT', '3306')
        self.database = os.getenv('DB_NAME', 'mydb')
        self.username = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', 'pp7274park!')
        
    def get_connection_string(self):
        """데이터베이스 연결 문자열 반환"""
        return f"mysql+pymysql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
    
    def get_engine(self):
 
        """SQLAlchemy 엔진 생성"""
        try:
            engine = create_engine(
                self.get_connection_string(),
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,
                echo=True  # SQL 쿼리 로깅 (개발시 True, 운영시 False)
            )
            logger.info("데이터베이스 연결 성공")
            return engine
        except Exception as e:
            logger.error(f"데이터베이스 연결 실패: {e}")
            raise

# 데이터베이스 모델 정의
Base = declarative_base()

class UserInfo(Base):
    """사용자 정보 테이블"""
    __tablename__ = 'user_info'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ouid = Column(String(50), unique=True, nullable=False, index=True)
    nickname = Column(String(100), nullable=False, index=True)
    level = Column(Integer)
    rank_tier = Column(String(50))
    rank_grade = Column(String(10))
    rank_point = Column(Integer)
    created_at = Column(DateTime, server_default=func.current_timestamp())
    updated_at = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

class MatchInfo(Base):
    """매치 정보 테이블"""
    __tablename__ = 'match_info'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    match_id = Column(String(100), unique=True, nullable=False, index=True)
    ouid = Column(String(50), nullable=False, index=True)
    match_date = Column(DateTime)
    match_type = Column(String(50))
    match_result = Column(String(20))  # 승/패/무
    match_data = Column(JSON)  # 전체 매치 데이터를 JSON으로 저장
    created_at = Column(DateTime, server_default=func.current_timestamp())

class MatchDetail(Base):
    """매치 상세 정보 테이블"""
    __tablename__ = 'match_detail'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    match_id = Column(String(100), nullable=False, index=True)
    ouid = Column(String(50), nullable=False, index=True)
    player_stats = Column(JSON)  # 플레이어 통계 데이터
    team_stats = Column(JSON)    # 팀 통계 데이터
    created_at = Column(DateTime, server_default=func.current_timestamp())

class JsonData(Base):
    """JSON 데이터 저장 테이블"""
    __tablename__ = 'json_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(String(50), nullable=False, index=True)  # user_info, match, match_detail_info
    json_data = Column(JSON, nullable=False)  # 원본 JSON 데이터
    created_at = Column(DateTime, server_default=func.current_timestamp())
    updated_at = Column(DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

# 데이터베이스 세션 관리
def get_db_session():
    """데이터베이스 세션 반환"""
    config = DatabaseConfig()
    engine = config.get_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

def init_database():
    """데이터베이스 초기화 및 테이블 생성"""
    try:
        config = DatabaseConfig()
        engine = config.get_engine()
        Base.metadata.create_all(bind=engine)
        logger.info("데이터베이스 테이블 생성 완료")
    except Exception as e:
        logger.error(f"데이터베이스 초기화 실패: {e}")
        raise

def test_connection():
    """데이터베이스 연결 테스트"""
    try:
        config = DatabaseConfig()
        engine = config.get_engine()
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            logger.info("데이터베이스 연결 테스트 성공")
            return True
    except Exception as e:
        logger.error(f"데이터베이스 연결 테스트 실패: {e}")
        return False
