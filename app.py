import base64
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="송이모지 크리스마스 이벤트",
    page_icon="🎁",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).parent

# ===========================================================================
# 이벤트 설정 (여기만 고치면 내용이 바뀌어요)
# ===========================================================================
TAGLINE = "크리스마스 기념하여 랜덤 선물상자 뽑기로 돌아옵니다."

GRID = 5            # 빙고판 크기 (5 = 5x5)
MAX_DRAWS = 15      # 한 판에서 뽑을 수 있는 횟수
MUSIC_VOLUME = 0.5  # 배경음악 볼륨 (0.0 ~ 1.0)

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

# ===========================================================================
# 배경 이미지 / 배경음악 불러오기
#   1순위: bg_data.py 안의 데이터 (POSTER_B64, MUSIC_B64)
#   2순위: 같은 폴더(또는 assets 폴더)의 bg.webp, music.mp3 파일
# ===========================================================================
try:
    import bg_data
except ImportError:
    bg_data = None


def find_asset(name: str) -> Path | None:
    for folder in (BASE_DIR / "assets", BASE_DIR):
        if (folder / name).is_file():
            return folder / name
    stem, suffix = Path(name).stem, Path(name).suffix
    for hit in sorted(BASE_DIR.rglob(f"{stem}*{suffix}")):
        if hit.is_file():
            return hit
    return None


@st.cache_resource
def load_data(var: str, filename: str) -> str | None:
    if bg_data is not None and getattr(bg_data, var, ""):
        return "".join(getattr(bg_data, var).split())
    path = find_asset(filename)
    return base64.b64encode(path.read_bytes()).decode() if path else None


FALLBACK_BG = "linear-gradient(180deg, #e45b76 0%, #fbc9b4 60%, #fdeee2 100%)"

# ===========================================================================
# 화면 전체 (HTML / CSS / JS) - 미리보기와 똑같은 화면이에요
# ===========================================================================
TEMPLATE = r"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>송이모지 크리스마스 이벤트</title>
<meta name="claude:search" content="송이모지 크리스마스 이벤트 사이트 미리보기입니다. 움직이는 크리스마스 로고 배경의 첫 화면에서 이벤트 안내, 선물 목록, 유의사항 확인 버튼을 누르면 카드가 올라오며 내용이 나타나고, 숫자를 뽑아 채우는 5x5 선물빙고 게임이 들어 있습니다.">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&display=swap">
<style>
html,body{margin:0}
html.home,html.home body{overflow:hidden}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--red-deep:#8e2a3a;--red-pop:#e0455f;--cream:#fff1dc;--gold:#f9d56e;--snow:#fdeee2}}
:root[data-theme="dark"]{--red-deep:#8e2a3a;--red-pop:#e0455f;--cream:#fff1dc;--gold:#f9d56e;--snow:#fdeee2}
.stApp{min-height:100vh;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px);box-sizing:border-box}
.block-container{margin:0 auto;box-sizing:border-box;width:100%}
[data-testid="stVerticalBlock"]{display:flex;flex-direction:column}
[data-testid="stHorizontalBlock"]{display:flex;gap:1rem}
[data-testid="stColumn"]{flex:1 1 0;min-width:0}
@media (max-width:640px){.st-key-herobtns [data-testid="stHorizontalBlock"]{flex-direction:column}}
.stTextInput{display:block}
.stTextInput label{display:block;text-align:center;margin-bottom:.3rem}
.stTextInput input{width:100%;box-sizing:border-box;padding:.5rem 1rem;outline:none}
.stButton button{cursor:pointer}
.caption{text-align:center;font-size:.95rem}
.board,.notice{width:100%;box-sizing:border-box}
.noanim .dim,.noanim [class*="st-key-panel_"]{animation:none!important}
</style>
<style>


:root {
    --red-deep: #8e2a3a;
    --red-pop: #e0455f;
    --cream: #fff1dc;
    --gold: #f9d56e;
    --snow: #fdeee2;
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
}

/* 배경 어둡게 + 흐리게 (패널 화면에서만) */
.dim {
    position: fixed; inset: 0; z-index: -1;
    background: rgba(142, 42, 58, 0.30);
    backdrop-filter: blur(5px);
    animation: fade .5s ease-out;
}

