# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`（`allowed_emails` に 1 アドレス。作成（add）のみ ✅）
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "yr8KS91rKOG5qhpSU52R/WVXcLel5qjRTdAml51NOro="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`（plan どおり 36 作成）
- STEP 4 の `cloudfront_distribution_id`：`E3M5YDW36S0JS9`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（`content-type: application/json`、`content-length: 26`。API Gateway が Cognito トークンを確かめて拒否。Lambda は呼ばれずログにも出ない ✅）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
Using model: us.amazon.nova-lite-v1:0
        Switching to the shared Bedrock role (temporary, for lecture 7): arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock
        Bedrock response: {"output": {"message": {"content": [{"text": "AIE2026は、東京工業大学の国際交流センターが提供する英語による授業で、日本の文化や社会について学ぶ機会を提供しています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 15, "outputTokens": 39, "totalTokens": 54, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
        REPORT RequestId: 116fc8c0-c731-4dba-a7cd-0b90507ddf50  Duration: 4651.28 ms    Billed Duration: 5000 ms        Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 347.94 ms
        Using model: us.amazon.nova-lite-v1:0
        Bedrock response: {"output": {"message": {"content": [{"text": "AIE2026は、AIエンジニア養成講座で、人工知能分野における実践的なスキルと知識を習得するためのプログラムです。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 15, "outputTokens": 43, "totalTokens": 58, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
        REPORT RequestId: 8a404f39-cc26-4575-9433-7ea4d8393640  Duration: 607.79 ms     Billed Duration: 608 ms Memory Size: 128 MB     Max Memory Used: 92 MB
```

