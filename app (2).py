import base64
import html
import json
import random
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="송이모지 크리스마스 선물빙고",
    page_icon="🎁",
    layout="centered",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).parent


# ===========================================================================
# 이벤트 설정 (여기만 고치면 내용이 바뀌어요)
# ===========================================================================
MUSIC_VOLUME = 0.5   # 배경음악 볼륨 (0.0 ~ 1.0)

TAGLINE = "크리스마스 기념하여 랜덤 선물상자 뽑기로 돌아옵니다."

GRID = 5            # 빙고판 크기 (5 = 5x5)
MAX_DRAWS = 15      # 한 판에서 뽑을 수 있는 횟수

# (필요한 빙고 줄 수, 이모지, 이름, 선물)  ← 예시 선물이에요. 실제 선물로 바꿔 주세요.
REWARDS = [
    (1, "🍬", "1줄 빙고", "사탕 꾸러미"),
    (2, "🧦", "2줄 빙고", "크리스마스 양말"),
    (3, "🎄", "3줄 빙고", "미니 트리 장식"),
    (5, "🎁", "5줄 빙고", "스페셜 선물 박스"),
]

STEPS = [
    ("✏️", "닉네임 입력", "빙고 시작 전에 이벤트에서 사용할 닉네임을 적어 주세요."),
    ("🎲", "숫자 뽑기", "버튼을 누를 때마다 숫자가 하나씩 뽑히고 빙고판에 표시돼요."),
    ("🎁", "선물 받기", "줄을 완성할수록 더 큰 선물을 받을 수 있어요."),
]

NOTICES = [
    "빙고판은 페이지를 새로고침하면 처음부터 다시 시작돼요.",
    "선물은 이벤트 기간 안에 달성한 가장 높은 단계 기준으로 드려요.",
    "자세한 지급 방법은 공지를 확인해 주세요.",
]

# 탭 (화면 키, 탭에 보이는 이름)
TABS = [("home", "홈"), ("guide", "안내"), ("gifts", "선물"), ("notice", "유의사항")]


# ===========================================================================
# 스타일
# ===========================================================================
def find_asset(name: str) -> Path | None:
    """assets 폴더 → 앱 폴더 → 하위 폴더 순서로 파일을 찾아요.
    (GitHub에 올릴 때 폴더가 빠지거나 'bg (1).mp4' 처럼 이름이 바뀌어도 찾아요)"""
    for folder in (BASE_DIR / "assets", BASE_DIR):
        if (folder / name).is_file():
            return folder / name
    stem, suffix = Path(name).stem, Path(name).suffix
    for hit in sorted(BASE_DIR.rglob(f"{stem}*{suffix}")):
        if hit.is_file():
            return hit
    return None


try:
    import bg_data  # 이미지/영상이 문자로 들어 있는 파이썬 파일 (app.py와 같은 폴더)
except ImportError:
    bg_data = None

POSTER_PATH = find_asset("bg.jpg")   # 영상이 뜨기 전 / '움직임 줄이기'일 때 보이는 정지 이미지
VIDEO_PATH = find_asset("bg.mp4")    # 부드럽게 만든 배경 영상
MUSIC_PATH = find_asset("music.mp3")  # 배경음악 (없으면 음악 기능은 꺼져요)


@st.cache_resource
def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


@st.cache_resource
def get_poster() -> str | None:
    """bg_data.py → 파일 순서로 정지 이미지를 가져와요."""
    if bg_data is not None and getattr(bg_data, "POSTER_B64", ""):
        return "".join(bg_data.POSTER_B64.split())
    return b64(POSTER_PATH) if POSTER_PATH else None


@st.cache_resource
def get_music() -> str | None:
    """bg_data.py(MUSIC_B64) → music.mp3 순서로 배경음악을 가져와요."""
    if bg_data is not None and getattr(bg_data, "MUSIC_B64", ""):
        return "".join(bg_data.MUSIC_B64.split())
    return b64(MUSIC_PATH) if MUSIC_PATH else None


