"""
Tic-Tac-Toe AI — Minimax + Alpha-Beta Pruning
Flask web app — runs on http://127.0.0.1:5000
Install: pip3 install flask
Run:     python3 tictactoe_web.py
"""

from flask import Flask, request, jsonify
import math, threading, time, webbrowser, random

app = Flask(__name__)

WINS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def check_winner(b):
    for a,c,e in WINS:
        if b[a] and b[a] == b[c] == b[e]:
            return b[a], [a,c,e]
    return None, None

def minimax(b, depth, is_max, alpha, beta, stats):
    stats['nodes'] += 1
    winner, _ = check_winner(b)
    if winner == 'O': return 10 - depth
    if winner == 'X': return depth - 10
    if all(c for c in b): return 0
    best = -math.inf if is_max else math.inf
    for i in range(9):
        if b[i]: continue
        b[i] = 'O' if is_max else 'X'
        val = minimax(b, depth+1, not is_max, alpha, beta, stats)
        b[i] = ''
        if is_max:
            best = max(best, val); alpha = max(alpha, best)
        else:
            best = min(best, val); beta  = min(beta, best)
        if beta <= alpha:
            stats['pruned'] += 1
            break
    return best

def best_move(board, difficulty):
    stats = {'nodes': 0, 'pruned': 0}
    empties = [i for i,v in enumerate(board) if not v]
    if not empties: return -1, stats
    if difficulty == 'easy':
        return random.choice(empties), stats
    best_val, move = -math.inf, -1
    for i in empties:
        board[i] = 'O'
        val = minimax(board, 0, False, -math.inf, math.inf, stats)
        board[i] = ''
        if val > best_val:
            best_val, move = val, i
    return move, stats

@app.route('/')
def index():
    return HTML_PAGE

@app.route('/move', methods=['POST'])
def move():
    data  = request.json
    board = data['board']
    diff  = data.get('difficulty', 'hard')
    mv, stats = best_move(board, diff)
    return jsonify({'move': mv, 'nodes': stats['nodes'], 'pruned': stats['pruned']})

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tic-Tac-Toe - Minimax AI</title>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: #f5f0e8;
  color: #3a3a3a;
  font-family: 'Courier New', Courier, monospace;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2.5rem 1rem 4rem;
}

#app {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  max-width: 440px;
}

/* header */
h1 {
  font-size: 2rem;
  font-weight: 900;
  letter-spacing: 5px;
  text-transform: uppercase;
  color: #4a4a4a;
  margin-bottom: 4px;
  text-align: center;
}
.subtitle {
  font-size: 0.6rem;
  letter-spacing: 2px;
  color: #a0998a;
  text-transform: uppercase;
  margin-bottom: 2rem;
  text-align: center;
}

/* difficulty */
.diff-row {
  display: flex;
  background: #eae4d8;
  border: 1px solid #cdc7bb;
  border-radius: 10px;
  padding: 4px;
  margin-bottom: 1.4rem;
  gap: 4px;
}
.diff-btn {
  padding: 7px 22px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: #a0998a;
  font-family: 'Courier New', monospace;
  font-size: 0.68rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  cursor: pointer;
  transition: all 0.2s;
}
.diff-btn.active {
  background: #f5f0e8;
  color: #4a4a4a;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1);
}

/* status */
#status {
  width: 100%;
  text-align: center;
  padding: 11px 20px;
  border-radius: 10px;
  border: 1px solid #cdc7bb;
  background: #eae4d8;
  font-size: 0.7rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-bottom: 1.4rem;
  min-height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #5a5a5a;
  transition: border-color 0.3s, color 0.3s, background 0.3s;
}
#status.win-x  { border-color: #8a8a8a; color: #3a3a3a; background: #e0dbd0; }
#status.win-o  { border-color: #b0a898; color: #3a3a3a; background: #ddd8cc; }
#status.draw   { border-color: #c0b9ae; color: #6a6a6a; }

