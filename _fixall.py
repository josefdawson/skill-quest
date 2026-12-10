import re, json
path='public/app.js'
s=open(path,encoding='utf-8').read()

CODE_SKILLS = {'web-dev','python','javascript','html-css','sql','git-github','linux-basics','java-basics','csharp-basics','typescript','react-basics','nodejs-basics','docker-basics','kubernetes-basics','cloud-computing','cybersecurity','algorithms','data-structures','devops-basics','game-dev','ai-ml-basics','php-basics','rust-basics','go-basics'}
MUSIC_SKILLS = {'guitar','piano','singing','music-production','music-theory'}
LANG_SKILLS = {'spanish','french','japanese','english-grammar'}
ART_SKILLS = {'drawing','photography','graphic-design','video-editing','ui-ux','animation','creative-writing'}
TRADING_SKILLS = {'finance','investing'}

CURRICULA = {
'sql':[('What SQL is and why it matters','What databases are and where SQL fits','concept'),('Tables, rows, and columns','How data is organized in a database','concept'),('SELECT basics','Read data from a table','code'),('Choosing specific columns','Select only the fields you need','code'),('WHERE filters','Return only matching rows','code'),('AND, OR, NOT','Combine filter conditions','code'),('Sorting with ORDER BY','Sort results clearly','code'),('LIMIT','Return only a few rows','code'),('DISTINCT','Remove duplicate values','code'),('COUNT, SUM, AVG','Summarize numbers','code'),('GROUP BY','Group rows to summarize them','code'),('HAVING','Filter grouped results','code'),('INSERT INTO','Add new data','code'),('UPDATE safely','Change existing rows','code'),('DELETE safely','Remove rows without accidents','code'),('CREATE TABLE','Make a simple table','code'),('Primary keys','Identify each row uniquely','concept'),('INNER JOIN','Combine matching rows from two tables','code'),('LEFT JOIN','Keep all rows from the left table','code'),('NULL values','Handle missing data','code'),('Common SQL mistakes','Avoid the traps beginners hit','concept'),('Build a mini report','Use SELECT, WHERE, GROUP BY together','code')],
'web-dev':[('HTML: The skeleton of a page','Tags, elements, and page structure','code'),('CSS: Style with intention','Selectors, properties, and styling','code'),('Flexbox layout','Align and arrange elements','code'),('JavaScript basics','Make pages interactive','code'),('Responsive design','Make it work on any screen','code'),('Forms and inputs','Collect user input','code'),('Links, images, and media','Add content and navigation','code'),('Box model','Margin, padding, border, content','code'),('CSS Grid basics','Two-dimensional layouts','code'),('DOM basics','Select and change elements','code'),('Events','Handle clicks and input','code'),('Functions in JS','Reusable logic','code'),('Arrays and loops in JS','Work with lists','code'),('Fetch and APIs','Get data from servers','code'),('Accessibility basics','Make pages usable for everyone','concept'),('DevTools debugging','Find and fix issues','code'),('Responsive images','Images that fit any screen','code'),('Simple animations','Motion with CSS','code'),('Project structure','Organize files cleanly','concept'),('Publishing basics','Put a site online','concept'),('Mini project','Build a small interactive page','code'),('Project polish','Improve and test your page','practice')],
'python':[('Variables & values','Store and use data','code'),('Conditions (if/else)','Make decisions in code','code'),('Loops','Repeat smartly','code'),('Functions','Reusable building blocks','code'),('Lists & dictionaries','Store collections of data','code'),('Strings','Work with text','code'),('User input','Get input from a user','code'),('Return values','Get results from functions','code'),('Modules and imports','Use built-in tools','code'),('Reading files','Load data from a file','code'),('Writing files','Save results','code'),('Error handling','Handle errors with try/except','code'),('List comprehensions','Compact loops','code'),('Debugging','Find and fix bugs','code'),('Tuples and sets','More data structures','code'),('Working with dates/numbers','Useful built-ins','code'),('Mini project: calculator','Build a small program','code'),('Mini project: to-do list','Store and show tasks','code'),('Mini project: number game','Use loops and conditions','code'),('Code style basics','Write clean Python','concept'),('Testing your code','Check that it works','code'),('Final project plan','Plan your own Python project','practice')],
'guitar':[('Your first open chords','Learn G, D, and C shapes','music'),('Strumming patterns','Keep a steady groove','music'),('Switching chords smoothly','Clean transitions','music'),('Tuning your guitar','Get in tune before playing','music'),('Reading chord charts','Understand chord diagrams','music'),('Down-up strumming','Build a steady pattern','music'),('Simple fingerpicking','Pluck strings with control','music'),('The pentatonic scale','A useful scale pattern','music'),('Keeping time','Practice with a beat','music'),('Common chord progressions','Play songs faster','music'),('Capo basics','Change key easily','music'),('Rhythm and timing','Count and stay steady','music'),('Hammer-ons and pull-offs','Simple embellishments','music'),('Palm muting','Control your sound','music'),('Playing with a song','Follow along','music'),('Ear training basics','Hear chord changes','music'),('Writing a simple riff','Make your own idea','music'),('Practice routine','Build consistency','music'),('Dynamics and feel','Play softly/loudly with control','music'),('Song structure','Verse, chorus, bridge','concept'),('Performance confidence','Play for someone','music'),('Your first song','Put chords and rhythm together','music')],
'spanish':[('Greetings & basics','Say hello and introduce yourself','language'),('Numbers 1–20','Count and use numbers','language'),('Common phrases','Everyday useful phrases','language'),('Colors and objects','Name everyday things','language'),('Food & ordering','Order food and drinks','language'),('At the cafe','Practice a real order','language'),('Directions','Ask where something is','language'),('Days and time','Talk about when','language'),('Family and people','Describe people simply','language'),('Shopping basics','Prices and sizes','language'),('Weather and small talk','Simple conversation','language'),('Likes and dislikes','Say what you like','language'),('Present tense basics','Simple verb forms','language'),('Questions','Ask who/what/where/when','language'),('At home','Common household words','language'),('Feelings','Say how you feel','language'),('Plans','Talk about what you will do','language'),('Travel phrases','Useful phrases on the go','language'),('Emergencies','Important phrases to know','language'),('Short conversation','Put phrases together','language'),('Pronunciation practice','Sound clearer','language'),('Mini speaking challenge','Introduce yourself confidently','language')],
'cooking':[('Knife skills & safety','Cut safely and confidently','practice'),('Food safety basics','Keep food clean and safe','practice'),('Measuring ingredients','Accuracy matters','practice'),('Seasoning and taste','Balance salt, acid, fat, heat','practice'),('Heat control','Use the right heat','practice'),('Sauces: the flavor multiplier','Simple sauces','practice'),('Eggs basics','Cook eggs confidently','practice'),('Pasta basics','Cook pasta properly','practice'),('Rice and grains','Simple staples','practice'),('Vegetables','Roast and sauté','practice'),('Proteins basics','Cook meat/fish/tofu simply','practice'),('Soups and one-pot meals','Build a simple meal','practice'),('Baking basics','Ratios and timing','practice'),('Meal prep','Plan ahead','practice'),('Shopping smart','Buy what you need','practice'),('Plating simply','Make food look good','practice'),('Fixing mistakes','Rescue common problems','practice'),('Cooking for others','Time a full meal','practice'),('Flavor combinations','What goes with what','practice'),('Your signature dish','Practice one dish well','practice'),('Plan a simple meal','Put it all together','practice'),('Teach a recipe','Explain it step by step','practice')],
}

