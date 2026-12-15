import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

W = Path('/home/nako/matsuo/AIE2026/lecture-ai-engineering-2026/lectures/09/work')
ANSWERS = W / 'hw_answers'
RAW = W / 'hw_raw'
ANSWERS.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

QUESTIONS = [
    'AIエンジニアリングの5つの工程を教えてください。',
    '宿題の「3レベル」とは何ですか？',
    'LoRAとは何ですか？',
    'LoRAとQLoRAの違いは何ですか？',
    'ハルシネーションとは何ですか？どう対処しますか？',
    '第3回のエージェントの「ループ」とは何ですか？',
    'MCPとは何の略で、何をするための仕組みですか？',
    'MCPサーバーをエージェントにつなぐ方法は何種類ありますか？',
    'チャンクとは何ですか？',
    '第5回の検索で、質問に関連するページを取得する仕組みを何と呼びますか？',
    'Terraform で変更計画を確認するコマンドは何ですか？',
    'Lambda の Blue/Green で、一部の利用だけ新しい版に流すことを何と呼びますか？',
    '第8回の品質ゲートの段階0と段階1の違いは何ですか？',
    '第8回の退行判定のルールには何がありますか？',
    '429エラーが出たときはどうすればよいですか？',
    '宿題の締切はいつまでですか？',
    '宿題の提出先（PR の base repository）はどこですか？',
    'どの場合に宿題が「完了」になりますか？',
    'モックモードで起動したときは何を確認しますか？',
    '「退行」が起きたとはどういう状態ですか？',
]

MAX_TRIES = 3
WAIT_SECONDS = 60
PACE_SECONDS = 31


def send(question: str, token: str) -> str:
    payload = json.dumps({'message': question, 'request_token': token}).encode('utf-8')
    req = urllib.request.Request(
        'http://localhost:8001/v1/chat',
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST')
    with urllib.request.urlopen(req, timeout=180) as response:
        return response.read().decode('utf-8')


def main() -> None:
    start_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    for i, question in enumerate(QUESTIONS[start_idx - 1:], start=start_idx):
        num = f'{i:02d}'
        answer_path = ANSWERS / f'q{num}.txt'
        if answer_path.exists() and answer_path.stat().st_size > 50:
            print(f'[{num}] 既に送信済み。スキップ', flush=True)
            continue
        raw_path = RAW / f'q{num}.txt'
        token = str(uuid.uuid4())
        ok = False
        for attempt in range(1, MAX_TRIES + 1):
            try:
                body = send(question, token)
                ok = True
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and attempt < MAX_TRIES:
                    print(f'[{num}] HTTP {e.code}。{WAIT_SECONDS} 秒待って再送（{attempt}/{MAX_TRIES - 1}）', flush=True)
                    time.sleep(WAIT_SECONDS)
                else:
                    print(f'[{num}] HTTP {e.code} で失敗', flush=True)
                    break
            except urllib.error.URLError as e:
                print(f'[{num}] 接続エラー: {e.reason}', flush=True)
                break
        if ok:
            raw_path.write_text(body, encoding='utf-8')
            events = []
            for line in body.splitlines():
                line = line.strip()
                if line.startswith('data: '):
                    try:
                        events.append(json.loads(line[6:]))
                    except json.JSONDecodeError:
                        pass
            deltas = [ev.get('delta', '') for ev in events if ev.get('type') == 'text-delta']
            answer_path.write_text(''.join(deltas), encoding='utf-8')
            print(f'[{num}] OK（text-delta {len(deltas)} 件・応答 {len(body)} 文字）: {question[:24]}…', flush=True)
        else:
            print(f'[{num}] 失敗（スキップ）', flush=True)
        time.sleep(PACE_SECONDS)


if __name__ == '__main__':
    main()
