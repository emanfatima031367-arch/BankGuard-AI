
import os
from typing import TypedDict

from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END

load_dotenv()

# Gemini API connection
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key .env file mein nahi mili.")

client = genai.Client(api_key=api_key)


# Agent ki shared state
class BankState(TypedDict):
    username: str
    failed_attempts: int
    ip_address: str
    threat_level: str
    analysis: str


# Node 1: Threat detection
def detect_threat(state: BankState):

    attempts = state["failed_attempts"]

    if attempts >= 5:
        level = "High"
    elif attempts >= 3:
        level = "Medium"
    else:
        level = "Low"

    return {"threat_level": level}


# Node 2: Gemini AI analysis
def analyze_threat(state: BankState):

    prompt = f"""
    You are BankGuard AI, a banking cybersecurity assistant.

    Analyze this simulated login activity:

    Username: {state['username']}
    Failed attempts: {state['failed_attempts']}
    IP address: {state['ip_address']}
    Risk level: {state['threat_level']}

    Explain:
    1. Why this activity may be suspicious.
    2. What security risk it creates.
    3. What action the bank should consider.

    Do not claim that an attack is confirmed.
    Give a short professional report.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        result = response.text or "No analysis returned."

    except Exception as error:
        result = f"Gemini API error: {error}"

    return {"analysis": result}


# Build LangGraph workflow
workflow = StateGraph(BankState)

workflow.add_node("detect_threat", detect_threat)
workflow.add_node("analyze_threat", analyze_threat)

workflow.add_edge(START, "detect_threat")
workflow.add_edge("detect_threat", "analyze_threat")
workflow.add_edge("analyze_threat", END)

bankguard_agent = workflow.compile()


# Test the agent
if __name__ == "__main__":

    test_data = {
        "username": "customer_101",
        "failed_attempts": 7,
        "ip_address": "192.0.2.10",
        "threat_level": "",
        "analysis": ""
    }

    result = bankguard_agent.invoke(test_data)

    print("\n===== BANKGUARD AI REPORT =====")
    print("Threat Level:", result["threat_level"])
    print("\nGemini Analysis:")
    print(result["analysis"])
