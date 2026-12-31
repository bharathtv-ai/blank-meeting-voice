"""Turns a finished script into a day of the site. Run it in this folder, after setup.sh:

python3 add_day.py NAME DATE            records cases/NAME.py (4 to 5 minutes) and puts it on DATE
python3 add_day.py NAME DATE --recorded takes the recording that build_case.py has already put into out/
python3 add_day.py NAME DATE --text     only the texts changed around it (new words, readings, meanings): no new recording

It writes public/days/DATE.json and DATE.mp3, the line in public/days.json, new work words, furigana and gloss.json.
Nothing goes live until it is pushed to main. On the live site a day shows when it begins in Japan (8:30 pm the evening before in India).
"""
import json,re,runpy,shutil,subprocess,sys
from pathlib import Path
name,date=sys.argv[1:3];P=Path('../public');case=f'cases/{name}.py'
assert re.fullmatch(r'\d{4}-\d\d-\d\d',date),'the date looks like 2027-01-01'
run=lambda *a:subprocess.run([sys.executable,*map(str,a)],check=True)
C=runpy.run_path(case)['CASE']
if '--text' not in sys.argv:
  Path('out').mkdir(exist_ok=True)
  if '--recorded' not in sys.argv:run('build_case.py',case,'out')
  for x in('json','mp3'):shutil.copy(f"out/{C['id']}.{x}",P/f'days/{date}.{x}')
days=[d for d in json.loads((P/'days.json').read_text()) if d['date']!=date]+[dict(date=date,title=C['title'],job=C['job'])]
(P/'days.json').write_text('[\n'+',\n'.join(json.dumps(d,ensure_ascii=False) for d in sorted(days,key=lambda d:d['date']))+'\n]\n')
run('build_words.py',P);run('furigana.py',P/f'days/{date}.json');print()
json.dump([l.split('|') for l in Path('gloss.txt').read_text().splitlines()],open(P/'gloss.json','w'),ensure_ascii=False,indent=0)
run('cover.py',case);print(f'\n{date} is ready: {C["title"]}. Check the readings above, then play it: node speak_local.js')
