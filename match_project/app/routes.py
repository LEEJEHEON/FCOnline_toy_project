from flask import Blueprint, render_template, request, jsonify, flash
import sys
import os

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.nexon_api_client import NexonFCClient
from .fc_online_client import FConlineClient

main_bp = Blueprint('main', __name__)
api_client = NexonFCClient()

# FC온라인 API 클라이언트 초기화
fc_client = FConlineClient("test_f05d51b987ae066c9a5828db63392b6bb51f3661dbc7fbb6dced7b157e9108f3efe8d04e6d233bd35cf2fabdeb93fb0d")

@main_bp.route('/')
def index():
    """메인 페이지 - 닉네임 입력 폼"""
    return render_template('index.html')



@main_bp.route('/search', methods=['POST'])
def search_user():
    """닉네임으로 사용자 검색"""
    nickname = request.form.get('nickname', '').strip()
    
    if not nickname:
        flash('닉네임을 입력해주세요!', 'error')
        return render_template('index.html')
    
    try:
        # 1단계: 닉네임으로 OUID 조회
        ouid_response = api_client.get_ouid_by_nickname(nickname)
        
        if 'error' in ouid_response:
            flash(f'사용자를 찾을 수 없습니다: {nickname}', 'error')
            return render_template('index.html')
        
        ouid = ouid_response.get('ouid')
        if not ouid:
            flash(f'사용자를 찾을 수 없습니다: {nickname}', 'error')
            return render_template('index.html')
        
        # 2단계: OUID로 사용자 기본 정보 조회
        user_info = api_client.get_user_basic_info(ouid)
        
        # 3단계: OUID로 최고 등급 정보 조회
        max_division = api_client.get_user_max_division(ouid)
        
        # 4단계: 매치 종류 데이터 로드
        match_types = api_client.get_match_types()
        
        # === kind_of_rank.json에서 divisionName-desc 매핑 읽기 ===
        import json
        kind_of_rank_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'raw', 'kind_of_rank.json')
        with open(kind_of_rank_path, 'r', encoding='utf-8') as f:
            kind_of_rank = json.load(f)
        division_desc_map = {item['divisionName']: item.get('desc', '') for item in kind_of_rank}
        # ======================================================
        
        # === kind_of_match.json에서 matchtype-desc 매핑 읽기 ===
        kind_of_match_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'raw', 'kind_of_match.json')
        with open(kind_of_match_path, 'r', encoding='utf-8') as f:
            kind_of_match = json.load(f)
        matchtype_desc_map = {str(item['matchtype']): item.get('desc', '') for item in kind_of_match}
        # ======================================================
        # === kind_of_rank.json에서 divisionId-divisionName 매핑 읽기 ===
        kind_of_rank_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'raw', 'kind_of_rank.json')
        with open(kind_of_rank_path, 'r', encoding='utf-8') as f:
            kind_of_rank = json.load(f)
        divisionid_name_map = {str(item['divisionId']): item.get('divisionName', '') for item in kind_of_rank}
        # ======================================================
        
        # max_division의 각 항목에 desc, divisionName 필드 추가
        for div in max_division:
            matchtype = str(div.get('matchtype', ''))
            division_id = str(div.get('division', div.get('divisionId', '')))
            div['desc'] = matchtype_desc_map.get(matchtype, '')
            div['divisionName'] = divisionid_name_map.get(division_id, '')
        
        # 결과 데이터 구성
        result_data = {
            'nickname': nickname,
            'ouid': ouid,
            'user_info': user_info,
            'max_division': max_division,
            'match_types': match_types
        }
        
        return render_template('result.html', data=result_data)
    except Exception as e:
        flash(f'오류가 발생했습니다: {str(e)}', 'error')
        return render_template('index.html')

@main_bp.route('/api/matches/<ouid>/<matchtype>')
def api_get_matches(ouid, matchtype):
    """API 엔드포인트 - 특정 매치 종류의 매치 목록 조회"""
    try:
        matches = api_client.get_user_matches(ouid, matchtype, offset=0, limit=20)
        return jsonify(matches)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/user/<nickname>')
def api_get_user(nickname):
    """API 엔드포인트 - JSON 응답"""
    try:
        # OUID 조회
        ouid_response = api_client.get_ouid_by_nickname(nickname)
        
        if 'error' in ouid_response or not ouid_response.get('ouid'):
            return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
        
        ouid = ouid_response['ouid']
        
        # 사용자 정보 조회
        user_info = api_client.get_user_basic_info(ouid)
        max_division = api_client.get_user_max_division(ouid)
        
        return jsonify({
            'nickname': nickname,
            'ouid': ouid,
            'user_info': user_info,
            'max_division': max_division
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/matches/<ouid>/<matchtype>/details')
def api_get_match_details(ouid, matchtype):
    """API 엔드포인트 - 특정 매치 타입의 상세 매치 정보 조회"""
    try:
        limit = request.args.get('limit', '10')
        match_details = fc_client.get_matches_by_type(ouid, matchtype, limit)
        return jsonify({
            'success': True,
            'matchType': matchtype,
            'matchTypeName': fc_client.match_history_api.get_match_type_info(matchtype),
            'totalMatches': len(match_details),
            'matches': match_details
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/matches/<ouid>/<matchtype>/summary')
def api_get_match_summary(ouid, matchtype):
    """API 엔드포인트 - 특정 매치 타입의 매치 요약 정보 조회 (downloads 폴더에서 읽기)"""
    try:
        import json
        import os
        from glob import glob
        
        limit = int(request.args.get('limit', '10'))
        offset = int(request.args.get('offset', '0'))
        # current_nickname = request.args.get('nickname', '')  # 필요시 사용
        
        # downloads 폴더에서 가장 최근 폴더 찾기
        base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'downloads')
        all_folders = [d for d in glob(os.path.join(base_dir, '*')) if os.path.isdir(d)]
        if not all_folders:
            return jsonify({'error': '저장된 매치 데이터가 없습니다.'}), 404
        latest_folder = sorted(all_folders)[-1]
        
        # match_{offset}.json ~ match_{offset+limit-1}.json 읽기
        summaries = []
        for i in range(offset, offset + limit):
            file_path = os.path.join(latest_folder, f'match_{i}.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    summaries.append(json.load(f))
            else:
                break  # 더 이상 파일이 없으면 중단
        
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
    """API 엔드포인트 - 특정 매치 타입의 통계 정보 조회"""
    try:
        limit = request.args.get('limit', '100')
        statistics = fc_client.get_user_match_statistics(ouid, matchtype, limit)
        return jsonify({
            'success': True,
            'statistics': statistics
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/match-types')
def api_get_match_types():
    """API 엔드포인트 - 사용 가능한 매치 타입 목록 조회"""
    try:
        match_types = fc_client.list_available_match_types()
        return jsonify({
            'success': True,
            'matchTypes': match_types
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