- 気づき・疑問：
  - STEP 1 で、運営から配布された認証情報は **AWS 環境変数形式のキー**（`aws configure sso` の device code ログインではなく `.env` に `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `AWS_SESSION_TOKEN` / `AWS_DEFAULT_REGION=us-east-1` を設定）だった。`aws sts get-caller-identity` の `Account` は配布のアカウント ID と一致し、`Arn` には `AWSReservedSSO_Student_`（Identity Center の assumed role）が含まれていた（本マシンは Codespaces がないため、デバイスコードログインではなくキー方式で同じ確認をした）
  - STEP 1 の Bedrock テストでは **`ThrottlingException`（Too many tokens per day）** を観測 → problem.md のとおり STEP 2 へ進み、実際のアプリでは **`Switching to the shared Bedrock role` が自動で働いて回答が返った**（一時的な仕組みの動作をログで確認できた）
  - STEP 5 の画面操作（ブラウザでのログイン・質問）は、この環境では実行できないため **API/CLI で代替検証した**：Cognito ユーザーに `admin-set-user-password`（`--permanent`）で検証用パスワードを設定し、`pycognito`（SRP クライアント）で `ALLOW_USER_SRP_AUTH` のログインを実行して ID トークンを取得し、`Authorization` ヘッダー付き `curl` で質問した（画面と同じトークン検証の通し確認）。仮パスワードのメールは読めないが、`admin-set-user-password` の手順（うまくいかないときの表の RESEND と同じ admin API 系）で置き換えられた
  - 疑問: `aws cli v1` では `logs tail` が使えず、`filter-log-events --start-time` で代替した。v2 の `--cli-binary-format raw-in-base64-out` も発展2 で同様に書き換えた（詳細は宿題欄）

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：**基礎 → 実装 → 発展1 → 発展2** まで（発展2 は 2-1 自分での実施＋2-2 AI に行わせ・人の承認まで）
- やったこと：演習のデプロイをそのまま使い、基礎の記録 → 実装（`model_id` を `nova-micro` に変更して戻す）→ 発展1（LLM の接続先を Gemini API に変更して戻す）→ 発展2（エイリアス化 → Blue/Green のカナリア → 切り替え → 切り戻し → 緊急切り戻しの考察 → 2-2 で AI に同じ作業をさせて人の承認で進める）の順に実施した
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - **動作**（Lambda のログで確かめたこと）: 初回の質問で `Switching to the shared Bedrock role` の自動切り替えが働き、`Using model: us.amazon.nova-lite-v1:0` で回答。トークンは 1 回あたり **入力 15 / 出力 39〜43**（`usage`）、`stopReason: end_turn`。実行時間はコールドスタート付きで 4,651 ms、ウォームでは **607 ms**（`REPORT`、メモリ 128 MB / 最大使用 92 MB）。未認証アクセスは `HTTP/2 401`（Lambda は呼ばれずログにも出ない）
  - **公開範囲**: 画面の URL（CloudFront）は誰でも開ける（ログイン画面が見えるだけ）。サインアップは画面に存在せず不可（`allowed_emails` のユーザーのみ運営が招待）。API は `allowed_emails` ユーザーの Cognito トークンが無いと 401 で、**ログインしないと質問も履歴も使えない**（Lambda・Bedrock には到達しない）
  - **構成**（`terraform state list`、44 エントリ。演習の表との対応）:
    - 画面の配信（CDN）= `aws_cloudfront_distribution.website` ＋ `aws_cloudfront_origin_access_control.website`
    - 画面ファイルの保存 = `aws_s3_bucket.website` ＋ `aws_s3_bucket_cors_configuration` / `aws_s3_bucket_policy` / `aws_s3_bucket_public_access_block`
    - 利用者の認証 = `aws_cognito_user_pool.chatbot` ＋ `aws_cognito_user_pool_client.chatbot` ＋ `aws_cognito_user.allowed[0]`
    - API の入口 = `aws_api_gateway_rest_api.chatbot`（＋`authorizer.cognito` / `method` / `integration` / `integration_response` / `gateway_response` / `stage.prod` / `deployment`）
    - アプリの処理 = `aws_lambda_function.chat` ＋ `aws_iam_role.chat_lambda` ＋ `aws_iam_role_policy.chat_lambda_bedrock` ＋ `aws_iam_role_policy_attachment.chat_lambda_basic` ＋ `aws_lambda_permission.api_gateway`
    - ログ = `aws_cloudwatch_log_group.chat_lambda`
    - state 保存 = S3 バケット `simplechat-tfstate-<ACCOUNT_ID>-us-east-1`（Terraform 管理外。片付けで削除）
  - **月額試算**（推論）: 仮定 = 利用者 100 人 × 1 日 10 回 × 20 日 = **20,000 回/月**。1 回あたりのトークンは STEP 5 のログ実測（入力 15 / 出力 43）。ただし会話を続けると履歴も入力に含まれるので、入力 1,000 トークン/回の想定も併記
    - Amazon Nova Lite（us-east-1）の単価: 入力 **$0.0006/1K トークン**、出力 **$0.0024/1K トークン**（AWS 料金ページ）
    - 実測トークンそのまま: 20,000 × (15/1,000 × $0.0006 + 43/1,000 × $0.0024) = **約 $2.2/月**
    - 履歴込み 入力 1,000/回 の想定: 20,000 × (1.0 × $0.0006 + 0.043 × $0.0024) ≈ **約 $14/月**
    - 推論以外（無料利用枠を引く前、同利用量）: Lambda ≈ $0.03（128 MB × 20,000 リクエスト × ~1 秒）＋ API Gateway REST ≈ $0.07（20,000 リクエスト × $3.50/100 万）＋ CloudFront ≈ $0.45（画面配信 5 GB ＋ リクエスト）＋ S3 ≈ $0.03 ＋ CloudWatch Logs ≈ $0.06（~100 MB 書き込み・7 日保持）＝ **約 $0.6/月**。総額は **$3〜$15/月**（推論の履歴量に依存）
- AI ツールを使った箇所と、自分で確かめた範囲：AI ツール（Cline）にコマンド実行・plan/apply の読み取り・ログの取得をさせた。**実行されるコマンドとその出力はすべてこの会話で確認してから次に進めた**（AWS 認証情報の設定・Green 変更の選択・判断の基準・片付けの決定はユーザーと確認）。発展2 の 2-2 は problem.md の手順どおり、3 か所の承認ポイントで人が判断した（下の発展2 欄）
- 気づき・疑問：
  - Terraform の `required_version = ">= 1.10.0"` だったため、本マシンには Terraform 1.17.2（linux_arm64）を導入した。Codespaces の devcontainer は `terraform`・`aws`・`node` を最初から入れてくれる設計で、この回は環境の差分が大きいと実感した
  - 「アカウント確認中で Bedrock が使えない」ケースでも、**Lambda が共有の Bedrock に自動切り替えする**ことで演習を完遂できた。障害時の代替経路をアプリに組み込む（ただし一時的な仕組みで、それを前提にした作りにしない）パターンの良い例だった
  - 疑問: 共有 Bedrock の応答時間は変動が大きく（607 ms〜7.7 s）、`nova-micro` に変えた実装の演習では応答時間ではなく**回答の内容（ハルシネーション）が変わった**。モデルを変える演習は「応答の品質の変化」も観察対象になるべきだと感じた

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` → **`us.amazon.nova-micro-v1:0`** に 1 か所だけ変更（より小さく・安いモデルで同じ機能が動くことを確かめる。共有の Bedrock では Nova 系だけが使えるので Nova 内の変更）
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。**`aws_lambda_function.chat will be updated in-place`** で、差分は `environment.variables.MODEL_ID = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"` のみ（環境変数だけの update in-place。削除・置き換えなし ✅）
- 変更の前後の結果（同じ質問での違い）：同じ質問「AIE2026の講座について1文で教えて」（認証付き curl、会話履歴なし）→ どちらも HTTP 200 で回答。変更前（Nova Lite）は「AIエンジニア養成講座で、実践的なスキルと知識を習得するためのプログラム」と正しく答えたのに対し、**変更後（Nova Micro）は「人工知能とエマージングテクノロジーに関する国際会議」という誤った内容（ハルシネーション）を断定**した。ログは `Using model: us.amazon.nova-micro-v1:0` に変化。モデルを小さくすると知識が弱まる例として観察できた
- 戻し方と、戻した結果：`terraform.tfvars` は Git に入っていないので手で `model_id` を `us.amazon.nova-lite-v1:0` に書き戻し、`terraform plan -out=day7.tfplan`（`Plan: 0 to add, 1 to change, 0 to destroy.`、MODEL_ID が元に戻るだけであることを確認）→ `terraform apply`。適用後、質問で回答が返ることを確認した

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：**Gemini API**（`POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`）。第1回から使っている API キーと無料枠をそのまま利用。モデルは環境変数 `MODEL_ID`（`terraform.tfvars` で `model_id = "gemini-3.5-flash-lite"`）経由で指定
- API の仕様（認証・リクエストとレスポンスの形）：認証はヘッダー `x-goog-api-key`。リクエストは `{"contents": [{"role": "user"|"model", "parts": [{"text": ...}]}], "generationConfig": {"maxOutputTokens": 512, "temperature": 0.7}}`。レスポンスは `candidates[0].content.parts[].text`（`thoughtSignature` など text 以外のパートは無視して連結）、`finishReason`、トークン数は `usageMetadata`（`promptTokenCount` / `candidatesTokenCount`）。会話履歴は画面との形式（`assistant`）のまま保持し、Gemini に送るときだけ `model` に変換。HTTP クライアントは標準ライブラリ `urllib.request`（Lambda には `index.py` だけをアップロードするため外部パッケージを使わない）
- API キーの渡し方：AWS CLI で Secrets Manager に保存（`aws secretsmanager create-secret --name simplechat/gemini-api-key`）。Terraform では ①`data "aws_secretsmanager_secret"` で ARN を取得（**キーの値は state に入らない**）②実行ロールに `secretsmanager:GetSecretValue` をこのシークレット ARN だけに限定して付与 ③Lambda 環境変数 `GEMINI_API_SECRET_ARN` で ARN を渡す。`index.py` は `boto3 get_secret_value` でキーを読み、グローバル変数にキャッシュ
- 観測した失敗と、その原因・修正の根拠：最小 1 リクエストは最初の curl で成功（桃太郎 3 行、`usageMetadata` 返却）なので API 自体の失敗はなかった。代わりに plan の段階で確認した差分は `Plan: 1 to add, 1 to change, 0 to destroy.`（`aws_iam_role_policy.chat_lambda_secrets will be created` ＋ `aws_lambda_function.chat will be updated in-place`）で、削除・置き換えが無いことを確認してから適用した。**リスクとして意識した箇所**は、会話履歴の `role` の変換漏れ（`assistant` のまま送ると 400 になる可能性）で、`index.py` で変換してから送る実装にした
- 動作の結果（Lambda のログなど）：同じ質問「LoRAとは何ですか」で HTTP 200。ログに `Using model: gemini-3.5-flash-lite`、`Loaded Gemini API key from Secrets Manager`、`Gemini response: {"finishReason": "STOP", "usage": {"promptTokenCount": 6, "candidatesTokenCount": 506, "totalTokenCount": 512}}`。Bedrock 版と違い **マークダウン形式の長文**（見出し・箇条書き付き）が返った（`maxOutputTokens: 512` の上限近くまで出力）
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：`git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf` ＋ `terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` に手で戻し（Git 管理外のため）、`terraform plan` → **`Plan: 0 to add, 1 to change, 1 to destroy.`**（**`aws_iam_role_policy.chat_lambda_secrets will be destroyed`**＝発展1 で加えた権限が外れること、`aws_lambda_function.chat will be updated in-place` のみであること）を確認してから `terraform apply`（`0 added, 1 changed, 1 destroyed.`）。そのあとのログの `Using model:` は `us.amazon.nova-lite-v1:0` に戻り、同じ質問（LoRAとは何ですか）で回答が返った。Secrets Manager のシークレット自体は残っている（発展2 では未使用。片付けで削除）

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
  1. Green の呼び出し件数が **3 件以上**（3 件未満なら 30 回をもう 1 セット呼ぶ）
  2. **エラーが 0 件**であること
  3. 応答時間が Blue の **2 倍を超えない**（コールドスタートの行を除いて比較）
  4. 回答が質問に沿っていること（あわせて `stopReason` を確認し、途中切れがないこと）
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `us.amazon.nova-micro-v1:0` に変更（Green の変更はこの 1 か所のみ。`stable_version = "1"` と `canary_weight = 0.1` も併せて追加）
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化: `Plan: 3 to add, 3 to change, 2 to destroy.`（`aws_lambda_alias.live` の作成、API Gateway の呼び出し先と許可の付け替え（許可とデプロイは置き換えで 2 destroy）、Lambda の `publish = true` 化）
  - カナリア: `Plan: 0 to add, 2 to change, 0 to destroy.`（Lambda の環境変数 `MODEL_ID` 更新＋新しいバージョン、エイリアスの `routing_config` 追加）
  - 切り替え: `Plan: 0 to add, 1 to change, 0 to destroy.`（`aws_lambda_alias.live` の `function_version = "1" -> "2"`、`routing_config` の削除）
  - 切り戻し: `Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "2" -> "1"`）
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
  - 30 回の呼び出しで **v1（Blue）27 回 / v2（Green）3 回**（10% 指定どおりの振り分け）
  - エラー 0 件。`stopReason` は 34 件すべて `end_turn`（途中切れなし）
  - 応答時間（コールドスタート行を除く）: Blue（nova-lite）は約 470–1,700 ms（中央値 ~640 ms）、Green（nova-micro）はウォーム 1 回が **451 ms**（コールドスタート 5,114 ms は別）。Green は Blue の 2 倍を超えていない
  - `Using model:` の行で、バージョンごとに使ったモデルが違うこと（lite と micro）を確認
