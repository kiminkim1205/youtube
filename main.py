import streamlit as st
from googleapiclient.discovery import build
import pandas as pd
from datetime import datetime
import requests
import re

# 1. 페이지 설정
st.set_page_config(page_title="YouTube Video Analyzer", page_icon="📊", layout="wide")

# 2. YouTube API 연결 함수
def get_youtube_client(api_key):
    return build('youtube', 'v3', developerKey=api_key)

# 3. 비디오 ID 추출 함수
def extract_video_id(url):
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, url)
    return match.group(1) if match else None

# 4. 사이드바 - API 키 입력
with st.sidebar:
    st.title("⚙️ 설정")
    api_key = st.text_input("YouTube API Key를 입력하세요", type="password")
    st.info("Google Cloud Console에서 발급받은 API Key가 필요합니다.")

st.title("📺 유튜브 영상 데이터 분석기")
video_url = st.text_input("분석할 유튜브 영상 URL을 입력하세요", placeholder="https://www.youtube.com/watch?v=...")

if video_url and api_key:
    try:
        video_id = extract_video_id(video_url)
        youtube = get_youtube_client(api_key)
        
        # API 호출: 비디오 정보 가져오기
        request = youtube.videos().list(
            part="snippet,statistics",
            id=video_id
        )
        response = request.execute()

        if response['items']:
            video_data = response['items'][0]
            snippet = video_data['snippet']
            stats = video_data['statistics']

            # 데이터 가공
            title = snippet['title']
            publish_date = datetime.strptime(snippet['publishedAt'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d %H:%M')
            view_count = int(stats.get('viewCount', 0))
            like_count = int(stats.get('likeCount', 0))
            comment_count = int(stats.get('commentCount', 0))
            thumbnail_url = snippet['thumbnails']['maxres']['url'] if 'maxres' in snippet['thumbnails'] else snippet['thumbnails']['high']['url']

            # --- UI 구현 ---
            
            # 레이아웃 분할
            col1, col2 = st.columns([1, 1])

            with col1:
                st.subheader("🖼️ 썸네일 미리보기")
                st.image(thumbnail_url, use_column_width=True)
                
                # 썸네일 다운로드 버튼
                img_data = requests.get(thumbnail_url).content
                st.download_button(
                    label="📷 썸네일 다운로드",
                    data=img_data,
                    file_name=f"thumbnail_{video_id}.jpg",
                    mime="image/jpeg"
                )

            with col2:
                st.subheader("📝 영상 정보 요약")
                st.write(f"**제목:** {title}")
                
                # 주요 지표 (Metric)
                m1, m2, m3 = st.columns(3)
                m1.metric("조회 수", f"{view_count:,}")
                m2.metric("댓글 수", f"{comment_count:,}")
                m3.metric("좋아요", f"{like_count:,}")

                # 업로드 날짜 및 상세 정보 테이블
                st.markdown("---")
                df_info = pd.DataFrame({
                    "항목": ["업로드 일시", "채널명", "비디오 ID", "댓글 수"],
                    "내용": [publish_date, snippet['channelTitle'], video_id, f"{comment_count:,}개"]
                })
                st.table(df_info)

            # 추가 분석 (댓글 리스트 등 확장 가능)
            st.success("✅ 분석이 완료되었습니다!")

        else:
            st.error("영상을 찾을 수 없습니다. URL을 다시 확인해주세요.")

    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}")
elif video_url and not api_key:
    st.warning("👈 왼쪽 사이드바에 API Key를 먼저 입력해주세요.")
