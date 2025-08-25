from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
import sys
import os
import logging
from datetime import datetime
import json

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .data_service import DataService
from config.database import get_db_session, UserInfo, MatchInfo, MatchDetail

main_bp = Blueprint('main', __name__)

# 데이터 서비스 인스턴스 생성
data_service = DataService()

@main_bp.route('/')
def index():
    """메인 페이지 - 닉네임 입력 폼"""
    return render_template('index.html')



@main_bp.route('/search', methods=['POST'])
def search_user():
    """닉네임으로 사용자 검색 (RDS에서만 조회)"""
    nickname = request.form.get('nickname', '').strip()
    
    if not nickname:
        flash('닉네임을 입력해주세요!', 'error')
        return render_template('index.html')
    
    try:
        # 데이터베이스에서 사용자 조회
        user = data_service.get_user_info_by_nickname(nickname)
        if not user:
            flash(f'DB에 사용자 데이터가 없습니다: {nickname}', 'error')
            return render_template('index.html')
        
        # 상세 페이지로 리다이렉트
        return redirect(url_for('main.user_detail', nickname=user.nickname))
    except Exception as e:
        flash(f'오류가 발생했습니다: {str(e)}', 'error')
        return render_template('index.html')

@main_bp.route('/user/<nickname>')
def user_detail(nickname):
    """사용자 상세 페이지 (RDS 조회)"""
    try:
        user = data_service.get_user_info_by_nickname(nickname)
        if not user:
            flash(f'DB에 사용자 데이터가 없습니다: {nickname}', 'error')
            return redirect(url_for('main.index'))
        
        # 최근 매치 기록 일부 함께 조회
        matches = data_service.get_match_history(user.ouid, limit=10)
        match_data = []
        for m in matches:
            match_data.append({
                'match_id': m.match_id,
                'match_date': m.match_date.isoformat() if m.match_date else None,
                'match_type': m.match_type,
                'match_result': m.match_result
            })
        
        result_data = {
            'nickname': user.nickname,
            'ouid': user.ouid,
            'user_info': {
                'level': user.level,
                'rank_tier': user.rank_tier,
                'rank_grade': user.rank_grade,
                'rank_point': user.rank_point,
            },
            'recent_matches': match_data
        }
        
        return render_template('result.html', data=result_data)
    except Exception as e:
        flash(f'오류가 발생했습니다: {str(e)}', 'error')
        return redirect(url_for('main.index'))

