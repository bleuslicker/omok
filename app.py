import streamlit as st
from omok_utils import *

st.set_page_config(page_title='오목', layout='wide')

MARK = {BLACK: '⚫', WHITE: '⚪', EMPTY: ' '}


def new_game(first):
    st.session_state.board = make_board()
    st.session_state.stone = first
    st.session_state.result = ''
    st.session_state.msg = ''
    st.session_state.page = 'play'
    st.session_state.history = []  # 기본 미션: 둔 순서 기록


def go_start():
    st.session_state.page = 'start'


def go_home():
    st.session_state.wins = {BLACK: 0, WHITE: 0}
    st.session_state.page = 'start'


# 기본 미션 ② 무르기
def undo():
    r, c = st.session_state.history.pop()
    st.session_state.stone = st.session_state.board[r][c]
    st.session_state.board[r][c] = EMPTY
    st.session_state.msg = ''


if 'page' not in st.session_state:
    go_home()

st.title('⚫ 오목 ⚪')

# ① 시작 화면
if st.session_state.page == 'start':
    first = st.radio('먼저 둘 돌을 고르세요', [BLACK, WHITE], horizontal=True)
    if st.button('게임 시작', type='primary'):
        new_game(first)
        st.rerun()

# ② 게임 화면
else:
    board = st.session_state.board
    done = st.session_state.result != ''
    history = st.session_state.history
    if history:
        last = history[-1]
    else:
        last = None

    if not done:
        st.write(f'**{MARK[st.session_state.stone]} {st.session_state.stone} 차례**입니다.')
    if st.session_state.msg:
        st.warning(st.session_state.msg)

    for r in range(SIZE):
        cols = st.columns(SIZE, gap='small')
        for c in range(SIZE):
            # 기본 미션 ① 마지막 수를 빨간 버튼으로 표시
            if (r, c) == last:
                button_type = 'primary'
            else:
                button_type = 'secondary'
            clicked = cols[c].button(MARK[board[r][c]], key=f'{r}-{c}',
                                     type=button_type, use_container_width=True)
            if clicked and not done and board[r][c] == EMPTY:
                stone = st.session_state.stone
                board[r][c] = stone
                history.append((r, c))
                st.session_state.msg = ''
                if is_win(board, r, c):
                    st.session_state.result = stone
                    st.session_state.wins[stone] += 1
                elif is_double_three(board, r, c):
                    board[r][c] = EMPTY
                    history.pop()
                    st.session_state.msg = '3-3 금지 자리입니다. 다른 곳에 두세요.'
                elif is_full(board):
                    st.session_state.result = '무승부'
                else:
                    st.session_state.stone = next_turn(stone)
                st.rerun()

    # ③ 결과
    if st.session_state.result == '무승부':
        st.info('무승부입니다.')
    elif done:
        st.success(f'{st.session_state.result}이 이겼습니다!')

    c1, c2, c3 = st.columns(3)
    c1.button('무르기', on_click=undo, disabled=done or not history, use_container_width=True)
    c2.button('새 게임', on_click=go_start, use_container_width=True)
    c3.button('처음으로 돌아가기', on_click=go_home, use_container_width=True)

# ④ 전적 · 게임 규칙
wins = st.session_state.wins
st.subheader(f'전적 : 흑 {wins[BLACK]}승, 백 {wins[WHITE]}승')
st.markdown('''
**게임 규칙**
- 15×15 판에 흑과 백이 번갈아 한 개씩 돌을 놓는다.
- 가로 · 세로 · 대각선으로 5개를 먼저 이으면 승리한다.
- 흑 · 백 모두 **3-3 금지** : 한 번에 열린 3을 두 줄 만드는 자리에는 둘 수 없다.
- [새 게임] : 전적은 그대로, 먼저 둘 돌을 다시 고른다.
- [처음으로 돌아가기] : 전적을 0승부터 다시 시작한다.
''')