@st.cache_resource
def get_video() -> str | None:
    """bg_data.py → 파일 순서로 배경 영상을 가져와요."""
    if bg_data is not None and getattr(bg_data, "VIDEO_B64", ""):
        return "".join(bg_data.VIDEO_B64.split())
    return b64(VIDEO_PATH) if VIDEO_PATH else None


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&display=swap');

:root {
    --red-deep: #8e2a3a;
    --red-pop: #e0455f;
    --cream: #fff1dc;
    --gold: #f9d56e;
    --snow: #fdeee2;
}

#MainMenu, footer, header[data-testid="stHeader"],
[data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
}

/* 배경 (움직이는 GIF) */
.stApp {
    background-color: var(--snow);
    background-image: __BG__;
    background-size: cover;
    background-position: center center;
    background-repeat: no-repeat;
    background-attachment: fixed;
    font-family: 'Jua', sans-serif;
    color: var(--red-deep);
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }

/* 배경 영상 (화면에 고정, 콘텐츠 뒤) */
.bgvid {
    position: fixed; inset: 0; z-index: -1;
    width: 100vw; height: 100vh; object-fit: cover;
    pointer-events: none;
}

.block-container, [data-testid="stMainBlockContainer"] {
    position: relative; z-index: 1;
    padding: 0 1rem 3rem !important;
    max-width: 760px !important;
}
[data-testid="stVerticalBlock"] { gap: 0.8rem; }