def generic_curriculum(skill):
    name=skill['name']; t=name.lower()
    return [(f'What {name} is',f'What {t} is and why people learn it','concept'),(f'Core concepts',f'The main ideas behind {t}','concept'),(f'Tools and setup',f'What you need to start with {t}','practice'),(f'Key terms',f'Important words used in {t}','concept'),(f'Your first basic action',f'Do a simple {t} task','practice'),(f'Step-by-step method',f'A reliable way to practice {t}','practice'),(f'Rules and best practices',f'What good {t} looks like','concept'),(f'Common mistakes',f'Beginner mistakes in {t} and how to avoid them','concept'),(f'Guided practice',f'Practice the basics with support','practice'),(f'Real-world example',f'How {t} is used in real life','concept'),(f'Planning your work',f'Plan before you start a {t} task','practice'),(f'Quality check',f'How to spot and fix problems','practice'),(f'Improving your result',f'Make your {t} work better','practice'),(f'Working efficiently',f'Simple habits that save time','concept'),(f'Intermediate technique',f'A slightly more advanced {t} skill','practice'),(f'Troubleshooting',f'What to do when it goes wrong','practice'),(f'Mini project',f'Apply {t} in a small project','practice'),(f'Review and feedback',f'Learn from what you did','concept'),(f'Consistency and habits',f'How to keep improving at {t}','concept'),(f'Next level goals',f'Where to go after basics','concept'),(f'Challenge',f'Test your {t} skills','practice'),(f'Final project plan',f'Plan your next real {t} project','practice')]

