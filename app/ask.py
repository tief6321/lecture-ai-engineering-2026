"""第1回: 素のLLMに1回だけ質問するスクリプト。

使い方:
    uv run --env-file .env python -m app.ask "LoRAとは何ですか？"
    uv run --env-file .env python -m app.ask            # 質問を省略すると、講座に固有の質問をする
    uv run --env-file .env python -m app.ask --chat     # 会話履歴を保った対話モード
    uv run --env-file .env python -m app.ask --chat "最初の質問"  # 最初の質問を送ってから対話を続ける

ツールを持たない「素の」呼び出し。
講座に固有のことを聞くと、「分からない」と答えるか、一般論でもっともらしく答える
（講座の実際とは違う）ことを確かめよう。
（第3回で、用語集を検索できるエージェントにして改善する）
"""

import argparse

from google import genai
from google.genai import errors

from app.config import MODEL, api_error_message, get_api_key

# 講座に固有の質問。正しい答えは data/glossary.json の homework-levels にある
DEFAULT_QUESTION = "AIE2026の講座の宿題にある「3レベル」とは何ですか？"


def print_usage(response) -> None:
    """各応答の入力・出力トークン数を表示する。"""
    usage = response.usage_metadata
    if usage is None:
        return
    print(
        f"[tokens] 入力 {usage.prompt_token_count or 0} / "
        f"出力 {usage.candidates_token_count or 0}"
    )


def ask(question: str) -> str:
    client = genai.Client(api_key=get_api_key())
    response = client.models.generate_content(model=MODEL, contents=question)

    print_usage(response)
    return response.text


def chat(initial_question: str | None = None) -> None:
    """Chatオブジェクト内に会話履歴を保持しながら対話する。"""
    client = genai.Client(api_key=get_api_key())
    session = client.chats.create(model=MODEL)

    print("会話モードです。「exit」「quit」「終了」で終了します。")

    def send(question: str) -> None:
        response = session.send_message(question)
        print_usage(response)
        print(f"\n{response.text}")

    if initial_question:
        print(f"[質問] {initial_question}\n")
        try:
            send(initial_question)
        except errors.APIError as e:
            print(api_error_message(e.code, e.message))

    while True:
        try:
            question = input("\n[質問] ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n会話モードを終了します。")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit", "終了", "end", "stop"}:
            print("会話モードを終了します。")
            break

        try:
            send(question)
        except errors.APIError as e:
            print(api_error_message(e.code, e.message))


def main() -> None:
    parser = argparse.ArgumentParser(description="素のLLMに質問する")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--chat", action="store_true", help="会話履歴を保持して対話する")
    args = parser.parse_args()

    print(f"[model] {MODEL}")
    try:
        if args.chat:
            chat(args.question)
        else:
            question = args.question or DEFAULT_QUESTION
            print(f"[質問] {question}\n")
            print(ask(question))
    except errors.APIError as e:
        print(api_error_message(e.code, e.message))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