- 2-1 切り替えたか、切り戻したか、その理由：**切り替えた**。基準 1〜4 のすべてを満たしたため（エラー 0、応答時間基準内、回答が質問に沿っている、サンプル 3 件で判断できる）
- 2-1 切り戻しにかかった時間：`terraform plan -out=day7.tfplan && terraform apply` を **`time` で測定して 18.565 秒**（plan＋apply＋完了まで）。切り戻し後の 5 回の呼び出しはすべてバージョン **1** で応答（古いバージョンが残っているので作り直さずに戻せた）
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：`aws lambda update-alias --name live --function-version 2` で実物だけを v2 に動かすと、`terraform plan` は **`~ function_version = "2" -> "1"`**（`Plan: 0 to add, 1 to change, 0 to destroy.`）と、実物とコードのずれを検出した。そろえるべきは **コード（Terraform）の側**（`terraform.tfvars` の `stable_version = "1"` が意図した状態。CLI での v2 への変更は緊急時に実物だけ先に戻した仮の状態）なので、`terraform apply` で v1 にそろえ、`terraform plan` が `No changes` になったことを確認した
- 2-2 使った AI と、指示（貼り付け）：
  - 使った AI: **Cline（このセッション）**。コマンド実行の前に人に報告し、承認を取る方式で進めた
  - 貼り付けた指示（problem.md の例に沿って、Green の変更と基準を 2-1 と違うものに変更）:

    ```text
    simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
    作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。

    Green の変更：index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）
    判断の基準：エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）

    次のルールを必ず守ってください。
    - 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
      1. Green を出す terraform apply の前（plan の結果を報告する）
      2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
      3. 切り替え（または切り戻し）の terraform apply の前
    - terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
    - terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
    - 変更してよいファイルは terraform.tfvars と、Green の変更に必要なファイルだけ
    - アカウント ID・メールアドレス・トークンを報告に書かない
    - 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
    ```

    なお、2-2 に先立ち `model_id` を基礎の状態（`nova-lite`）に戻した（「基礎を終えたときと同じ状態から始める」ため）