@main_bp.route('/api/matches/<ouid>/<matchtype>')
def api_get_matches(ouid, matchtype):
    """특정 매치 종류의 매치 목록 조회 (RDS)"""
    try:
        limit = request.args.get('limit', 20, type=int)
        matches = data_service.get_matches_by_type(ouid, matchtype, limit)
        return jsonify({
            'success': True,
            'count': len(matches),
            'data': [
                {
                    'match_id': m.match_id,
                    'match_date': m.match_date.isoformat() if m.match_date else None,
                    'match_type': m.match_type,
                    'match_result': m.match_result,
                    'match_data': m.match_data
                } for m in matches
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/user/<nickname>')
def api_get_user(nickname):
    """사용자 정보 조회 (RDS)"""
    try:
        user = data_service.get_user_info_by_nickname(nickname)
        if not user:
            return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
        return jsonify({
            'nickname': user.nickname,
            'ouid': user.ouid,
            'user_info': {
                'level': user.level,
                'rank_tier': user.rank_tier,
                'rank_grade': user.rank_grade,
                'rank_point': user.rank_point,
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/matches/<ouid>/<matchtype>/details')
def api_get_match_details(ouid, matchtype):
    """특정 매치 타입의 상세 매치 정보 조회 (RDS)"""
    try:
        limit = request.args.get('limit', '10')
        # 타입별 매치 조회 후 상세가 존재하는 것만 반환
        matches = data_service.get_matches_by_type(ouid, matchtype, int(limit))
        details = []
        for m in matches:
            detail = data_service.get_match_detail(m.match_id, ouid)
            if detail:
                details.append({
                    'match_id': detail.match_id,
                    'ouid': detail.ouid,
                    'player_stats': detail.player_stats,
                    'team_stats': detail.team_stats,
                    'created_at': detail.created_at.isoformat() if detail.created_at else None
                })
        return jsonify({
            'success': True,
            'matchType': matchtype,
            'totalMatches': len(details),
            'matches': details
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/matches/<ouid>/<matchtype>/summary')
def api_get_match_summary(ouid, matchtype):
    """특정 매치 타입의 매치 요약 정보 조회 (RDS)"""
    try:
        limit = int(request.args.get('limit', '10'))
        offset = int(request.args.get('offset', '0'))
        matches = data_service.get_matches_by_type(ouid, matchtype, limit + offset)
        sliced = matches[offset:offset+limit]
        summaries = []
        for m in sliced:
            summaries.append({
                'match_id': m.match_id,
                'match_date': m.match_date.isoformat() if m.match_date else None,
                'match_type': m.match_type,
                'match_result': m.match_result
            })
        return jsonify({
            'success': True,
            'matchType': matchtype,
            'totalMatches': len(summaries),
            'summaries': summaries
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/matches/<ouid>/<matchtype>/statistics')
def api_get_match_statistics(ouid, matchtype):
    """특정 매치 타입의 통계 정보 조회 (RDS)"""
    try:
        limit = request.args.get('limit', '100')
        session = get_db_session()
        try:
            q = session.query(MatchInfo).filter(
                MatchInfo.ouid == ouid,
                MatchInfo.match_type == matchtype
            )
            total = q.count()
            wins = q.filter(MatchInfo.match_result == '승').count()
            draws = q.filter(MatchInfo.match_result == '무').count()
            losses = q.filter(MatchInfo.match_result == '패').count()
        finally:
            session.close()
        return jsonify({
            'success': True,
            'statistics': {
                'total': total,
                'wins': wins,
                'draws': draws,
                'losses': losses
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/match-types')
def api_get_match_types():
    """사용 가능한 매치 타입 목록 조회 (RDS)"""
    try:
        session = get_db_session()
        try:
            rows = session.query(MatchInfo.match_type).distinct().all()
            match_types = [r[0] for r in rows if r[0] is not None]
        finally:
            session.close()
        return jsonify({
            'success': True,
            'matchTypes': match_types
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/db/user/<nickname>', methods=['GET'])
def get_user_from_db(nickname):
    """데이터베이스에서 사용자 정보 조회"""
    try:
        # 1. 데이터베이스에서 조회만 수행
        user_info = data_service.get_user_info_by_nickname(nickname)
        print ("user info : " , user_info)
        
        if user_info:
            return jsonify({
                'success': True,
                'source': 'database',
                'data': {
                    'ouid': user_info.ouid,
                    'nickname': user_info.nickname,
                    'level': user_info.level,
                    'rank_tier': user_info.rank_tier,
                    'rank_grade': user_info.rank_grade,
                    'rank_point': user_info.rank_point,
                    'last_updated': user_info.updated_at.isoformat() if user_info.updated_at else None
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': '사용자를 찾을 수 없습니다.'
            }), 404
                
    except Exception as e:
        logging.error(f"사용자 정보 조회 실패: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/db/matches/<ouid>', methods=['GET'])
def get_matches_from_db(ouid):
    """데이터베이스에서 매치 기록 조회"""
    try:
        limit = request.args.get('limit', 50, type=int)
        
        matches = data_service.get_match_history(ouid, limit)
        
        if matches:
            match_data = []
            for match in matches:
                match_data.append({
                    'match_id': match.match_id,
                    'match_date': match.match_date.isoformat() if match.match_date else None,
                    'match_type': match.match_type,
                    'match_result': match.match_result,
                    'match_data': match.match_data
                })
            
            return jsonify({
                'success': True,
                'source': 'database',
                'count': len(match_data),
                'data': match_data
            })
        else:
            return jsonify({
                'success': False,
                'error': '매치 기록을 찾을 수 없습니다.'
            }), 404
            
    except Exception as e:
        logging.error(f"매치 기록 조회 실패: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/db/matches/<ouid>/refresh', methods=['POST'])
def refresh_matches_from_api(ouid):
    """API에서 최신 매치 데이터를 가져와서 데이터베이스 업데이트 (수동 갱신용)"""
    try:
        limit = request.json.get('limit', 20) if request.json else 20
        
        # API에서 최신 데이터 가져와서 저장
        matches = data_service.fetch_and_save_match_data(ouid, limit)
        
        if matches:
            return jsonify({
                'success': True,
                'message': f'{len(matches)}개의 매치 데이터가 업데이트되었습니다.',
                'count': len(matches)
            })
        else:
            return jsonify({
                'success': False,
                'error': '업데이트할 매치 데이터가 없습니다.'
            }), 404
            
    except Exception as e:
        logging.error(f"매치 데이터 업데이트 실패: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/db/match/<match_id>/detail', methods=['GET'])
def get_match_detail_from_db(match_id):
    """데이터베이스에서 매치 상세 정보 조회"""
    try:
        ouid = request.args.get('ouid')
        if not ouid:
            return jsonify({
                'success': False,
                'error': 'ouid 파라미터가 필요합니다.'
            }), 400
        
        detail = data_service.get_match_detail(match_id, ouid)
        
        if detail:
            return jsonify({
                'success': True,
                'source': 'database',
                'data': {
                    'match_id': detail.match_id,
                    'ouid': detail.ouid,
                    'player_stats': detail.player_stats,
                    'team_stats': detail.team_stats,
                    'created_at': detail.created_at.isoformat() if detail.created_at else None
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': '매치 상세 정보를 찾을 수 없습니다.'
            }), 404
            
    except Exception as e:
        logging.error(f"매치 상세 정보 조회 실패: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/db/stats', methods=['GET'])
def get_database_stats():
    """데이터베이스 통계 정보 조회"""
    try:
        session = get_db_session()
        
        # 기본 통계 정보
        user_count = session.query(UserInfo).count()
        match_count = session.query(MatchInfo).count()
        detail_count = session.query(MatchDetail).count()
        
        # 최근 업데이트된 사용자
        recent_users = session.query(UserInfo).order_by(
            UserInfo.updated_at.desc()
        ).limit(5).all()
        
        recent_users_data = []
        for user in recent_users:
            recent_users_data.append({
                'nickname': user.nickname,
                'last_updated': user.updated_at.isoformat() if user.updated_at else None
            })
        
        session.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_users': user_count,
                'total_matches': match_count,
                'total_details': detail_count,
                'recent_users': recent_users_data
            }
        })
        
    except Exception as e:
        logging.error(f"데이터베이스 통계 조회 실패: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/database-dashboard')
def database_dashboard():
    """데이터베이스 대시보드 페이지"""
    return render_template('database_dashboard.html')
