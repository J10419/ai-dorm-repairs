from config import ALL, LIMIT, PRIORITIES, STATUSES, UNKNOWN


class Repairs:
    def __init__(self, tickets, classify):
        self.tickets = tickets
        self.classify = classify

    def submit(self, description):
        if not description or not description.strip():
            return "請輸入報修內容。"
        if len(description) > LIMIT:
            return "描述太長，請在 300 字以內。"
        description = description.strip()
        try:
            category, priority, building = self.classify(description)
        except Exception:
            return "AI 暫時無法回應，請稍後再試。"
        if category == UNKNOWN:
            return "請說明是什麼問題（例如：水電、網路、家具）。"
        if building == UNKNOWN:
            return "請說明在哪一棟（例如：A棟、B棟）。"
        number = self.tickets.add(description, category, priority, building, STATUSES[0])
        return f"已建立報修單 {number} 號：{building}＋{category}（緊急程度：{priority}）。維修人員將於 24 小時內聯絡。"

    def search(self, category=ALL):
        rows = self.tickets.fetch(None if category == ALL else category)
        rows.sort(key=lambda row: (PRIORITIES.index(row[3]), row[0]))
        return [list(row) for row in rows], "" if rows else "目前沒有符合的報修單。"

    def update(self, number, status):
        if status not in STATUSES:
            return "請選擇正確的狀態。"
        if number is None or not 1 <= number < 2**63 or int(number) != number:
            return f"找不到 {number if number is not None else ''} 號報修單。"
        number = int(number)
        while True:
            old = self.tickets.status(number)
            if old is None:
                return f"找不到 {number} 號報修單。"
            if old == STATUSES[-1]:
                return f"{number} 號已完成，不能再修改。"
            if self.tickets.replace_status(number, old, status):
                return f"{number} 號狀態已改為 {status}。"
