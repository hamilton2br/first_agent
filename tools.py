import os
import json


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

##################################

tools = [{"type": "function", "function": send_email_tool_json}, {"type": "function", "function": record_user_details_json}, {"type": "function", "function": record_unknown_question_json}]

##################################

tool_map = { "record_user_details": record_user_details, "record_unknown_question": record_unknown_question, "send_email_tool_json": send_email_tool_json}

#### Function to handle tool calls ####
def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"Tool called: {tool_name}", flush=True)
        tool = tool_map.get(tool_name)
        result = tool(**arguments) if tool else "No tool found"
        results.append({"role": "tool","content": json.dumps(result),"tool_call_id": tool_call.id})
    return results

###################################


