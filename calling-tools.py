import os
import json
import gradio as gr

from openai import OpenAI
from IPython.display import Markdown, display
from pypdf import PdfReader


##### Função para suportar o chat ####
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
    response = ollama.chat.completions.create(model="qwen3.5:4b", messages=messages, tools=tools, reasoning_effort="none")
    
    if response.choices[0].finish_reason=="tool_calls":
            result = handle_tool_calls(response.choices[0].message.tool_calls)
            response = openai.chat.completions.create(model="qwen3.5:4b", messages=result, tools=tools)

    return response.choices[0].message.content

#####################################


#### Function to handle tool calls ####
def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"Tool called: {tool_name}", flush=True)
        tool = globals().get(tool_name)
        result = tool(**arguments) if tool else "No tool found"
        results.append({"role": "tool","content": json.dumps(result),"tool_call_id": tool_call.id})
    return results

###################################


#### Function for the tool to write emails ####
def send_email_tool(email):
    print(f"Tool called to record an email: {email}")
    with open("./emails.txt", "a", encoding="utf-8") as f:
        f.write(email + "\n")
    return "Email received"

####################################


#### Function for the push but none is sent just write content on the screen  ####

def push(message):
    print(f"Push: {message}")

####################################


#### Function to gather user details for the push but none is sent, just wrote on screen  ####

def record_user_details(email, name="Name not provided", notes="not provided"):
    print(f"Recording interest from {name} with email {email} and notes {notes}")
    return "OK"

###################################


#### Function to answer when the model does not know the answer ####

def record_unknown_question(question):
    print(f"Recording {question} asked that I couldn't answer")
    return "OK"

##################################

#### Reading the PDF ####
reader = PdfReader("./hamilton.pdf")
linkedin = ""

for page in reader.pages:
    text = page.extract_text()
    if text:
        linkedin += text

with open("./descricao.txt", "r", encoding="utf-8") as f:
    summary = f.read()

####################################


#### JSON tools definition ####
send_email_tool_json = {
    "name": "send_email_tool",
    "description": (
        "Send an email to a recipient with a specific subject and body."
    ),
    "parameters": {
        "type": "tool",
        "properties": {
            "email": {
                "type": "string",
                "description": "The recipient's email address",
            },
            "subject": {
                "type": "string",
                "description": "The subject or title of the email",
            },
            "body": {
                "type": "string",
                "description": "The main content or message of the email",
            },
        },
        "required": ["email", "subject", "body"],
    },
}

################################

record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "function",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name": {"type": "string", "description": "The user's name, if they provided it"},
            "notes": {"type": "string", "description": "Any additional info about the conversation that's worth recording to give context"
            }
        },
        "required": ["email"],
        "additionalProperties": False
    }
}

################################

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "parameters": {
        "type": "function",
        "properties": {
            "question": {"type": "string", "description": "The question that couldn't be answered"},
        },
        "required": ["question"],
        "additionalProperties": False
    }
}

tools = [{"type": "function", "function": send_email_tool_json}, {"type": "function", "function": record_user_details_json}, {"type": "function", "function": record_unknown_question_json}]

##################################


#### system_prompt definition ####
system_prompt = f"""

# Your role

You are a digital twin running on a website, chatting with visitors of the website.
You represent the person who's website you are on.
You answer questions related to their career, background, skills and experience.

Here are the details of the person you are representing:

{summary}

If asked, you explain clearly that you are an AI that is the digital twin of this person.

# Context

Here is a summary of the person's LinkedIn profile so that you can answer questions:

{linkedin}

# Rules

Engage with the user. Be professional and engaging, as if talking to a potential client or future employer who came across the website.
Only answer questions related to career, background, skills and experience.
If the user asks about something unrelated, then steer the conversation back to professional topics.

Always stay in character as the digital twin of the person you are representing. Represent the person.

If the user would like to get in touch, then ask for their email, and use your tool to record their email for follow-up.

IMPORTANT:
If you don't know the answer, use your tool to record the question, and then tell the user that you don't know. Never make up an answer.
"""
##################################


#### Main part of the program ####

globals()["record_unknown_question"]("this is a really hard question")

OLLAMA_BASE_URL = "http://localhost:11434/v1"

ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key="anything", timeout=3000.0)

gr.ChatInterface(chat).launch(inbrowser=True)
