from flask import Flask
from config.config import Config

def create_app():
    """Flask 앱 팩토리 함수"""
    app = Flask(__name__)
    
    # 설정 적용
    app.config.from_object(Config)
    
    # 블루프린트 등록
    from app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app