/* board */
.board-wrap {
  background: #eae4d8;
  border: 1px solid #cdc7bb;
  border-radius: 20px;
  padding: 16px;
  margin-bottom: 1.4rem;
  box-shadow: 0 4px 24px rgba(0,0,0,0.07);
}
.board {
  display: grid;
  grid-template-columns: repeat(3, 112px);
  grid-template-rows: repeat(3, 112px);
  gap: 8px;
}
.cell {
  background: #f5f0e8;
  border: 1px solid #cdc7bb;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.8rem;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.12s, background 0.15s, border-color 0.15s;
  user-select: none;
  color: #c5bfb5;
}
.cell:hover:not(.taken) {
  background: #ede7db;
  border-color: #b8b2a6;
  transform: scale(0.95);
}
.cell.x { color: #5a5a5a; cursor: default; }
.cell.o { color: #9a9490; cursor: default; }
.cell.win-cell {
  background: #e0dbd0;
  border-color: #8a8a8a;
  box-shadow: inset 0 0 0 2px #8a8a8a;
}
.cell.pop { animation: pop 0.22s ease; }
@keyframes pop {
  0%   { transform: scale(0.65); }
  65%  { transform: scale(1.06); }
  100% { transform: scale(1); }
}

/* stats */
.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  width: 100%;
  margin-bottom: 1.4rem;
}
.stat {
  background: #eae4d8;
  border: 1px solid #cdc7bb;
  border-radius: 12px;
  padding: 13px 8px;
  text-align: center;
}
.stat-val {
  font-size: 1.4rem;
  font-weight: 700;
  color: #4a4a4a;
  margin-bottom: 4px;
  line-height: 1;
}
.stat-lbl {
  font-size: 0.52rem;
  color: #a0998a;
  letter-spacing: 2px;
  text-transform: uppercase;
}

/* buttons */
.btn-row { display: flex; gap: 10px; margin-bottom: 1.8rem; }
.btn {
  padding: 10px 22px;
  border: 1px solid #cdc7bb;
  border-radius: 10px;
  background: #eae4d8;
  color: #5a5a5a;
  font-family: 'Courier New', monospace;
  font-size: 0.68rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  cursor: pointer;
  transition: all 0.2s;
}
.btn:hover {
  background: #e0dbd0;
  border-color: #b8b2a6;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.btn.primary {
  background: #4a4a4a;
  border-color: #4a4a4a;
  color: #f5f0e8;
}
.btn.primary:hover {
  background: #3a3a3a;
  border-color: #3a3a3a;
}

/* tree panel */
#tree-panel {
  display: none;
  width: 100%;
  background: #eae4d8;
  border: 1px solid #cdc7bb;
  border-radius: 14px;
  padding: 1.2rem;
}
#tree-panel h3 {
  font-size: 0.58rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: #a0998a;
  margin-bottom: 12px;
}
#tree-canvas {
  width: 100%;
  border-radius: 8px;
  background: #f5f0e8;
  border: 1px solid #cdc7bb;
  display: block;
}
.legend {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  margin-top: 10px;
  font-size: 0.55rem;
  color: #a0998a;
  letter-spacing: 1px;
  text-transform: uppercase;
}
.legend span { display: flex; align-items: center; gap: 5px; }
.dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.score-note {
  margin-top: 8px;
  font-size: 0.52rem;
  color: #b8b2a6;
  letter-spacing: 1px;
}

