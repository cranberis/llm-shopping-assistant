import gradio as gr
from llm import handle_shopping_list


def process_request(dish: str, people: str, format_type: str) -> str:
    """Обработчик запроса от UI. Возвращает результат или сообщение об ошибке."""
    result = handle_shopping_list(dish, people, format_type)
    return result.message


with gr.Blocks(title="LLM Shopping Assistant") as demo:
    gr.Markdown("## Генератор списка покупок")
    gr.Markdown("Введите блюдо, количество человек и формат ответа.")

    with gr.Row():
        with gr.Column():
            dish = gr.Textbox(
                lines=3,
                label="Что приготовить",
                placeholder="Например: борщ, паста карбонара",
            )
            people = gr.Dropdown(
                choices=["1", "2", "4", "6"], value="2", label="Количество человек"
            )
            format_type = gr.Dropdown(
                choices=["Список продуктов", "Список + шаги"],
                value="Список продуктов",
                label="Формат ответа",
            )
            submit_btn = gr.Button("Сгенерировать список покупок", variant="primary")

        with gr.Column():
            output = gr.Textbox(lines=10, label="Результат", interactive=False)

    submit_btn.click(
        fn=process_request, inputs=[dish, people, format_type], outputs=output
    )

if __name__ == "__main__":
    demo.launch()