- 2-2 ① デプロイの報告と、自分の判断：
  - **AI の報告**: 実行先はユーザーのアカウント（ID は伏せる、`allowed_account_ids` と一致）、`Plan: 0 to add / 2 to change / 0 to destroy`、変わるリソースは `aws_lambda_function.chat`（`maxTokens: 16` のコード更新＋**新バージョン v3 作成**）と `aws_lambda_alias.live`（routing_config 追加: **v3 に 10%**）、削除・置き換えなし
  - **自分の判断**: 件数・変わるリソース・削除なしならびに Green が maxTokens の変更だけであることを確認し、**承認**した（apply は承認済みの `day7.tfplan` のみ）
- 2-2 ② カナリアの状況の報告と、自分の判断：
  - **AI の報告**: 30 回 → **v1 25 回 / v3 5 回**（10% の範囲内）、エラー 0 件、応答時間 v3 ウォーム ~460–550 ms（Blue ウォーム ~360–550 ms と同等、コールドスタート 1 回 ~4.9 s）
  - **AI がログの本文まで確認した箇所**: `stopReason` の分布（`end_turn` 30 件 / **`max_tokens` 10 件**）と、モデル × stopReason の組（**v3 の 5 回はすべて `max_tokens`、`outputTokens: 16` で切れている**）
  - **自分の判断**: 基準「回答が途中で切れない」に違反しているため、**切り戻しを承認**（AI の提案も切り戻しだった）。AI の報告は回数・時間だけでなく stopReason まで踏み込んでいたため足りていると判断した