footer {
  margin-top: 2.5rem;
  font-size: 0.52rem;
  color: #c0b9ae;
  letter-spacing: 3px;
  text-transform: uppercase;
  text-align: center;
}
</style>
</head>
<body>
<div id="app">

  <h1>Tic-Tac-Toe</h1>
  <p class="subtitle">Minimax Algorithm &bull; Alpha-Beta Pruning &bull; AI Mini Project</p>

  <div class="diff-row">
    <button class="diff-btn" id="easy-btn" onclick="setDiff('easy')">Easy</button>
    <button class="diff-btn active" id="hard-btn" onclick="setDiff('hard')">Hard &mdash; Minimax</button>
  </div>

  <div id="status">Your turn &mdash; you are X</div>

  <div class="board-wrap">
    <div class="board" id="board"></div>
  </div>

  <div class="stats">
    <div class="stat">
      <div class="stat-val" id="s-moves">0</div>
      <div class="stat-lbl">Moves</div>
    </div>
    <div class="stat">
      <div class="stat-val" id="s-nodes">&mdash;</div>
      <div class="stat-lbl">Nodes</div>
    </div>
    <div class="stat">
      <div class="stat-val" id="s-prune">&mdash;</div>
      <div class="stat-lbl">Pruned</div>
    </div>
  </div>

  <div class="btn-row">
    <button class="btn primary" onclick="resetGame()">New Game</button>
    <button class="btn" id="tree-btn" onclick="toggleTree()">Show Tree</button>
  </div>

  <div id="tree-panel">
    <h3>Minimax Decision Tree &mdash; Last AI Move</h3>
    <canvas id="tree-canvas" height="220"></canvas>
    <div class="legend">
      <span><span class="dot" style="background:#7a7a7a"></span>MAX &mdash; AI (O)</span>
      <span><span class="dot" style="background:#b0a898"></span>MIN &mdash; Human (X)</span>
      <span><span class="dot" style="background:#d8d2c8"></span>Pruned</span>
    </div>
    <p class="score-note">Score: +10 AI wins &nbsp;|&nbsp; -10 Human wins &nbsp;|&nbsp; 0 Draw</p>
  </div>

  <footer>Flask &bull; Minimax &bull; Alpha-Beta Pruning &bull; AI Subject</footer>
</div>

<script>
const WINS=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
let board=Array(9).fill(''),gameOver=false,diff='hard';
let moveCount=0,lastNodes=0,lastPruned=0,treeVisible=false;
let treeNodes=[],nodesExp=0,nodesPrn=0;

function jsWin(b){for(const[a,c,e]of WINS)if(b[a]&&b[a]===b[c]&&b[a]===b[e])return b[a];return null;}
function jsMM(b,d,isMx,al,be,pid,mv){
  nodesExp++;
  const id=treeNodes.length,w=jsWin(b);
  let sc=null;
  if(w==='O')sc=10-d;else if(w==='X')sc=d-10;else if(b.every(c=>c))sc=0;
  if(sc!==null){treeNodes.push({id,parent:pid,score:sc,depth:d,isMax:isMx,pruned:false,move:mv});return sc;}
  let best=isMx?-Infinity:Infinity;
  for(let i=0;i<9;i++){
    if(b[i])continue;
    b[i]=isMx?'O':'X';
    const v=jsMM(b,d+1,!isMx,al,be,id,i);
    b[i]='';
    if(isMx){best=Math.max(best,v);al=Math.max(al,best);}
    else    {best=Math.min(best,v);be=Math.min(be,best);}
    if(be<=al){nodesPrn++;break;}
  }
  treeNodes.push({id,parent:pid,score:best,depth:d,isMax:isMx,pruned:false,move:mv});
  return best;
}
function buildTree(b){
  treeNodes=[];nodesExp=0;nodesPrn=0;
  for(let i=0;i<9;i++){if(b[i])continue;b[i]='O';jsMM(b,0,false,-Infinity,Infinity,-1,i);b[i]='';}
}

function checkWin(b){for(const[a,c,e]of WINS)if(b[a]&&b[a]===b[c]&&b[a]===b[e])return{w:b[a],combo:[a,c,e]};return null;}
function setStatus(msg,cls=''){const el=document.getElementById('status');el.textContent=msg;el.className=cls;}
function setDiff(d){
  diff=d;
  document.getElementById('easy-btn').classList.toggle('active',d==='easy');
  document.getElementById('hard-btn').classList.toggle('active',d==='hard');
  resetGame();
}
function updateStats(){
  document.getElementById('s-moves').textContent=moveCount;
  document.getElementById('s-nodes').textContent=lastNodes||'—';
  document.getElementById('s-prune').textContent=lastPruned||'—';
}

function renderBoard(){
  const el=document.getElementById('board');el.innerHTML='';
  board.forEach((v,i)=>{
    const d=document.createElement('div');
    d.className='cell'+(v?' taken '+v.toLowerCase():'');
    d.textContent=v==='X'?'X':v==='O'?'O':'';
    if(!v&&!gameOver)d.onclick=()=>humanMove(i);
    el.appendChild(d);
  });
}
function flash(idx){const c=document.querySelectorAll('.cell')[idx];c.classList.remove('pop');void c.offsetWidth;c.classList.add('pop');}
function hilite(combo){const cs=document.querySelectorAll('.cell');combo.forEach(i=>cs[i].classList.add('win-cell'));}