def get_curriculum(skill): return CURRICULA.get(skill['id'], generic_curriculum(skill))
def kind_of(skill):
    sid=skill['id']
    if sid in TRADING_SKILLS: return 'trading'
    if sid in CODE_SKILLS: return 'code'
    if sid in MUSIC_SKILLS: return 'music'
    if sid in LANG_SKILLS: return 'language'
    if sid in ART_SKILLS: return 'art'
    return 'general'
def rot(opts,ans,r):
    r=r%len(opts); return opts[r:]+opts[:r], (ans-r)%len(opts)
def code_for(skill,title,idx):
    sid=skill['id']; name=skill['name']
    if sid=='sql':
        ex=["SELECT * FROM customers;","SELECT name, email FROM customers;","SELECT * FROM orders WHERE total > 50;","SELECT * FROM products WHERE price < 20 AND in_stock = 1;","SELECT * FROM customers ORDER BY name ASC;","SELECT * FROM orders LIMIT 5;","SELECT DISTINCT city FROM customers;","SELECT COUNT(*) FROM orders;","SELECT city, COUNT(*) AS total FROM customers GROUP BY city;","SELECT city, COUNT(*) AS total FROM customers GROUP BY city HAVING COUNT(*) > 2;","INSERT INTO customers (name, email) VALUES ('Ava', 'ava@mail.com');","UPDATE customers SET city = 'Oslo' WHERE id = 1;","DELETE FROM orders WHERE id = 10;","CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL);","SELECT * FROM customers WHERE email IS NULL;","SELECT orders.id, customers.name FROM orders INNER JOIN customers ON orders.customer_id = customers.id;","SELECT customers.name, orders.id FROM customers LEFT JOIN orders ON orders.customer_id = customers.id;","SELECT category, SUM(total) AS revenue FROM orders GROUP BY category;","SELECT AVG(total) FROM orders;","SELECT * FROM orders WHERE status = 'paid' ORDER BY total DESC;","SELECT name FROM products ORDER BY price DESC LIMIT 3;","SELECT city, COUNT(*) FROM customers GROUP BY city ORDER BY COUNT(*) DESC;"]
        return ex[idx%len(ex)]
    if sid=='python':
        ex=["name = 'Ava'\nprint(name)","age = 20\nif age >= 18:\n    print('Adult')","for i in range(3):\n    print(i)","def greet(name):\n    return f'Hi {name}'","nums = [2,4,6]\nprint(sum(nums))","user = {'name':'Ava'}\nprint(user['name'])","text='hello'\nprint(text.upper())","try:\n    x=int('5')\nexcept ValueError:\n    print('Oops')"]
        return ex[idx%len(ex)]
    if sid=='web-dev':
        ex=["<h1>Hello</h1>\n<p>My first page.</p>",".card { padding: 16px; border-radius: 12px; }",".container { display:flex; gap:12px; }","const btn=document.querySelector('button');\nbtn.addEventListener('click',()=>alert('Hi'));","const items=['HTML','CSS','JS'];\nitems.forEach(i=>console.log(i));"]
        return ex[idx%len(ex)]
    return f"// {name} example: {title}"
