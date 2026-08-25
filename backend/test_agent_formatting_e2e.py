"""
test_agent_formatting_e2e.py — Integration test for end-to-end agent response formatting
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

from main import get_ai_client
from agent_router import process_chat_message, SYSTEM_PROMPT

def run_e2e_tests():
    client = get_ai_client()
    if not client:
        print("Skipping E2E test — API key not configured")
        return

    print("--- Running Agent Response Formatting E2E Test ---")

    # 1. Create a lead
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    res_create = process_chat_message(client, history, "Create a lead for Tariq, email tariq@gmail.com, phone 03001112223")
    print("\n[E2E CREATE OUTPUT]:\n", res_create)
    assert "Lead #" in res_create
    assert "Name: Tariq" in res_create
    assert "Email: tariq@gmail.com" in res_create
    assert "Status: New" in res_create
    assert "[" not in res_create  # No raw list or JSON

    # 2. Show all leads
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    res_all = process_chat_message(client, history, "Show all leads")
    print("\n[E2E SHOW ALL OUTPUT]:\n", res_all)
    assert "Lead #" in res_all
    assert "Name:" in res_all
    assert "Email:" in res_all
    assert "Status:" in res_all
    assert "[{" not in res_all

    # 3. Update lead
    # Get last created ID or lead
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    res_update = process_chat_message(client, history, "Update status of lead 2 to qualified")
    print("\n[E2E UPDATE OUTPUT]:\n", res_update)
    assert "Lead #2" in res_update
    assert "[" not in res_update

    print("\n--- ALL E2E AGENT FORMATTING TESTS PASSED SUCCESSFULLY ---")

if __name__ == "__main__":
    run_e2e_tests()
