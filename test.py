import streamlit as st
import random
import time
from collections import Counter
import requests
from streamlit_lottie import st_lottie

# =======================================================
# 1. 환경 설정 및 유틸리티 함수
# =======================================================

# 페이지 기본 설정 (화이트 & 그레이 톤을 위한 기초)
st.set_page_config(
    page_title="Lotto & VIP Number Generator",
    page_icon="🎱",
    layout="centered"
)

def load_lottieurl(url: str):
    """
    Lottie 애니메이션 JSON을 URL로부터 불러오는 함수입니다.
    초보자 멘토링: API 요청(GET)을 통해 원격에 있는 JSON 데이터를 가져와 Python 딕셔너리로 반환합니다.
    """
    try:
        r = requests.get(url)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception as e:
        return None

# =======================================================
# 2. 로직: 로또 및 VIP 번호 추출 알고리즘
# =======================================================

def generate_single_set():
    """
    1세트 추출 로직:
    1부터 45 사이의 숫자 중 중복 없이 7개의 숫자를 추출하고,
    6개는 기본 번호로(오름차순 정렬), 1개는 보너스 번호로 분리합니다.
    """
    drawn = random.sample(range(1, 46), 7) # 중복 없이 7개 추출
    
    basic_numbers = sorted(drawn[:6])      # 처음 6개는 정렬하여 기본 번호로
    bonus_number = drawn[6]                # 마지막 1개는 보너스 번호로
    
    return basic_numbers, bonus_number

def generate_vip_set(all_drawn_numbers):
    """
    VIP 세트 추출 핵심 로직 (요구사항 집중 반영):
    all_drawn_numbers: 5세트 추첨으로 나온 총 35개의 숫자 리스트
    """
    # 1. 35개 숫자의 출현 빈도를 카운트 (예: {3: 2번, 15: 1번, 42: 3번 ...})
    counts = Counter(all_drawn_numbers)
    
    # 2. 2번 이상 중복해서 나온 숫자들만 필터링하여 수집
    duplicates = [num for num, count in counts.items() if count >= 2]
    
    # 3. 5세트 동안 단 한 번도 등장하지 않은 숫자들 수집
    # (1~45 중에서 counts 딕셔너리의 키로 존재하지 않는 숫자)
    not_appeared = [num for num in range(1, 46) if num not in counts]
    
    vip_pool = []
    
    if len(duplicates) >= 7:
        # 중복 숫자가 7개 이상이면, 그 중에서 무작위로 7개 추출
        vip_pool = random.sample(duplicates, 7)
    else:
        # 중복 숫자가 7개 미만인 경우
        vip_pool.extend(duplicates)             # 일단 중복 숫자는 모두 VIP 풀에 포함
        needed = 7 - len(vip_pool)              # 7개를 채우기 위해 부족한 개수 계산
        
        # 부족한 개수만큼 '단 한 번도 등장하지 않은 숫자'들에서 무작위로 채움
        # (만약의 예외 상황을 대비해 min 연산을 적용하여 안전하게 추출)
        additional = random.sample(not_appeared, min(needed, len(not_appeared)))
        vip_pool.extend(additional)
        
    # 최종 추출된 7개의 VIP 숫자 순서를 다시 섞은 후, 기본 6개/보너스 1개로 분할
    random.shuffle(vip_pool)
    vip_basic = sorted(vip_pool[:6])
    vip_bonus = vip_pool[6]
    
    return vip_basic, vip_bonus

# =======================================================
# 3. UI/렌더링 로직 (디자인 가이드라인 적용)
# =======================================================

def get_balls_html(basic_numbers, bonus_number):
    """
    숫자 리스트를 받아 동그란 공 형태의 HTML 문자열로 반환하는 렌더링 함수입니다.
    초보자 멘토링: 파이썬에서 HTML/CSS를 문자열로 만들어 st.markdown()에 전달하면
    Streamlit에서도 매우 아름다운 커스텀 UI를 만들 수 있습니다!
    """
    balls_html = ""
    # 기본 6개의 번호를 각각 div 태그로 감싸기
    for num in basic_numbers:
        balls_html += f'<div class="lotto-ball">{num}</div>'
        
    # 플러스(+) 기호와 보너스 번호 추가
    balls_html += '<div style="display:inline-block; font-size: 24px; font-weight:bold; color:#999; margin: 0 10px; vertical-align: middle;">+</div>'
    balls_html += f'<div class="lotto-ball bonus-ball">{bonus_number}</div>'
    
    return balls_html

