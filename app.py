"""
Lecture Clear - Web Edition (with Transcription)
ブラウザ上で「録音」→「保存」→「文字起こし」まで自動で行います。

必要なライブラリ:
pip install streamlit audio-recorder-streamlit SpeechRecognition
"""

import streamlit as st
from audio_recorder_streamlit import audio_recorder
import speech_recognition as sr
import datetime
import os


def save_audio(audio_bytes):
    """
    録音データをファイルとして保存する関数
    """
    save_folder = "web_recordings"
    os.makedirs(save_folder, exist_ok=True)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"lecture_web_{timestamp}.wav"
    file_path = os.path.join(save_folder, filename)

    with open(file_path, "wb") as f:
        f.write(audio_bytes)
    
    return file_path, filename


def transcribe_audio(file_path):
    """
    音声ファイルを読み込んで文字起こしをする関数
    """
    r = sr.Recognizer()
    
    # 音声ファイルを開く
    with sr.AudioFile(file_path) as source:
        # 音声データを読み込む
        audio_data = r.record(source)
    
    try:
        # Googleの音声認識エンジンで文字にする（日本語設定）
        text = r.recognize_google(audio_data, language='ja-JP')
        return text
    except sr.UnknownValueError:
        return "⚠️ 音声が聞き取れませんでした。"
    except sr.RequestError:
        return "⚠️ 通信エラーが発生しました（Google APIに接続できません）。"


def main():
    st.title("🎓 Lecture Clear Web")
    st.write("録音すると、自動でAIが文字起こしを行います。")

    st.divider()

    st.subheader("🎙️ 録音エリア")
    st.info("マイクボタンを押して録音開始 → もう一度押して停止")

    # 録音コンポーネント
    audio_bytes = audio_recorder(
        text="",
        recording_color="#e8b62c",
        neutral_color="#6aa36f",
        icon_name="microphone",
        icon_size="3x",
    )

    # 録音が終わったら動く処理
    if audio_bytes:
        # 1. 音声を再生できるようにする
        st.audio(audio_bytes, format="audio/wav")
        
        # 2. ファイルに保存
        file_path, filename = save_audio(audio_bytes)
        st.caption(f"ファイル保存完了: {filename}")

        # 3. 文字起こし開始（スピナーを表示）
        with st.spinner("✍️ AIが文字起こし中...（少し時間がかかります）"):
            transcript_text = transcribe_audio(file_path)

        st.divider()

        # 4. 結果を表示
        st.subheader("📝 文字起こし結果")
        st.text_area("内容は以下の通りです：", transcript_text, height=200)

        # 5. テキストのダウンロードボタン
        st.download_button(
            label="📄 テキストをダウンロード",
            data=transcript_text,
            file_name=filename.replace(".wav", ".txt"),
            mime="text/plain"
        )

if __name__ == "__main__":
    main()