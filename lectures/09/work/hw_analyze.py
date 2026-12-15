import json
from collections import Counter
from pathlib import Path

RAW = Path('/home/nako/matsuo/AIE2026/lecture-ai-engineering-2026/lectures/09/work/hw_raw')
ANSWERS = Path('/home/nako/matsuo/AIE2026/lecture-ai-engineering-2026/lectures/09/work/hw_answers')

report = []
for n in range(1, 21):
    num = f'{n:02d}'
    raw_path = RAW / f'q{num}.txt'
    body = raw_path.read_text(encoding='utf-8')
    events = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith('data: '):
            try:
                events.append(json.loads(line[6:]))
            except json.JSONDecodeError:
                pass
    types = [ev.get('type', '?') for ev in events]
    errors = [ev for ev in events if ev.get('type') == 'error']
    deltas = ''.join(ev.get('delta', '') for ev in events if ev.get('type') == 'text-delta')
    # text-delta が無い場合、answer / reasoning-delta などで本文が来るか探す
    alt_text = ''.join(ev.get('delta', '') for ev in events if 'delta' in ev.get('type', ''))
    finish = [ev.get('reason', '') for ev in events if ev.get('type') == 'finish']
    tool_names = [ev.get('toolName', '') for ev in events if ev.get('type') == 'tool-input-start']
    report.append({
        'num': num,
        'types': dict(Counter(types)),
        'errors': [e.get('errorCode') for e in errors],
        'finish': finish,
        'tools': tool_names,
        'answer_chars': len(deltas),
        'answer_head': deltas[:80] if deltas else alt_text[:80],
        'answer_path': str(ANSWERS / f'q{num}.txt'),
    })

    # 抽出した本文を保存（text-delta が無ければ reasoning-delta など）
    if deltas:
        (ANSWERS / f'q{num}.txt').write_text(''.join(deltas), encoding='utf-8')
    elif alt_text and len(alt_text) > 50:
        (ANSWERS / f'q{num}.txt').write_text(alt_text, encoding='utf-8')

for r in report:
    print(f"q{r['num']}: errors={r['errors']} finish={r['finish']} answer_chars={r['answer_chars']} "
          f"tools={r['tools']} types={r['types']}")