def make_steps(skill,title,desc,idx):
    name=skill['name']; kind=kind_of(skill); sid=skill['id']
    steps=[f"<p><strong>{title}</strong> — {desc}. In {name}, this matters because it helps you do real tasks instead of just memorizing facts.</p>"]
    if kind=='code':
        ex=code_for(skill,title,idx).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        steps += [f"<p><strong>How it works:</strong> {desc}. Read the example and notice each part.</p>", f"<p><strong>Example:</strong></p><pre class=\"code-block\"><code>{ex}</code></pre>", "<p><strong>Try it yourself:</strong> Type the example, then change one value and predict the result.</p>", "<p><strong>Common mistake:</strong> small typos — read errors and compare to the example.</p>"]
    elif kind=='music':
        tip = "<p><strong>Guitar tip:</strong> Press just behind the fret and keep fingers curved. Strum/count 1-2-3-4.</p>" if sid=='guitar' else "<p><strong>Practice drill:</strong> 4 slow reps, then 4 normal-speed reps.</p>"
        steps += [f"<p><strong>How to do it:</strong> {desc}. Start slow, focus on clean sound and timing.</p>", tip, "<p><strong>Try it:</strong> Repeat 5 times slowly, then 5 times at normal speed. Say the count out loud.</p>", "<p><strong>Common mistake:</strong> rushing. Slow practice builds skill.</p>"]
    elif kind=='trading':
        steps += [f"<p><strong>How it works:</strong> {desc}. Use a plan, not emotions.</p>", "<p><strong>Example (paper trading):</strong> Start with $1,000 fake cash. Buy 4 shares at $50 ($200). If price rises to $55 value is $220 (+$20). If it falls to $45 value is $180 (-$20).</p>", "<p><strong>Try it:</strong> Decide buy/hold/sell and write one reason (risk, goal, diversification).</p>", "<p><strong>Common mistake:</strong> risking too much on one pick.</p>"]
    elif kind=='language':
        steps += [f"<p><strong>How it works:</strong> {desc}. Say it out loud and use it in a real situation.</p>", "<p><strong>Try it:</strong> Say the phrase/sentence 3 times, then make your own version.</p>", "<p><strong>Common mistake:</strong> only reading silently. Speaking helps it stick.</p>"]
    elif kind=='art':
        steps += [f"<p><strong>How to do it:</strong> {desc}. Focus on one clear choice at a time.</p>", "<p><strong>Try it:</strong> Make a quick 5-minute version. Done is better than perfect.</p>", "<p><strong>Common mistake:</strong> adding detail too early.</p>"]
    else:
        steps += [f"<p><strong>How to do it:</strong> {desc}. Break it into one small action.</p>", f"<p><strong>Example:</strong> Imagine a real situation where you need {name.lower()}.</p>", "<p><strong>Try it:</strong> Do that step now (or write it in one sentence), then improve it once.</p>", "<p><strong>Common mistake:</strong> trying to do everything at once.</p>"]
    steps.append(f"<p><strong>Quick check:</strong> Can you explain “{title}” in your own words?</p>")
    return steps

