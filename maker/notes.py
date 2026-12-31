"""What the learner knows before she speaks. When she only taps, the replies hold the facts. When she speaks, she needs them first.
sheet: read before Start. turns: shown at that turn, only where her answer needs a fact that nobody has said. The judge gets the same notes.
python3 notes.py writes public/notes.json"""
import json
N={
'2026-12-26':(['You are a bridge engineer. This is your first call with the client, Yamamoto. So introduce yourself.','There was a release yesterday.','You do not know the reason for any problem yet. You can promise to check.'],{1:['Say your name and a first greeting']}),
'2026-12-27':(['You built the new search screen. It is in the test environment.','The client, Kobayashi, may ask for changes.','You can give a rough estimate by Thursday.','You do not know yet if it can go live next Friday.'],{2:['You have not seen this bug before','You can check it right away']}),
'2026-12-28':(['You work at the IT support desk.','Unlocking an account takes about ten minutes.'],{2:['You need to know what she sees on the screen'],5:['Unlocked, after ten minutes']}),
'2026-12-29':(['Yesterday: you finished building the search API.','Today: you will write the tests.','Problem: you cannot get into the test environment.'],{}),
'2026-12-30':(['Your lead Kumar gives all the facts in English. Your job is to say them in Japanese.','Numbers will come fast. Tap Ask to hear them again.'],{2:['Regression tests: automated','They run on every build'],7:['3 bugs: fixed this week','1 bug: next release'],8:['300 regression tests','All passed'],10:['Acceptance test, in the test environment','By Friday next week'],11:['Ordinary staff are fine','You will send a simple guide'],12:['You need a screenshot','And the steps to repeat the bug'],13:['You start right away','Fixed the same day']}),
'2026-12-31':(['Testing is 3 days late. The client does not know it yet, and neither does your manager.','Since Monday, remote desktop to the client’s test environment does not connect.','Your VPN works. Remote desktop gives an authentication error.','If you can connect by tomorrow, you will meet the deadline.','You borrowed two phones for testing. One does not turn on.'],{1:['3 days behind schedule'],2:['Since Monday','Remote desktop to their test environment does not connect'],3:['Next time: tell them on the same day'],4:['VPN: works','Remote desktop: authentication error'],6:['Connected by tomorrow = deadline is fine'],7:['1 of the 2 borrowed phones does not start'],8:['You need the same model','Right after New Year'],9:['Meanwhile you prepare the test data']}),
}
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'public'
for d,(s,t) in N.items():
  n=len(json.loads((P/f'days/{d}.json').read_text())['steps']);assert all(1<=k<=n for k in t),d
missing=[d['date'] for d in json.loads((P/'days.json').read_text()) if d['date'] not in N]
(P/'notes.json').write_text(json.dumps({d:dict(sheet=s,turns=t) for d,(s,t) in N.items()},ensure_ascii=False,indent=0));print(len(N),'meetings with notes. Without:',missing or 'none')