- 2-2 ③ 切り替えの報告と、自分の判断：
  - **AI の報告**: 切り戻しの plan は `- routing_config`（10% 振り分けの削除）で `Plan: 0 add / 1 change / 0 destroy`。適用後、エイリアス `live` の 5 回の呼び出しがすべてバージョン 1（Blue）で応答
  - **自分の判断**: 切り戻しが完了していることを確認し、**承認（2-2 を完了とする）**
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - AI の誤り・ルール違反: なし（3 か所で止まり、`-auto-approve` も `destroy` も使わず、アカウント ID・メールアドレスを報告に書かなかった）。ただし AI は途中で `model_id` を `nova-micro` のままにした plan を 1 度出したため、「Green の変更は maxTokens のみにする」よう指示し直した（基礎を終えた状態から始めるという前提の確認漏れ）
  - 2-1（自分で行ったとき）との違い: ①自分のときは `aws lambda invoke` 30 回の応答を `/dev/null` に捨てたが、AI は **stopReason までログから集計**して報告した（承認に使う情報として優れていた）②自分のときは切り替え基準を満たしたため「切り替え」を選んだのに対し、2-2 はわざと不良な Green で「切り戻し」を判断した。③AI は前提のズレ（model_id の状態）に自分で気づかず、人の指摘で修正した——**AI に任せる範囲は「手順の実行と計測」までにし、「前提の確認と判断」は人が持つべき**という問題文の設計意図を実感した

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：**済**（宿題の提出（commit / push / PR）のあとに、この回で AWS を使い終わったので片付けを実行した）
- `terraform destroy` の最後の行：`Destroy complete! Resources: 37 destroyed.`（`terraform plan -destroy` で `Plan: 0 to add, 0 to change, 37 to destroy.` を確認してから実施。基礎の 36 に、発展2 で追加した `aws_lambda_alias.live` 分が加わっていた）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`state に管理中のリソースはありません。` → `Versions: 46 件を削除しました。` / `DeleteMarkers: 30 件を削除しました。` → **`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`**
- このほか、発展1 で Secrets Manager に保存したシークレットも削除した（`aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery`。Terraform 管理外のため destroy では消えない）
- AWS マネジメントコンソール相当の CLI 確認: S3 に simplechat バケットなし、CloudFront に有効なディストリビューションなし、Lambda / API Gateway / Cognito / CloudWatch Logs に simplechat の残りなし（すべて空を確認）