def make_quiz(skill,title,idx):
    name=skill['name']; kind=kind_of(skill); sid=skill['id']
    # More interactive question types mixed in (code typing / speak / trading / chord)
    if kind=='code':
        q1=(f"What is the goal of this {name} lesson?",[f"Understand and use “{title}” in real {name.lower()}","Memorize without trying","Avoid practice","Skip basics"],0)
        q2=("Type a simple example/keyword related to this lesson (any correct attempt counts as practice):", None, None) # will become typed
        q3=("What helps you improve most?",["Practice, review, and fix one thing at a time","Ignore mistakes","Only watch","Go too fast"],0)
    elif kind=='music':
        q1=(f"What matters most when practicing “{title}”?",["Slow, clean reps with steady timing","Speed first","Skipping basics","Never listening back"],0)
        q2=("Type the count you should say while playing/strumming (example: 1-2-3-4):", None, None)
        q3=("What helps you improve most?",["Practice, review, and fix one thing at a time","Ignore mistakes","Only watch","Go too fast"],0)
    elif kind=='trading':
        q1=("In paper trading, what should you do before buying?",["Have a plan (risk, goal, exit)","Guess randomly","Use all your cash on one pick","Panic buy"],0)
        q2=("If you buy 4 shares at $50 and price goes to $55, what is your profit? (type a number)", None, None)
        q3=("What helps most in trading practice?",["Review decisions and manage risk","Never review","Ignore losses","Bet everything"],0)
    elif kind=='language':
        q1=(f"What is the main point of “{title}”?",[f"Use {name.lower()} in a real, practical way","Memorize without using it","Avoid practice","Skip basics"],0)
        q2=("Type (or say) a short sentence/phrase you would use in real life:", None, None)
        q3=("What helps you improve most?",["Practice out loud and review","Only read silently","Never practice","Rush"],0)
    else:
        q1=(f"What is the main point of “{title}”?",[f"Use {name.lower()} in a real, practical way","Memorize without using it","Avoid practice","Skip basics"],0)
        q2=(f"Type one thing you would do to practice “{title}”:", None, None)
        q3=("What helps you improve most?",["Practice, review, and fix one thing at a time","Ignore mistakes","Only watch","Go too fast"],0)

    qs=[]
    # Q1 multiple choice
    opts,ans = rot(q1[1], q1[2], idx)
    qs.append({"q":q1[0],"options":opts,"answer":ans,"why":"A clear, practical approach helps you build real skill."})
    # Q2 interactive typed
    if kind=='trading':
        qs.append({"q":q2[0],"type":"input","answerText":"20","placeholder":"Type your answer (number)","why":"4 shares * ($55-$50) = $20 profit."})
    elif kind=='music':
        qs.append({"q":q2[0],"type":"input","answerText":"1-2-3-4","placeholder":"Type the count","why":"Counting keeps your timing steady."})
    elif kind=='code':
        qs.append({"q":q2[0],"type":"input","answerText":"","placeholder":"Type your code/answer here","why":"Typing it yourself builds real coding memory.","acceptAny":True})
    elif kind=='language':
        qs.append({"q":q2[0],"type":"input","answerText":"","placeholder":"Type a short sentence/phrase","why":"Using the language in a real sentence helps it stick.","acceptAny":True})
    else:
        qs.append({"q":q2[0],"type":"input","answerText":"","placeholder":"Type your answer","why":"Applying the idea makes it real.","acceptAny":True})
    # Q3 multiple choice
    opts3,ans3 = rot(q3[1], q3[2], idx+2)
    qs.append({"q":q3[0],"options":opts3,"answer":ans3,"why":"Small, consistent practice with review builds real skill."})
    return qs

