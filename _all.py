import sys, json, re
path='public/app.js'
s=open(path,encoding='utf-8').read()

# 1) Share rank button in leaderboard rendering
old = """function renderLeaderboard() {
  const wrap = $('leaderboardList');"""
# not sure exact; do later

# 2) Add prestige title helper
if "function getPrestigeTitle()" not in s:
    ins = r"""
function getPrestigeTitle() {
  const xp = state.user?.totalXp || 0;
  const done = Object.values(state.progress||{}).reduce((a,sk)=>a + Object.keys(sk||{}).length,0);
  const best = Number(localStorage.getItem('sq_rush_best')||0);
  if (best >= 200) return 'Deadeye';
  if (done >= 10) return 'Relentless';
  if (xp >= 500) return 'Vanguard';
  if (done >= 1) return 'Rookie';
  return 'Newcomer';
}
function getBadges() {
  const done = Object.values(state.progress||{}).reduce((a,sk)=>a + Object.keys(sk||{}).length,0);
  const best = Number(localStorage.getItem('sq_rush_best')||0);
  const badges=[];
  if (done>=1) badges.push({name:'First Win',icon:'◇'});
  if (done>=5) badges.push({name:'On Track',icon:'⬡'});
  if (done>=10) badges.push({name:'Relentless',icon:'⬢'});
  if (best>=100) badges.push({name:'Rush 100',icon:'⚡'});
  if (best>=200) badges.push({name:'Deadeye',icon:'◎'});
  const hour=new Date().getHours(); if (hour>=0 && hour<5) badges.push({name:'Night Owl',icon:'☾'});
  return badges;
}
"""
    s=s.replace("function getPrestigeTitle", "function getPrestigeTitle",1) # noop
    s=s.replace("function loadSettings() {", ins + "function loadSettings() {",1)
    print('prestige ok')

# 3) Add share rank to leaderboard view when rendered
if "function shareRank()" not in s:
    ins = r"""
async function shareRank() {
  const name = state.user?.username || 'Someone';
  const xp = state.user?.totalXp || 0;
  const lvl = state.user?.level || levelFromXp(xp);
  const title = getPrestigeTitle();
  const text = `I'm ${title} (${name}) on SkillQuest — Level ${lvl} with ${xp} XP. Can you beat my score? https://josefdawson.github.io/skill-quest/`;
  try { await navigator.clipboard.writeText(text); showToast('Rank copied to clipboard.'); }
  catch { prompt('Copy your rank:', text); }
}
"""
    s=s.replace("async function demoLogin() {", ins + "async function demoLogin() {",1)
    print('share ok')

# 4) show prestige in topbar user pill / home
# hook renderTopbar
if "getPrestigeTitle()" not in s.split("function renderTopbar")[1][:800] if "function renderTopbar" in s else "":
    s=s.replace("function renderTopbar() {", """function renderTopbar() {
  try {
    const el = document.getElementById('userPillName');
    if (el && state.user) el.textContent = state.user.username + ' · ' + getPrestigeTitle();
  } catch {}
""",1)
    print('topbar prestige ok')

# 5) add boss challenge button when skill completed
old = """  // lessons list (sequential unlock)"""
if old in s and "Boss Challenge" not in s:
    s=s.replace("""  $('lessonsPanelSub').textContent = done >= total && total > 0
    ? 'You completed every lesson in this skill. Nice work.'
    : 'Complete lessons to earn XP and level up.';""",
"""  $('lessonsPanelSub').textContent = done >= total && total > 0
    ? 'You completed every lesson in this skill. Boss Challenge unlocked.'
    : 'Complete lessons to earn XP and level up.';""")
    # add boss button after lessons list render
    s=s.replace("""  list.querySelectorAll('[data-lesson]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (btn.disabled) { showToast('Finish the previous lesson first to unlock this one.'); return; }
      const lesson = skill.lessons.find(l => l.id === btn.dataset.lesson);
      if (lesson) openLesson(skill, lesson);
    });
  });""",
"""  list.querySelectorAll('[data-lesson]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (btn.disabled) { showToast('Finish the previous lesson first to unlock this one.'); return; }
      const lesson = skill.lessons.find(l => l.id === btn.dataset.lesson);
      if (lesson) openLesson(skill, lesson);
    });
  });
  if (done >= total && total > 0) {
    const boss = document.createElement('div');
    boss.className = 'prize-card';
    boss.style.marginTop='16px';
    boss.innerHTML = `<div class="prize-card-top"><span class="prize-badge">⬡ Boss Challenge</span><span class="streak-reward">Badge reward</span></div><h4>Final test unlocked</h4><p>10-question mixed challenge from this skill. Beat it for a prestige badge.</p><div class="prize-claim"><button class="btn btn-primary btn-small" id="bossBtn">Start Boss Challenge</button> <button class="btn btn-outline btn-small" id="shareRankBtn">Share rank</button></div>`;
    list.insertAdjacentElement('afterend', boss);
    boss.querySelector('#bossBtn')?.addEventListener('click', ()=> startBossChallenge(skill));
    boss.querySelector('#shareRankBtn')?.addEventListener('click', shareRank);
  } else {
    const share = document.createElement('div');
    share.style.marginTop='12px';
    share.innerHTML = `<button class="btn btn-outline btn-small" id="shareRankBtn">Share rank</button>`;
    list.insertAdjacentElement('afterend', share);
    share.querySelector('#shareRankBtn')?.addEventListener('click', shareRank);
  }""")
    print('boss ui ok')