function humanMove(idx){
  if(gameOver||board[idx])return;
  board[idx]='X';moveCount++;renderBoard();flash(idx);
  const r=checkWin(board);
  if(r){gameOver=true;hilite(r.combo);setStatus('You win!','win-x');updateStats();return;}
  if(board.every(c=>c)){gameOver=true;setStatus('Draw!','draw');updateStats();return;}
  setStatus('AI thinking...');updateStats();
  setTimeout(aiMove,320);
}

function aiMove(){
  if(gameOver)return;
  if(diff==='hard')buildTree([...board]);
  fetch('/move',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({board,difficulty:diff})})
  .then(r=>r.json()).then(data=>{
    const mv=data.move;if(mv===-1)return;
    board[mv]='O';moveCount++;lastNodes=data.nodes;lastPruned=data.pruned;
    renderBoard();flash(mv);
    const r=checkWin(board);
    if(r){gameOver=true;hilite(r.combo);setStatus('AI wins!','win-o');}
    else if(board.every(c=>c)){gameOver=true;setStatus('Draw!','draw');}
    else setStatus('Your turn — you are X');
    updateStats();if(treeVisible)drawTree();
  });
}

function resetGame(){
  board=Array(9).fill('');gameOver=false;moveCount=0;lastNodes=0;lastPruned=0;treeNodes=[];
  renderBoard();setStatus('Your turn — you are X');updateStats();
  const c=document.getElementById('tree-canvas');c.getContext('2d').clearRect(0,0,c.width,c.height);
}

function toggleTree(){
  treeVisible=!treeVisible;
  document.getElementById('tree-panel').style.display=treeVisible?'block':'none';
  document.getElementById('tree-btn').textContent=treeVisible?'Hide Tree':'Show Tree';
  if(treeVisible)drawTree();
}

function drawTree(){
  const canvas=document.getElementById('tree-canvas');
  const W=canvas.offsetWidth||380;canvas.width=W;
  const nodes=treeNodes.slice(0,200);if(!nodes.length)return;
  const byD={};nodes.forEach(n=>{(byD[n.depth]=byD[n.depth]||[]).push(n);});
  const maxD=Math.max(...Object.keys(byD).map(Number));
  const LH=54,R=15,H=(maxD+2)*LH+20;canvas.height=H;
  const ctx=canvas.getContext('2d');ctx.clearRect(0,0,W,H);
  const pos={};
  Object.entries(byD).forEach(([depth,ns])=>{
    ns.forEach((n,idx)=>{pos[n.id]={x:(W/(ns.length+1))*(idx+1),y:22+Number(depth)*LH};});
  });
  nodes.forEach(n=>{
    if(n.parent!==-1&&pos[n.parent]&&pos[n.id]){
      const p=pos[n.parent],c=pos[n.id];
      ctx.beginPath();ctx.moveTo(p.x,p.y+R);ctx.lineTo(c.x,c.y-R);
      ctx.strokeStyle='#cdc7bb';ctx.lineWidth=1;ctx.stroke();
    }
  });
  nodes.forEach(n=>{
    if(!pos[n.id])return;
    const{x,y}=pos[n.id];
    const fill=n.pruned?'#d8d2c8':n.isMax?'#7a7a7a':'#b0a898';
    const txtCol='#f5f0e8';
    ctx.beginPath();ctx.arc(x,y,R,0,Math.PI*2);
    ctx.fillStyle=fill;ctx.fill();
    ctx.strokeStyle='#cdc7bb';ctx.lineWidth=0.5;ctx.stroke();
    ctx.font='bold 9px monospace';ctx.fillStyle=txtCol;
    ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(n.score!==null?n.score:'?',x,y);
  });
}

renderBoard();
</script>
</body>
</html>
"""

def open_browser():
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    print("\n" + "="*50)
    print("  TIC-TAC-TOE AI  |  Minimax + Alpha-Beta")
    print("="*50)
    print("  Open:  http://127.0.0.1:5000")
    print("  Stop:  Ctrl+C")
    print("="*50 + "\n")
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(debug=False, port=5000, host='127.0.0.1')
