import gradio as gr

from ai import classify
from config import ALL, CATEGORIES, HEADERS, STATUSES
from service import Repairs
from storage import Tickets


def build_ui(repairs):
    with gr.Blocks(title="宿舍報修", analytics_enabled=False) as demo:
        gr.Markdown("# 宿舍報修")
        gr.Markdown("請輸入棟別與問題，送出後記下單號，方便查詢或更新處理狀態。")
        with gr.Tab("新增報修"):
            description = gr.Textbox(label="報修內容", lines=3, placeholder="例如 B棟二樓的書桌搖晃")
            submit = gr.Button("送出報修", variant="primary")
            message = gr.Textbox(label="報修結果", interactive=False)
            submit.click(repairs.submit, description, message)
        with gr.Tab("查詢報修單"):
            category = gr.Dropdown([ALL, *CATEGORIES], value=ALL, label="問題類別")
            search = gr.Button("查詢", variant="primary")
            result = gr.Dataframe(headers=list(HEADERS), interactive=False, label="報修單")
            notice = gr.Markdown()
            search.click(repairs.search, category, [result, notice])
        with gr.Tab("更新狀態"):
            number = gr.Number(label="單號", precision=0)
            status = gr.Dropdown(list(STATUSES), label="處理狀態", value=None)
            update = gr.Button("更新", variant="primary")
            feedback = gr.Textbox(label="更新結果", interactive=False)
            update.click(repairs.update, [number, status], feedback)
    return demo


if __name__ == "__main__":
    build_ui(Repairs(Tickets(), classify)).launch()