# 6) Boss challenge function
if "function startBossChallenge(" not in s:
    ins = r"""
function startBossChallenge(skill) {
  const pool=[];
  (skill.lessons||[]).forEach(lesson => (lesson.quiz||[]).forEach(q=>{ if(q && q.options) pool.push({skill,lesson,q}); }));
  if (pool.length < 5) { showToast('Not enough questions for boss challenge yet.'); return; }
  const picked = pool.sort(()=>Math.random()-0.5).slice(0,10);
  state.rush = { score:0, lives:3, streak:0, best:Number(localStorage.getItem('sq_rush_best')||0), pool:picked, boss:true, bossSkill:skill.name };
  renderRushQuestion();
}
"""
    s=s.replace("function startEndlessRush() {", ins + "function startEndlessRush() {",1)
    print('boss fn ok')

# 7) auto-advance in rush after answer (endless feed feel)
old = """      $('rushNextBtn').onclick = ()=>{ if (r.lives<=0){ body.innerHTML = `<div class="step-card step-card--active"><div class="step-content"><p class="eyebrow">Run complete</p><h2 class="step-title" style="font-size:2rem;">Score: ${r.score}</h2><p class="step-text">Personal best: ${r.best}. Run it back and beat your record.</p></div></div>`; footer.innerHTML = `<p class="modal-footer-note">Endless Rush</p><div class="modal-footer-actions"><button class="btn btn-outline" id="rushExitBtn2">Close</button><button class="btn btn-primary" id="rushAgainBtn">Play again</button></div>`; $('rushExitBtn2').onclick=()=>{closeLesson(); state.rush=null;}; $('rushAgainBtn').onclick=startEndlessRush; return; } renderRushQuestion(); };"""
if old in s:
    new = """      const nextFn = ()=>{ if (r.lives<=0){ const title = r.boss ? 'Boss Challenge complete' : 'Run complete'; const badge = (r.boss && r.score>=70) ? '<p class="level-up-note">Badge unlocked: <strong>Deadeye</strong></p>' : ''; body.innerHTML = `<div class="step-card step-card--active"><div class="step-content"><p class="eyebrow">${title}</p><h2 class="step-title" style="font-size:2rem;">Score: ${r.score}</h2><p class="step-text">Personal best: ${r.best}. ${r.boss ? 'You finished the boss challenge.' : 'Run it back and beat your record.'}</p>${badge}</div></div>`; footer.innerHTML = `<p class="modal-footer-note">${r.boss? (r.bossSkill||'Skill')+' boss':'Endless Rush'}</p><div class="modal-footer-actions"><button class="btn btn-outline" id="rushExitBtn2">Close</button><button class="btn btn-primary" id="rushAgainBtn">Play again</button></div>`; $('rushExitBtn2').onclick=()=>{closeLesson(); state.rush=null;}; $('rushAgainBtn').onclick=()=>{ if(r.boss && r.bossSkill){ const sk=SKILLS.find(x=>x.name===r.bossSkill); if(sk) return startBossChallenge(sk);} startEndlessRush(); }; return; } renderRushQuestion(); };
      $('rushNextBtn').onclick = nextFn;
      if (correct && r.lives>0 && state.settings?.effects !== false) { setTimeout(()=>{ if(document.getElementById('rushNextBtn')) nextFn(); }, 650); }"""
    s=s.replace(old,new)
    print('auto advance ok')
else:
    print('auto advance not found')

# 8) combo timer drain in rush (simple)
if "function startRushTimer()" not in s:
    ins = r"""
function startRushTimer() {
  clearInterval(state.comboTimer);
  if (!state.rush || state.settings?.hype === false) return;
  let t = 100;
  const bar = document.getElementById('rivalFill');
  state.comboTimer = setInterval(()=>{
    if (!state.rush) { clearInterval(state.comboTimer); return; }
    t -= 2;
    if (bar) bar.style.width = Math.max(0,t) + '%';
    if (t <= 0) { state.rush.streak = 0; t = 100; const hb=document.getElementById('hypeBubble'); if(hb) hb.innerHTML = '<strong>RESET</strong> · Combo drained. Answer fast.'; }
  }, 200);
}
"""
    s=s.replace("function startEndlessRush() {", ins + "function startEndlessRush() {",1)
    # start timer when rush starts
    s=s.replace("state.rush = { score:0, lives:3, streak:0, best: Number(localStorage.getItem('sq_rush_best')||0), pool };", "state.rush = { score:0, lives:3, streak:0, best: Number(localStorage.getItem('sq_rush_best')||0), pool }; startRushTimer();")
    print('timer ok')

open(path,'w',encoding='utf-8').write(s)
print('done')
