# 毎朝のリスニング50問

TOEIC形式のリスニング練習を毎日50問、ポッドキャストとして自動で配信する個人用の仕組みです。

- フィード: https://kukkitaiki1207-cyber.github.io/listening-podcast/feed.xml
- 問題ページ: https://kukkitaiki1207-cyber.github.io/listening-podcast/

## 1回の中身

| 部分 | 問題数 | 内容 |
| --- | --- | --- |
| Part 2 形式 | 14問 | 質問や発言を聞いて、応答を3つから選ぶ |
| Part 3 形式 | 21問 | 会話7本。1本につき3問 |
| Part 4 形式 | 15問 | 1人の話5本。1本につき3問 |
| 復習パート | 50問分 | 正解と根拠の文をもう一度聞き、間でまねして言う |

写真が必要な Part 1 はありません。設問と選択肢、マーク欄、自動採点、スクリプト、日本語訳、解説は問題ページにあります。

## 仕組み

1. `lessons/NNNN.json` に新しい回の教材が追加される(書き方は [docs/authoring.md](docs/authoring.md))
2. push をきっかけに GitHub Actions(`.github/workflows/publish.yml`)が動く
3. Kokoro(無料の音声合成)で MP3 を作り、Releases に保存する
4. フィードと問題ページを作り、GitHub Pages で公開する

音声がまだない教材が残っていれば、夜中の 3:20 ごろに予備の実行が作り直します。APIキーは使いません。

## 最初の設定(1回だけ)

1. リポジトリの Settings → Pages → Build and deployment の Source を「GitHub Actions」にする
2. Actions の「Publish listening podcast」→「Run workflow」で実行する
3. ポッドキャストアプリに上のフィードのURLを登録する

## 変えたいとき

`listening/config.py` で、声、難易度ごとの話す速さ、解答時間、残す回数を変えられます。
音声だけ作り直すときは「Run workflow」で回の番号(例 `0007`)を入れます。

## 手元で試す

```bash
pip install -r requirements.txt
python -m listening.lesson lessons/0001.json
python -m listening.audio lessons/0001.json --out out
python -m listening.feed --add out/no-0001.json --site site
```

## 注意

問題はAIが作ったオリジナルで、音声は合成音声です。TOEIC は ETS の登録商標で、この番組は ETS とは関係ありません。