/* ---------------- 첫 화면 ---------------- */
.spacer { height: 64vh; }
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
    .spacer { height: 58vw; }
    .tagline { font-size: 1.1rem; text-shadow: none; }
}
</style></head>
<body><div class="stApp"><div class="block-container"><div id="app"></div></div></div>
<script>
const C=__CONFIG__;
const G=C.grid, MAX=C.maxDraws, TAGLINE=C.tagline, REWARDS=C.rewards, STEPS=C.steps, NOTICES=C.notices;
const TABS=[["home","홈"],["guide","안내"],["gifts","선물"],["notice","유의사항"]];
const esc=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let S={view:'home',nick:'',board:[],drawn:[]};
function newGame(){S.board=[...Array(G*G)].map((_,i)=>i+1);for(let i=S.board.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[S.board[i],S.board[j]]=[S.board[j],S.board[i]];}S.drawn=[];}
function lines(){const L=[];for(let r=0;r<G;r++)L.push([...Array(G)].map((_,c)=>r*G+c));for(let c=0;c<G;c++)L.push([...Array(G)].map((_,r)=>r*G+c));L.push([...Array(G)].map((_,i)=>i*G+i));L.push([...Array(G)].map((_,i)=>i*G+(G-1-i)));return L;}
function done(){const op=new Set(S.board.map((n,i)=>S.drawn.includes(n)?i:-1).filter(i=>i>=0));return lines().filter(l=>l.every(i=>op.has(i)));}
const btn=(label,go,primary,extra='')=>`<div class="stButton"><button data-go="${go}" ${primary?'data-testid="stBaseButton-primary"':'data-testid="stBaseButton-secondary"'} ${extra}>${label}</button></div>`;
const title=(t,d)=>`<div class="ptitle">${t}</div><div class="pdesc">${d}</div>`;
function game(){
  const d=done(), lc=new Set(d.flat()), last=S.drawn[S.drawn.length-1], fin=S.drawn.length>=MAX, nick=S.nick.trim();
  const cells=S.board.map((n,i)=>`<div class="cell${S.drawn.includes(n)?' on':''}${lc.has(i)?' line':''}${n===last?' new':''}">${n}</div>`).join('');
  const won=REWARDS.filter(r=>d.length>=r[0]);
  let res='';
  if(won.length&&nick){const w=won[won.length-1];res=`<div class="result">${w[1]} ${esc(nick)}님, ${w[2]} 달성!<br>선물: ${w[3]}</div>`;}
  else if(fin&&nick){res='<div class="result">아쉽게도 이번에는 빙고가 없어요. 다시 도전해 보세요!</div>';}
  return `<div class="ptitle2">🎲 선물빙고</div>
  <div class="stTextInput"><label for="nick">닉네임</label><input id="nick" maxlength="20" placeholder="이벤트에서 사용할 닉네임" autocomplete="off" value="${esc(S.nick)}"></div>
  <div class="stats"><div class="stat">뽑은 횟수 ${S.drawn.length}/${MAX}</div><div class="stat">빙고 ${d.length}줄</div></div>
  <div class="board">${cells}</div>
  <div data-testid="stHorizontalBlock"><div data-testid="stColumn"><div class="stButton"><button id="draw" data-testid="stBaseButton-primary" ${(!nick||fin)?'disabled':''}>🎲 숫자 뽑기</button></div></div><div data-testid="stColumn"><div class="stButton"><button id="reset" data-testid="stBaseButton-secondary">다시 하기</button></div></div></div>
  ${nick?'':'<div class="caption" id="cap">닉네임을 입력하면 숫자를 뽑을 수 있어요.</div>'}${res}`;
}
function panel(v){
  if(v==='guide') return title('이벤트 안내','세 단계로 간단하게 참여해요')+`<div class="cards">${STEPS.map((s,i)=>`<div class="card"><div class="ico">${s[0]}</div><div class="name">${i+1}. ${s[1]}</div><div class="text">${s[2]}</div></div>`).join('')}</div>`+game();
  if(v==='gifts'){const n=done().length;return title('선물 목록','빙고 줄 수에 따라 받을 수 있는 선물이에요')+`<div class="cards">${REWARDS.map(r=>{const g=n>=r[0];return `<div class="card${g?' done':''}">${g?'<div class="badge">달성!</div>':''}<div class="ico">${r[1]}</div><div class="name">${r[2]}</div><div class="text">${r[3]}</div></div>`}).join('')}</div>`+btn('🎲 빙고 하러 가기','guide',true);}
  return title('유의사항','참여 전에 꼭 확인해 주세요')+`<ul class="notice">${NOTICES.map(t=>`<li>${t}</li>`).join('')}</ul>`;
}
function render(anim){
  const v=S.view, app=document.getElementById('app');
  document.documentElement.classList.toggle('home',v==='home');
  app.classList.toggle('noanim',!anim);
  if(v==='home'){
    app.innerHTML=`<div data-testid="stVerticalBlock" class="st-key-hero"><div class="spacer"></div><div class="tagline">${TAGLINE}</div>
    <div data-testid="stVerticalBlock" class="st-key-herobtns"><div data-testid="stHorizontalBlock"><div data-testid="stColumn">${btn('이벤트 안내','guide',true)}</div><div data-testid="stColumn">${btn('선물 목록','gifts',false)}</div><div data-testid="stColumn">${btn('유의사항 확인','notice',false)}</div></div></div></div>`;
  } else {
    app.innerHTML=`<div class="dim"></div><div data-testid="stVerticalBlock" class="st-key-tabs"><div data-testid="stHorizontalBlock">${TABS.map(t=>`<div data-testid="stColumn">${btn(t[1],t[0],t[0]===v)}</div>`).join('')}</div></div>
    <div data-testid="stVerticalBlock" class="st-key-panel_${v}">${panel(v)}</div><div class="footer">🎄 SongEmoji Christmas</div>`;
  }
  window.scrollTo(0,0);
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b||b.disabled) return;
  if(b.dataset.go){S.view=b.dataset.go;render(true);}
  else if(b.id==='draw'){const left=S.board.filter(n=>!S.drawn.includes(n));if(left.length&&S.drawn.length<MAX){S.drawn.push(left[Math.floor(Math.random()*left.length)]);const y=scrollY;render(false);scrollTo(0,y);}}
  else if(b.id==='reset'){newGame();const y=scrollY;render(false);scrollTo(0,y);}
});
document.addEventListener('input',e=>{
  if(e.target.id!=='nick') return; S.nick=e.target.value;
  const d=document.getElementById('draw'); if(d) d.disabled=!S.nick.trim()||S.drawn.length>=MAX;
  const c=document.getElementById('cap'); if(c) c.style.display=S.nick.trim()?'none':'block';
});
newGame(); render(true);
</script><script>
(function () {
  var SRC = '__SRC__';
  var a = null;
  if (SRC) {
    a = document.createElement('audio');
    a.id = 'sg-bgm'; a.loop = true; a.preload = 'auto'; a.volume = __VOL__;
    a.src = SRC;
    document.body.appendChild(a);
  }

  var b = document.createElement('button');
  b.id = 'sg-bgm-btn'; b.type = 'button';
  b.title = '배경음악 켜기/끄기';
  b.setAttribute('aria-label', '배경음악 켜기/끄기');
  b.style.cssText = 'position:fixed;top:14px;right:14px;z-index:2147483000;width:48px;height:48px;' +
    'border-radius:50%;border:3px solid #8e2a3a;background:#fff1dc;font-size:22px;line-height:1;' +
    'cursor:pointer;box-shadow:0 4px 0 #8e2a3a;padding:0;';
  document.body.appendChild(b);

  var tip = document.createElement('div');
  tip.id = 'sg-bgm-tip';
  tip.style.cssText = 'position:fixed;top:72px;right:14px;z-index:2147483000;display:none;' +
    'background:#fff1dc;color:#8e2a3a;border:3px solid #8e2a3a;border-radius:14px;' +
    'padding:6px 12px;font-size:14px;font-family:Jua,sans-serif;box-shadow:0 3px 0 #8e2a3a;';
  document.body.appendChild(tip);
  var tipTimer = null;
  function showTip(msg) {
    tip.textContent = msg; tip.style.display = 'block';
    clearTimeout(tipTimer);
    tipTimer = setTimeout(function () { tip.style.display = 'none'; }, 2600);
  }

  var off = false;   // 사용자가 직접 끈 경우에는 다시 자동으로 켜지지 않아요
  function sync() { b.textContent = (a && !a.paused) ? '\uD83D\uDD0A' : '\uD83D\uDD07'; }
  function start() {
    if (!a || off || !a.paused) return;
    var p = a.play();
    if (p && p.catch) p.catch(function () {});
  }

  b.addEventListener('click', function () {
    if (!a) { showTip('배경음악 파일이 아직 없어요'); return; }
    if (a.paused) { off = false; start(); } else { off = true; a.pause(); }
  });

  if (a) {
    a.addEventListener('play', sync);
    a.addEventListener('pause', sync);
    // 1) 들어오자마자 바로 재생 시도
    start();
    // 2) 브라우저가 막으면, 화면을 처음 누르거나 키를 누르는 순간 바로 재생
    ['pointerdown', 'touchstart', 'keydown', 'click'].forEach(function (ev) {
      document.addEventListener(ev, function (e) {
        if (e.target && e.target.closest && e.target.closest('#sg-bgm-btn')) return;
        start();
      }, true);
    });
  }
  sync();
})();
</script></body></html>"""


def build_page() -> str:
    poster = load_data("POSTER_B64", "bg.webp")
    music = load_data("MUSIC_B64", "music.mp3")

    config = {
        "grid": GRID,
        "maxDraws": MAX_DRAWS,
        "tagline": TAGLINE,
        "rewards": [list(r) for r in REWARDS],
        "steps": [list(s) for s in STEPS],
        "notices": NOTICES,
    }
    bg = f'url("data:image/webp;base64,{poster}")' if poster else FALLBACK_BG
    src = f"data:audio/mpeg;base64,{music}" if music else ""

    return (
        TEMPLATE.replace("__BG__", bg)
        .replace("__GRID__", str(GRID))
        .replace("__CONFIG__", json.dumps(config, ensure_ascii=False))
        .replace("__VOL__", str(MUSIC_VOLUME))
        .replace("__SRC__", src)
    )


# 스트림릿 기본 화면을 숨기고, 위 화면이 브라우저 전체를 꽉 채우도록 해요
st.markdown(
    """
<style>
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    overflow: hidden !important; background: #fdeee2 !important;
}
.block-container, [data-testid="stMainBlockContainer"] {
    padding: 0 !important; max-width: 100% !important;
}
iframe {
    position: fixed !important; top: 0; left: 0;
    width: 100vw !important; height: 100vh !important; height: 100dvh !important;
    border: 0 !important; z-index: 999;
}
</style>
""",
    unsafe_allow_html=True,
)

components.html(build_page(), height=800, scrolling=False)
