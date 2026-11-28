import gradio as gr

from openai import OpenAI
from IPython.display import Markdown, display

from context import SYSTEM_PROMPT
from tools import tools, handle_tool_calls

##### Função para suportar o chat ####
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [{"role": "user", "content": message}]
    response = ollama.chat.completions.create(model="qwen3.5:4b", messages=messages, tools=tools, reasoning_effort="none")
    
    if response.choices[0].finish_reason=="tool_calls":
            result = handle_tool_calls(response.choices[0].message.tool_calls)
            response = ollama.chat.completions.create(model="qwen3.5:4b", messages=result, tools=tools)

    return response.choices[0].message.content

#####################################


#### Main part of the program ####

OLLAMA_BASE_URL = "http://localhost:11434/v1"

ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key="anything", timeout=3000.0)

gr.ChatInterface(chat).launch(inbrowser=True)