/* 효과 */
@keyframes fade   { from { opacity: 0; } to { opacity: 1; } }
@keyframes fadeup { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
@keyframes rise   { from { opacity: 0; transform: translateY(48px) scale(.95); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) {
    .dim, .st-key-hero, [class*="st-key-panel_"], .cell.new { animation: none !important; }
    .bgvid { display: none; }
}

/* 배경 어둡게 + 흐리게 (패널 화면에서만) */
.dim {
    position: fixed; inset: 0; z-index: -1;
    background: rgba(142, 42, 58, 0.30);
    backdrop-filter: blur(5px);
    animation: fade .5s ease-out;
}

/* ---------------- 첫 화면 ---------------- */
.spacer { height: 67vh; }
.st-key-hero { gap: 1rem; animation: fadeup .7s ease-out; }
.tagline {
    text-align: center; color: var(--red-deep);
    font-size: clamp(1.1rem, 2vw, 1.7rem);
    text-shadow: 0 0 10px rgba(255,241,220,.95), 0 0 4px rgba(255,241,220,.9);
}
.st-key-herobtns .stButton > button {
    font-size: clamp(1.05rem, 1.6vw, 1.3rem);
    background-color: rgba(255, 241, 220, 0.8) !important;
    backdrop-filter: blur(4px);
}
.st-key-herobtns .stButton > button:hover { background-color: #fff !important; }
.st-key-herobtns .stButton > button[data-testid="stBaseButton-primary"],
.st-key-herobtns .stButton > button[kind="primary"] { background-color: var(--red-pop) !important; }
.st-key-herobtns .stButton > button[data-testid="stBaseButton-primary"]:hover,
.st-key-herobtns .stButton > button[kind="primary"]:hover { background-color: #ee5a72 !important; }

/* ---------------- 탭 ---------------- */
.st-key-tabs { margin-top: 1rem; }
.st-key-tabs [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.4rem !important; }
.st-key-tabs [data-testid="stColumn"], .st-key-tabs [data-testid="column"] {
    min-width: 0 !important; flex: 1 1 0 !important; width: auto !important;
}
.st-key-tabs .stButton > button {
    font-size: 1rem; padding: 0.25rem 0.3rem 0.4rem;
    border-width: 3px; box-shadow: 0 4px 0 var(--red-deep);
}

/* ---------------- 패널 ---------------- */
[class*="st-key-panel_"] {
    background: rgba(255, 241, 220, 0.93);
    border: 4px solid var(--red-deep); border-radius: 28px;
    box-shadow: 0 7px 0 var(--red-deep);
    padding: 1.3rem 1.1rem 1.7rem; margin-top: 0.6rem;
    animation: rise .45s cubic-bezier(.2,.8,.2,1);
}
.ptitle { text-align: center; font-size: clamp(1.7rem, 5vw, 2.3rem); color: var(--red-pop); }
.pdesc  { text-align: center; font-size: 1.1rem; margin-bottom: 0.4rem; }
.ptitle2 { text-align: center; font-size: 1.6rem; color: var(--red-pop); margin-top: 1.2rem; }

.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 0.9rem; }
.card {
    position: relative; text-align: center; padding: 1rem 0.9rem 1.1rem;
    background: #fffaf3; border: 3px solid var(--red-deep);
    border-radius: 22px; box-shadow: 0 5px 0 var(--red-deep);
}
.card .ico { font-size: 2.1rem; }
.card .name { font-size: 1.25rem; color: var(--red-pop); margin: 0.1rem 0; }
.card .text { font-size: 1rem; line-height: 1.45; }
.card.done { background: var(--gold); }
.card .badge {
    position: absolute; top: -0.8rem; right: 0.6rem;
    background: var(--red-pop); color: #fff; font-size: 0.95rem;
    padding: 0.05rem 0.7rem 0.15rem; border: 3px solid var(--red-deep); border-radius: 999px;
}

/* 빙고판 */
.stats { display: flex; justify-content: center; gap: 0.6rem; }
.stat {
    padding: 0.15rem 1rem 0.25rem; background: #fffaf3;
    border: 3px solid var(--red-deep); border-radius: 999px; font-size: 1.1rem;
}
.board {
    display: grid; grid-template-columns: repeat(__GRID__, 1fr); gap: 0.5rem;
    max-width: 460px; margin: 0.4rem auto;
}
.cell {
    aspect-ratio: 1; display: flex; align-items: center; justify-content: center;
    background: #fffaf3; color: var(--red-deep);
    border: 3px solid var(--red-deep); border-radius: 16px;
    box-shadow: 0 4px 0 var(--red-deep);
    font-size: clamp(1.1rem, 4vw, 1.6rem);
}
.cell.on { background: var(--red-pop); color: #fff; }
.cell.line { background: var(--gold); color: var(--red-deep); }
.cell.new { animation: pop .35s ease-out; }
@keyframes pop { 0% { transform: scale(.6); } 70% { transform: scale(1.12); } 100% { transform: scale(1); } }

.result {
    text-align: center; padding: 0.9rem 1rem;
    background: var(--gold); border: 3px solid var(--red-deep);
    border-radius: 22px; box-shadow: 0 5px 0 var(--red-deep); font-size: 1.25rem;
}
.notice { max-width: 560px; margin: 0 auto; font-size: 1.1rem; line-height: 1.8; }
.footer { text-align: center; margin-top: 1.5rem; color: var(--red-deep); text-shadow: 0 0 6px var(--cream); }

/* ---------------- 입력창 / 버튼 ---------------- */
.stTextInput label p { font-family: 'Jua', sans-serif; font-size: 1.1rem; color: var(--red-deep); }
.stTextInput input {
    font-family: 'Jua', sans-serif; font-size: 1.15rem; text-align: center;
    background: #fffaf3; color: var(--red-deep);
    border: 3px solid var(--red-deep); border-radius: 999px;
}
.stButton > button {
    width: 100%; font-family: 'Jua', sans-serif;
    font-size: 1.3rem; padding: 0.4rem 0.8rem 0.55rem;
    color: var(--red-deep) !important; background-color: var(--cream) !important;
    border: 4px solid var(--red-deep) !important; border-radius: 999px;
    box-shadow: 0 6px 0 var(--red-deep);
    transition: transform .08s ease, box-shadow .08s ease, background-color .15s;
}
.stButton > button p { font-family: 'Jua', sans-serif; color: inherit !important; }
.stButton > button:hover:not(:disabled) { background-color: #fff !important; }
.stButton > button[data-testid="stBaseButton-primary"],
.stButton > button[kind="primary"] { background-color: var(--red-pop) !important; color: var(--cream) !important; }
.stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
.stButton > button[kind="primary"]:hover:not(:disabled) { background-color: #ee5a72 !important; color: #fff !important; }
.stButton > button:active:not(:disabled) { transform: translateY(5px); box-shadow: 0 1px 0 var(--red-deep); }
.stButton > button:disabled { opacity: .5; }
.stButton > button:focus-visible { outline: 4px solid var(--gold); outline-offset: 3px; }

/* ---------------- 세로 화면(모바일) ---------------- */
@media (max-aspect-ratio: 1/1) {
    .stApp { background-size: 100% auto; background-position: center top; background-attachment: scroll; }
    .bgvid { inset: 0 auto auto 0; width: 100%; height: auto; aspect-ratio: 1280 / 850; }
    .spacer { height: 66vw; }
    .tagline { font-size: 1.1rem; text-shadow: none; }
}
</style>
"""

# 첫 화면에서만 스크롤을 막아요
LOCK_CSS = """
<style>
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    overflow: hidden !important;
}
</style>
"""


# 배경음악 (페이지 전체에서 한 번만 만들어서, 화면을 바꿔도 끊기지 않고 계속 반복돼요)
MUSIC_JS = r"""
(function () {
  var a = document.createElement('audio');
  a.id = 'sg-bgm'; a.loop = true; a.preload = 'auto'; a.volume = __VOL__;
  a.src = '__SRC__';
  document.body.appendChild(a);

  var b = document.createElement('button');
  b.id = 'sg-bgm-btn'; b.type = 'button';
  b.setAttribute('aria-label', '배경음악 켜기/끄기');
  b.style.cssText = 'position:fixed;top:14px;right:14px;z-index:2147483000;width:48px;height:48px;' +
    'border-radius:50%;border:3px solid #8e2a3a;background:#fff1dc;font-size:22px;line-height:1;' +
    'cursor:pointer;box-shadow:0 4px 0 #8e2a3a;padding:0;';
  document.body.appendChild(b);

  var off = false;   // 사용자가 직접 끈 경우에는 다시 자동으로 켜지 않아요
  function sync() { b.textContent = a.paused ? '\uD83D\uDD07' : '\uD83D\uDD0A'; }
  function start() {
    if (off || !a.paused) return;
    var p = a.play();
    if (p && p.catch) p.catch(function () {});
  }
  a.addEventListener('play', sync);
  a.addEventListener('pause', sync);
  b.addEventListener('click', function () {
    if (a.paused) { off = false; start(); } else { off = true; a.pause(); }
  });

  // 1) 들어오자마자 바로 재생 시도
  start(); sync();
  // 2) 브라우저가 막으면, 화면을 처음 누르거나 키를 누르는 순간 바로 재생
  ['pointerdown', 'touchstart', 'keydown', 'click'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      if (e.target && e.target.closest && e.target.closest('#sg-bgm-btn')) return;
      start();
    }, true);
  });
})();
"""


def background_music() -> None:
    music = get_music()
    if not music:
        return
    code = MUSIC_JS.replace("__VOL__", str(MUSIC_VOLUME)).replace(
        "__SRC__", f"data:audio/mpeg;base64,{music}"
    )
    # 소리가 이 iframe 안에 갇히지 않도록, 실제 재생 코드는 부모 페이지에 심어요
    components.html(
        "<script>(function(){var d=window.parent.document;"
        "if(d.getElementById('sg-bgm-script'))return;"
        "var s=d.createElement('script');s.id='sg-bgm-script';"
        f"s.textContent={json.dumps(code)};d.head.appendChild(s);}})();</script>",
        height=0,
    )


FALLBACK_BG = "linear-gradient(180deg, #e45b76 0%, #fbc9b4 60%, #fdeee2 100%)"


def inject_css() -> None:
    poster, video = get_poster(), get_video()
    if poster:
        bg = f'url("data:image/jpeg;base64,{poster}")'
    else:
        bg = FALLBACK_BG  # 이미지가 없어도 앱이 멈추지 않게 분홍 그라데이션으로 대신해요
    css = CSS.replace("__BG__", bg).replace("__GRID__", str(GRID))
    st.markdown(css, unsafe_allow_html=True)

    # 화면을 바꿔도 같은 자리에 같은 내용이라 영상이 끊기지 않고 계속 재생돼요
    if video:
        st.markdown(
            '<video class="bgvid" autoplay muted loop playsinline preload="auto" '
            f'src="data:video/mp4;base64,{video}"></video>',
            unsafe_allow_html=True,
        )

    background_music()

    if not poster or not video:
        st.warning(
            "배경 데이터를 찾지 못했어요. bg_data.py 파일이 app.py와 같은 폴더(GitHub 맨 위)에 "
            "올라가 있는지 확인해 주세요."
        )


# ===========================================================================
# 상태 / 게임 로직
# ===========================================================================
def go(view: str) -> None:
    st.session_state.view = view


def new_game() -> None:
    nums = list(range(1, GRID * GRID + 1))
    random.shuffle(nums)
    st.session_state.board = nums
    st.session_state.drawn = []


def draw_number() -> None:
    left = [n for n in st.session_state.board if n not in st.session_state.drawn]
    if left and len(st.session_state.drawn) < MAX_DRAWS:
        st.session_state.drawn.append(random.choice(left))


def all_lines() -> list[list[int]]:
    g = GRID
    rows = [[r * g + c for c in range(g)] for r in range(g)]
    cols = [[r * g + c for r in range(g)] for c in range(g)]
    diag1 = [[i * g + i for i in range(g)]]
    diag2 = [[i * g + (g - 1 - i) for i in range(g)]]
    return rows + cols + diag1 + diag2


def completed_lines(board: list[int], drawn: list[int]) -> list[list[int]]:
    opened = {i for i, n in enumerate(board) if n in drawn}
    return [line for line in all_lines() if all(i in opened for i in line)]


# ===========================================================================
# 첫 화면
# ===========================================================================
def home_view() -> None:
    st.markdown(LOCK_CSS, unsafe_allow_html=True)
    with st.container(key="hero"):
        st.markdown(
            f'<div class="spacer"></div><div class="tagline">{TAGLINE}</div>',
            unsafe_allow_html=True,
        )
        with st.container(key="herobtns"):
            c1, c2, c3 = st.columns(3)
            with c1:
                st.button("이벤트 안내", type="primary", on_click=go, args=("guide",), key="h_guide")
            with c2:
                st.button("선물 목록", on_click=go, args=("gifts",), key="h_gifts")
            with c3:
                st.button("유의사항 확인", on_click=go, args=("notice",), key="h_notice")


# ===========================================================================
# 패널 화면 (이벤트 안내 / 선물 목록 / 유의사항)
# ===========================================================================
def title(text: str, desc: str) -> None:
    st.markdown(
        f'<div class="ptitle">{text}</div><div class="pdesc">{desc}</div>',
        unsafe_allow_html=True,
    )


def bingo_game() -> None:
    st.markdown('<div class="ptitle2">🎲 선물빙고</div>', unsafe_allow_html=True)

    # 다른 탭에 다녀와도 닉네임이 남도록 따로 저장해 둬요
    if "nickname" not in st.session_state:
        st.session_state.nickname = st.session_state.get("nick_saved", "")
    nickname = st.text_input(
        "닉네임", key="nickname", placeholder="이벤트에서 사용할 닉네임", max_chars=20
    ).strip()
    st.session_state.nick_saved = nickname

    board, drawn = st.session_state.board, st.session_state.drawn
    done_lines = completed_lines(board, drawn)
    line_cells = {i for line in done_lines for i in line}
    last = drawn[-1] if drawn else None
    finished = len(drawn) >= MAX_DRAWS

    cells = []
    for i, n in enumerate(board):
        cls = "cell"
        if n in drawn:
            cls += " on"
        if i in line_cells:
            cls += " line"
        if n == last:
            cls += " new"
        cells.append(f'<div class="{cls}">{n}</div>')
    st.markdown(
        f'<div class="stats"><div class="stat">뽑은 횟수 {len(drawn)}/{MAX_DRAWS}</div>'
        f'<div class="stat">빙고 {len(done_lines)}줄</div></div>'
        f'<div class="board">{"".join(cells)}</div>',
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.button(
            "🎲 숫자 뽑기",
            type="primary",
            on_click=draw_number,
            disabled=(not nickname) or finished,
            key="draw_btn",
        )
    with c2:
        st.button("다시 하기", on_click=new_game, key="reset_btn")

    if not nickname:
        st.caption("닉네임을 입력하면 숫자를 뽑을 수 있어요.")

    won = [r for r in REWARDS if len(done_lines) >= r[0]]
    if won and nickname:
        _, ico, name, gift = won[-1]
        st.markdown(
            f'<div class="result">{ico} {html.escape(nickname)}님, {name} 달성!<br>선물: {gift}</div>',
            unsafe_allow_html=True,
        )
    elif finished and nickname:
        st.markdown(
            '<div class="result">아쉽게도 이번에는 빙고가 없어요. 다시 도전해 보세요!</div>',
            unsafe_allow_html=True,
        )


def guide_panel() -> None:
    title("이벤트 안내", "세 단계로 간단하게 참여해요")
    cards = "".join(
        f'<div class="card"><div class="ico">{ico}</div>'
        f'<div class="name">{i}. {name}</div><div class="text">{text}</div></div>'
        for i, (ico, name, text) in enumerate(STEPS, start=1)
    )
    st.markdown(f'<div class="cards">{cards}</div>', unsafe_allow_html=True)
    bingo_game()


def gifts_panel() -> None:
    title("선물 목록", "빙고 줄 수에 따라 받을 수 있는 선물이에요")
    lines_done = len(completed_lines(st.session_state.board, st.session_state.drawn))
    cards = []
    for need, ico, name, gift in REWARDS:
        got = lines_done >= need
        badge = '<div class="badge">달성!</div>' if got else ""
        cards.append(
            f'<div class="card{" done" if got else ""}">{badge}'
            f'<div class="ico">{ico}</div><div class="name">{name}</div>'
            f'<div class="text">{gift}</div></div>'
        )
    st.markdown(f'<div class="cards">{"".join(cards)}</div>', unsafe_allow_html=True)
    st.button("🎲 빙고 하러 가기", type="primary", on_click=go, args=("guide",), key="to_game")


def notice_panel() -> None:
    title("유의사항", "참여 전에 꼭 확인해 주세요")
    items = "".join(f"<li>{t}</li>" for t in NOTICES)
    st.markdown(f'<ul class="notice">{items}</ul>', unsafe_allow_html=True)


PANELS = {"guide": guide_panel, "gifts": gifts_panel, "notice": notice_panel}


def panel_view(view: str) -> None:
    st.markdown('<div class="dim"></div>', unsafe_allow_html=True)
    with st.container(key="tabs"):
        cols = st.columns(len(TABS))
        for col, (v, label) in zip(cols, TABS):
            with col:
                st.button(
                    label,
                    key=f"tab_{v}",
                    type="primary" if v == view else "secondary",
                    on_click=go,
                    args=(v,),
                )
    # 화면마다 키가 달라서, 탭을 바꿀 때마다 올라오는 효과가 다시 재생돼요
    with st.container(key=f"panel_{view}"):
        PANELS[view]()
    st.markdown('<div class="footer">🎄 SongEmoji Christmas</div>', unsafe_allow_html=True)


# ===========================================================================
# 실행
# ===========================================================================
if "view" not in st.session_state:
    st.session_state.view = "home"
if "board" not in st.session_state:
    new_game()

inject_css()

if st.session_state.view == "home":
    home_view()
else:
    panel_view(st.session_state.view)
