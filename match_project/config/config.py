import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

class Config:
    # Nexon FC Online API 설정
    NEXON_API_KEY = os.getenv('NEXON_API_KEY', 'test_f05d51b987ae066c9a5828db63392b6b45d149a41b0bb9d3a06379a3a349ea98efe8d04e6d233bd35cf2fabdeb93fb0d')
    NEXON_BASE_URL = 'https://open.api.nexon.com/fconline/v1'
    
    # Flask 설정
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_ENV') == 'development'
    
    # API 헤더
    API_HEADERS = {
        'x-nxopen-api-key': NEXON_API_KEY
    }