def make_capstone(skill):
    name=skill['name']; kind=kind_of(skill); sid=skill['id']
    learn=[]
    learn.append(f"<p><strong>Capstone: put your {name} skills together.</strong> You finished the lessons — now use what you learned in a real mini challenge.</p>")
    if kind=='code':
        ex=code_for(skill,'Capstone',3).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        learn.append(f"<p><strong>Code challenge (type it):</strong></p><pre class=\"code-block\"><code>{ex}</code></pre><p><strong>Tasks:</strong> 1) Explain what it does. 2) Modify it. 3) Predict the result.</p>")
    elif kind=='trading':
        learn.append("<p><strong>Fake trading simulator (paper money):</strong> You start with <strong>$1,000</strong> fake cash.</p><ul><li>Buy 6 shares of <strong>SunnyCo</strong> at $50 ($300). Cash left: $700.</li><li>SunnyCo rises to $58 → shares worth $348 (+$48).</li><li>Buy 8 shares of <strong>BerryTech</strong> at $25 ($200). Cash left: $500.</li><li>BerryTech drops to $20 → shares worth $160 (-$40).</li></ul><p><strong>Your move:</strong> Hold, sell, or buy more? Write your reason.</p>")
    elif kind=='music':
        if sid=='guitar':
            learn.append("<p><strong>Chord practice:</strong> Play G - D - G - D. 4 strums each. Count <strong>1-2-3-4</strong> out loud. Keep it slow and clean.</p>")
        else:
            learn.append("<p><strong>Practice:</strong> Perform a 30-second pattern you learned. Repeat 3 times with steady timing and count out loud.</p>")
        learn.append("<p><strong>Teach it:</strong> Explain the steps to a total beginner.</p>")
    elif kind=='language':
        learn.append("<p><strong>Speaking challenge:</strong> Say a short real-life sentence/intro out loud (3 times). Then type your own version.</p>")
    elif sid=='public-speaking':
        learn.append("<p><strong>Speaking challenge:</strong> Give a 1-minute talk: hook, 2 points, close. Then teach the same idea to someone in simple words.</p>")
    else:
        learn.append(f"<p><strong>Practice challenge:</strong> Do a small real {name.lower()} task from start to finish.</p><p><strong>Teach it:</strong> Explain it in 3 clear steps.</p>")
    learn.append("<p><strong>Finish line:</strong> When you can do it and explain it, you’ve learned it.</p>")
    quiz=[
        {"q":f"Capstone check: how do you prove you learned {name}?","options":["Do it and explain it clearly","Only memorize","Skip practice","Guess"],"answer":0,"why":"Doing and explaining proves understanding."},
        {"q":"Type one thing you learned (short answer):","type":"input","answerText":"","placeholder":"Type your answer","why":"Reflection helps you remember.","acceptAny":True},
        {"q":"What is a smart next step?","options":["Practice with a small real project","Never use it again","Avoid feedback","Forget basics"],"answer":0,"why":"Real practice locks in the skill."},
    ]
    return {"id":"capstone-practice","title":"Capstone: Practice & Teach","desc":f"Apply everything you learned in {name} with a final challenge.","xp":180,"learn":learn,"quiz":quiz}

def build_lessons(skill):
    cur=get_curriculum(skill); lessons=[]
    for i,(title,desc,focus) in enumerate(cur[:22]):
        lid=re.sub(r'[^a-z0-9]+','-', (skill['id']+'-'+title.lower()).strip('-'))[:55].strip('-')+f"-{i+1}"
        lessons.append({"id":lid,"title":title,"desc":desc,"xp":60+(i%3)*10,"learn":make_steps(skill,title,desc,i),"quiz":make_quiz(skill,title,i)})
    lessons.append(make_capstone(skill)); return lessons

# 1) upgrade valid compact JSON skill lines
pattern = re.compile(r'^  (\{"id": "[^"]+", "category":.*\})(,?)\s*$', re.MULTILINE)
count=0
def repl(m):
    global count
    obj=json.loads(m.group(1))
    if 'lessons' not in obj: return m.group(0)
    obj['lessons']=build_lessons(obj); count+=1
    return '  '+json.dumps(obj,ensure_ascii=False)+m.group(2)
s2 = pattern.sub(repl, s)

