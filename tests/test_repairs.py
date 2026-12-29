from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import ai
from config import CATEGORIES
from service import Repairs
from storage import Tickets


@pytest.fixture
def db(tmp_path):
    return Tickets(tmp_path / "tickets.db")


@pytest.mark.parametrize("text", ["", "   ", "\n\t", None])
def test_blank(db, text):
    assert Repairs(db, ai.FakeAI()).submit(text) == "請輸入報修內容。"
    assert not db.fetch()


def test_limit_and_persistence(db):
    service = Repairs(db, ai.FakeAI(" 門鎖 | 高 | C棟 "))
    assert service.submit("鎖" * 301) == "描述太長，請在 300 字以內。"
    assert service.submit("鎖" * 300) == (
        "已建立報修單 1 號：C棟＋門鎖（緊急程度：高）。維修人員將於 24 小時內聯絡。"
    )
    assert Tickets(db.path).fetch() == [(1, "鎖" * 300, "門鎖", "高", "C棟", "待處理")]


@pytest.mark.parametrize("reply, message", [
    ("無法辨識|低|A棟", "請說明是什麼問題（例如：水電、網路、家具）。"),
    ("冷氣|中|D棟", "請說明在哪一棟（例如：A棟、B棟）。"),
    (TimeoutError(), "AI 暫時無法回應，請稍後再試。"),
    ("照明|急|B棟", "AI 暫時無法回應，請稍後再試。"),
    ("水電|高", "AI 暫時無法回應，請稍後再試。"),
    ("水電|高|A棟\n解釋", "AI 暫時無法回應，請稍後再試。"),
])
def test_failed_submission_never_saved(db, reply, message):
    service = Repairs(db, ai.FakeAI(reply))
    assert service.submit("故障") == message
    assert service.search() == ([], "目前沒有符合的報修單。")


def test_filter_and_sort(db):
    for category, priority in [("冷氣", "低"), ("網路", "高"), ("冷氣", "中"), ("冷氣", "高")]:
        service = Repairs(db, ai.FakeAI(f"{category}|{priority}|B棟"))
        service.submit("B棟故障")
    assert [r[0] for r in service.search()[0]] == [2, 4, 3, 1]
    assert [r[0] for r in service.search("冷氣")[0]] == [4, 3, 1]
    assert service.search("家具") == ([], "目前沒有符合的報修單。")


def test_status(db):
    service = Repairs(db, ai.FakeAI())
    assert service.update(7, "處理中") == "找不到 7 號報修單。"
    service.submit("A棟水管異常")
    assert service.update(1, "關閉") == "請選擇正確的狀態。"
    assert service.update(1, "處理中") == "1 號狀態已改為 處理中。"
    assert service.update(1, "已完成") == "1 號狀態已改為 已完成。"
    assert service.update(1, "待處理") == "1 號已完成，不能再修改。"
    assert db.status(1) == "已完成"


def test_groq_request_without_network(monkeypatch):
    client = MagicMock()
    create = client.return_value.__enter__.return_value.chat.completions.create
    create.return_value.choices = [SimpleNamespace(message=SimpleNamespace(content="水電|高|A棟"))]
    monkeypatch.setattr(ai, "Groq", client)
    monkeypatch.setattr(ai, "dotenv_values", lambda *a, **kw: {"GROQ_API_KEY": "mock"})
    assert ai.classify("A棟漏水") == ("水電", "高", "A棟")
    args = create.call_args.kwargs
    assert args["model"] == "openai/gpt-oss-20b"
    prompt = args["messages"][0]["content"]
    assert all(category in prompt for category in CATEGORIES)
    assert "描述中有漏水、停電、跳電時，緊急程度一律為高" in prompt
    assert args["messages"][1] == {"role": "user", "content": "A棟漏水"}
