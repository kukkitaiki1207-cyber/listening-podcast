"""番組の設定。声・速さ・間の長さ・番組名はここで変えられます。"""
import os

# ---- 番組情報 ----
SHOW_TITLE = "毎朝のリスニング50問"
SHOW_AUTHOR = "Morning Listening Bot"
SHOW_LANGUAGE = "ja"
SHOW_DESCRIPTION = (
    "TOEIC形式のリスニング練習を毎日50問届ける、個人用の自動生成ポッドキャストです。"
    "Part 2形式14問、Part 3形式21問、Part 4形式15問のあとに、答えと根拠の文を聞き直す復習パートが付きます。"
    "設問と選択肢は各回の説明にある問題ページで見られます。"
    "問題はAIが作ったオリジナルで、音声は合成音声(Kokoro)です。"
    "TOEICはETSの登録商標で、この番組はETSとは関係ありません。"
)
KEEP_EPISODES = 30      # フィードに音声を残す回数(問題ページはずっと残る)

# ---- 1回の問題数 ----
PART2_COUNT = 14        # 応答問題
PART3_SETS = 7          # 会話(1つにつき3問)
PART4_SETS = 5          # 説明文(1つにつき3問)
TOTAL = PART2_COUNT + (PART3_SETS + PART4_SETS) * 3

# ---- 難易度ごとの話す速さ(1分あたりの語数)----
LEVEL_WPM = {1: 140, 2: 150, 3: 162, 4: 172, 5: 182, 6: 192}

# ---- 声 ----
# wpm は speed=1.0 で読ませたときの実測値。声ごとの速さの差をそろえるために使う
VOICES = {
    "us_w1": {"id": "af_heart", "lang": "en-us", "wpm": 171},
    "us_w2": {"id": "af_bella", "lang": "en-us", "wpm": 170},
    "us_m1": {"id": "am_fenrir", "lang": "en-us", "wpm": 182},
    "us_m2": {"id": "am_puck", "lang": "en-us", "wpm": 184},
    "us_m3": {"id": "am_michael", "lang": "en-us", "wpm": 155},
    "uk_w1": {"id": "bf_emma", "lang": "en-gb", "wpm": 184},
    "uk_w2": {"id": "bf_isabella", "lang": "en-gb", "wpm": 182},
    "uk_m1": {"id": "bm_george", "lang": "en-gb", "wpm": 161},
    "uk_m2": {"id": "bm_fable", "lang": "en-gb", "wpm": 188},
}
NARRATOR = "us_w1"      # 番号・設問・案内を読む声
NARRATOR_WPM = 160

# ---- 間の長さ(秒)----
PAUSE_PART2 = 5.0       # Part 2 の解答時間
PAUSE_PART34 = 8.0      # Part 3・4 の1問ごとの解答時間
PAUSE_GRAPHIC = 12.0    # 図表の問題の解答時間
PAUSE_REPEAT = 1.0      # 復習パートで、まねして言う時間 = 直前の文の長さ × これ

# ---- 音声ファイル ----
SAMPLE_RATE = 24000
MP3_BITRATE_KBPS = 64
MODEL_DIR = os.getenv("KOKORO_DIR") or "models"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL_FILES = {
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}

# ---- 設問タイプ(記録シートと同じ1文字の記号)----
TYPES_PART2 = {
    "W": "疑問詞の質問",
    "Y": "Yes/No・否定・付加疑問",
    "R": "依頼・提案・選択",
    "T": "平叙文への応答",
    "I": "遠回しな応答",
}
TYPES_PART34 = {
    "G": "主旨・場所・職業",
    "D": "詳細",
    "N": "次の行動・依頼・提案",
    "F": "推論",
    "M": "発言の意図",
    "V": "図表",
}
TYPES = {**TYPES_PART2, **TYPES_PART34}