def main():
    # CSS 인젝션 (Simple & Clean, 화이트/그레이 모던 테마 구현)
    st.markdown("""
        <style>
        /* 뒷 배경 및 텍스트 톤 설정 */
        .stApp { background-color: #ffffff; }
        h1, h2, h3, p { color: #333333 !important; }
        
        /* 공통 로또 공 스타일 (깔끔한 그레이 & 화이트 조합) */
        .lotto-ball {
            display: inline-block;
            width: 48px;
            height: 48px;
            line-height: 44px; /* 텍스트 수직 중앙 정렬 */
            border-radius: 50%;
            background-color: #ffffff;
            color: #495057;
            font-weight: 800;
            font-size: 18px;
            margin: 4px;
            text-align: center;
            border: 2px solid #dee2e6; /* 은은한 테두리 */
            box-shadow: 2px 2px 8px rgba(0,0,0,0.05); /* 입체감 부여 */
        }
        
        /* 보너스 공은 짙은 그레이로 확실한 구분 (시각적 포인트) */
        .bonus-ball {
            background-color: #495057;
            color: #ffffff;
            border: 2px solid #343a40;
        }
        
        /* 1~5 세트를 담는 박스 디자인 */
        .set-box {
            background-color: #ffffff;
            border: 1px solid #e9ecef;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 12px;
            box-shadow: 0px 4px 10px rgba(0,0,0,0.02);
            text-align: center;
        }
        
        /* VIP 세트를 담는 프리미엄 박스 디자인 */
        .vip-box {
            background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%);
            border: 2px solid #ced4da;
            border-radius: 16px;
            padding: 25px;
            margin-top: 25px;
            text-align: center;
            box-shadow: 0px 8px 20px rgba(0,0,0,0.07);
        }
        
        /* 메인 버튼 스타일링 (모던 라운드 플랫) */
        .stButton>button {
            width: 100%;
            border-radius: 10px;
            height: 55px;
            font-size: 20px;
            font-weight: bold;
            background-color: #212529; /* 다크 그레이 */
            color: white;
            border: none;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            background-color: #495057; /* 호버 시 살짝 밝게 */
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
        </style>
    """, unsafe_allow_html=True)

    # 타이틀
    st.markdown("<h1 style='text-align:center;'>🎱 Lotto & VIP Generator</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; font-size: 16px;'><b>5세트</b>를 추첨하고, 가장 자주 나온 행운의 숫자로 <b>👑 VIP 번호</b>를 뽑아보세요!</p>", unsafe_allow_html=True)

    # ------------------
    # 메인 추첨 로직 시작
    # ------------------
    if st.button("추첨하기 (Draw Numbers)"):
        # Lottie 애니메이션 URL (로딩 효과로 활용)
        # 만약 해당 Lottie 서버의 응답이 없어도 None 처리되어 에러가 나지 않습니다.
        lottie_url = "https://assets9.lottiefiles.com/packages/lf20_t3qvx3u9.json" 
        # (혹은 GIF 이미지를 st.image()로 사용하셔도 됩니다.)
        lottie_json = load_lottieurl(lottie_url)

        # 상태 피드백 (로딩 스피너)
        with st.spinner("운명을 가를 행운의 번호들을 추첨 중입니다... 🎲"):
            if lottie_json:
                st_lottie(lottie_json, height=150, key="loading_animation")
            else:
                # Lottie가 로드 실패할 경우를 대비한 대체 GIF 출력
                st.image("https://media.giphy.com/media/xT0BKL21U5nnlW4m6k/giphy.gif", use_container_width=True)
            
            time.sleep(2.0) # 사용자가 "기대감"을 느낄 수 있도록 애니메이션 딜레이 부여

        st.success("🎉 번호 추첨이 성공적으로 완료되었습니다!")

        # ------------------
        # 1. 일반 추첨 (5세트) 출력
        # ------------------
        all_drawn_numbers = [] # 35개 숫자를 모두 모을 리스트
        
        for i in range(1, 6):
            basic, bonus = generate_single_set()
            
            # VIP 추출을 위해 이번 세트에서 나온 7개 숫자를 리스트에 축적
            all_drawn_numbers.extend(basic)
            all_drawn_numbers.append(bonus)
            
            # 커스텀 HTML 박스로 각 세트 렌더링
            html_content = f"""
            <div class="set-box">
                <div style='color:#777; font-size:14px; font-weight:bold; margin-bottom:8px;'>Set {i}</div>
                <div>{get_balls_html(basic, bonus)}</div>
            </div>
            """
            st.markdown(html_content, unsafe_allow_html=True)
            
        # ------------------
        # 2. VIP 세트 출력 (핵심 로직)
        # ------------------
        vip_basic, vip_bonus = generate_vip_set(all_drawn_numbers)
        
        vip_html = f"""
        <div class="vip-box">
            <h3 style='margin-top:0; color:#111; letter-spacing: 1px;'>✨ VIP PICK ✨</h3>
            <p style='font-size:13px; color:#666; margin-bottom: 20px;'>5세트 중 자주 등장한 번호를 우선 수집한 특별 조합입니다.</p>
            <div>{get_balls_html(vip_basic, vip_bonus)}</div>
        </div>
        """
        st.markdown(vip_html, unsafe_allow_html=True)
        
        # 기분 좋은 🎈 축하 풍선 이펙트!
        st.balloons()

if __name__ == "__main__":
    main()