# 2) replace the 5 original multi-line skills with JSON versions
orig_meta = {
  'web-dev':   {"id":"web-dev","category":"Tech & Coding","name":"Web Development","icon":"💻","color":"green","tagline":"Build the web","description":"Learn how websites are made, from structure and style to interactive behavior."},
  'spanish':   {"id":"spanish","category":"Language","name":"Spanish","icon":"🗣️","color":"gold","tagline":"Speak with confidence","description":"Learn everyday Spanish you can actually use — greetings, numbers, travel, and real conversations."},
  'python':    {"id":"python","category":"Tech & Coding","name":"Python","icon":"🐍","color":"blue","tagline":"Code with confidence","description":"A friendly first step into programming: variables, loops, functions, and real problem solving."},
  'guitar':    {"id":"guitar","category":"Music","name":"Guitar","icon":"🎸","color":"coral","tagline":"Play your first songs","description":"Learn chords, strumming, rhythm, and the building blocks to play real songs."},
  'cooking':   {"id":"cooking","category":"Life Skills","name":"Cooking","icon":"🍳","color":"coral","tagline":"Cook with confidence","description":"Practical kitchen skills, from knife work to full meals you will actually want to make."},
}
for sid, meta in orig_meta.items():
    m=re.search(r"\n  \{\n    id: '"+re.escape(sid)+r"',[\s\S]*?\n  \}(?=,\n  \{\n    id: '|\n\];)", s2)
    if not m:
        print('orig not found', sid); continue
    obj=dict(meta); obj['lessons']=build_lessons(obj)
    s2 = s2[:m.start()] + '\n  ' + json.dumps(obj, ensure_ascii=False) + (',' if s2[m.end():m.end()+1] or True else '') + s2[m.end():]
    # ensure comma before next skill
    # fix: if next char starts a new skill block we need comma
    # easier: normalize by adding comma; trailing comma before ] is ok in JS? in JS arrays yes.
    print('orig replaced', sid)

# 3) fix malformed compact lines (broken JSON) by replacing the broken block
lines=s2.split('\n')
new_lines=[]; i=0; fixed=0
while i < len(lines):
    line=lines[i]
    if line.startswith('  {"id": "') and '"category"' in line:
        candidate=line.rstrip()
        cand2=candidate[:-1] if candidate.endswith(',') else candidate
        try:
            json.loads(cand2)
            new_lines.append(line); i+=1; continue
        except Exception:
            # broken: capture id/meta from first line then skip until next valid skill start
            m_id=re.search(r'"id":\s*"([^"]+)"', line)
            m_name=re.search(r'"name":\s*"([^"]+)"', line)
            m_cat=re.search(r'"category":\s*"([^"]+)"', line)
            m_color=re.search(r'"color":\s*"([^"]+)"', line)
            m_tag=re.search(r'"tagline":\s*"([^"]+)"', line)
            m_desc=re.search(r'"description":\s*"([^"]*)', line)
            sid=m_id.group(1) if m_id else f"skill-{fixed}"
            meta={"id":sid,"category":m_cat.group(1) if m_cat else "General","name":m_name.group(1) if m_name else sid,"icon":"🎯","color":m_color.group(1) if m_color else "green","tagline":m_tag.group(1) if m_tag else f"Learn {sid}","description":(m_desc.group(1) if m_desc else f"Learn {sid}.")}
            # skip broken continuation lines conservatively
            j=i+1
            while j < len(lines):
                lj=lines[j]
                # stop at next skill line that is valid JSON or next original-skill block start or array end
                if lj.startswith('  {"id": "'):
                    cand=lj.rstrip(); cand=cand[:-1] if cand.endswith(',') else cand
                    try: json.loads(cand); break
                    except: j+=1; continue
                if lj.startswith("  {") and re.search(r"id:\s*'", lj): break
                if lj.strip()=='];': break
                # if it looks like a normal property of surrounding structure, stop
                if lj.startswith('];') or lj.startswith('const ') or lj.startswith('function '): break
                j+=1
            obj=dict(meta); obj['lessons']=build_lessons(obj)
            comma = ',' if (j < len(lines) and lines[j].strip() != '];') else ''
            new_lines.append('  '+json.dumps(obj,ensure_ascii=False)+comma)
            fixed+=1
            i=j
            continue
    new_lines.append(line); i+=1

s3='\n'.join(new_lines)

# sanity check
opens=s3.count('{')-s3.count('}')
bracks=s3.count('[')-s3.count(']')
print('replaced compact', count)
print('fixed broken', fixed)
print('brace diff', opens, 'bracket diff', bracks)
if abs(opens) > 5 or abs(bracks) > 5:
    print('ABORT: structure looks broken')
    raise SystemExit(1)
open(path,'w',encoding='utf-8').write(s3)
print('written', len(s3))
