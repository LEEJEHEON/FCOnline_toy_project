#!/usr/bin/env python3
"""
FC 온라인 매치 결과 BI 도구 실행 스크립트
"""

import sys
import os

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app

if __name__ == '__main__':
    app = create_app()
    
    print("=" * 60)
    print("⚽ FC 온라인 매치 결과 BI 도구")
    print("=" * 60)
    print("🌐 서버 시작 중...")
    print("📱 브라우저에서 http://localhost:5000 으로 접속하세요")
    print("🛑 서버 중지: Ctrl+C")
    print("=" * 60)
    
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True
        )
    except KeyboardInterrupt:
        print("\n👋 서버를 종료합니다.")
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
