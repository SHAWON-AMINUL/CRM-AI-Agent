"""
test_response_formatting.py — Unit tests for CRM Agent response formatting
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import crm_tools
import agent_router
from agent_router import format_lead_block, format_leads_list, clean_agent_response

def run_formatting_tests():
    print("--- Running Response Formatting Tests ---")

    # 1. Single lead block formatting
    lead_sample = {"id": 1, "name": "Ali Khan", "email": "ali@gmail.com", "phone": "03001234567", "status": "new"}
    block = format_lead_block(lead_sample)
    expected_block = (
        "Lead #1\n"
        "Name: Ali Khan\n"
        "Email: ali@gmail.com\n"
        "Phone: 03001234567\n"
        "Status: New"
    )
    assert block == expected_block, f"Single lead block format mismatch:\n{block}"
    print("[PASS] Single lead block formatting")

    # 2. Single lead block formatting with missing email/phone
    lead_sparse = {"id": 2, "name": "Usman", "email": None, "phone": "", "status": "contacted"}
    block_sparse = format_lead_block(lead_sparse)
    expected_sparse = (
        "Lead #2\n"
        "Name: Usman\n"
        "Email: N/A\n"
        "Phone: N/A\n"
        "Status: Contacted"
    )
    assert block_sparse == expected_sparse, f"Sparse lead block format mismatch:\n{block_sparse}"
    print("[PASS] Sparse lead block formatting (N/A fallbacks)")

    # 3. Multiple leads clean numbered list
    leads_list = [
        {"id": 1, "name": "Ali Khan", "email": "ali@gmail.com", "phone": "03001234567", "status": "new"},
        {"id": 2, "name": "Sara Ahmed", "email": "sara@gmail.com", "phone": "03009876543", "status": "qualified"}
    ]
    formatted_list = format_leads_list(leads_list)
    assert "1. Lead #1" in formatted_list, "Missing item #1 in numbered list"
    assert "2. Lead #2" in formatted_list, "Missing item #2 in numbered list"
    assert "Name: Ali Khan" in formatted_list
    assert "Name: Sara Ahmed" in formatted_list
    print("[PASS] Multiple leads clean numbered list formatting")

    # 4. Clean raw Python/JSON string output into human readable format
    raw_dict_repr = "[{'id': 1, 'name': 'Ali Khan', 'email': 'ali@gmail.com', 'phone': '03001234567', 'status': 'new'}]"
    cleaned = clean_agent_response(raw_dict_repr)
    assert "Lead #1" in cleaned
    assert "Name: Ali Khan" in cleaned
    assert "[{'id':" not in cleaned
    print("[PASS] Cleaning raw Python list of dicts string")

    raw_json_repr = '[{"id": 1, "name": "Ali Khan", "email": "ali@gmail.com", "phone": "03001234567", "status": "new"}, {"id": 2, "name": "Sara", "email": "sara@gmail.com", "phone": "03009876543", "status": "contacted"}]'
    cleaned_json = clean_agent_response(raw_json_repr)
    assert "1. Lead #1" in cleaned_json
    assert "2. Lead #2" in cleaned_json
    assert '[{"id":' not in cleaned_json
    print("[PASS] Cleaning raw JSON list of dicts string into numbered list")

    # 5. Stripping function_call / debug tool call information
    debug_input = (
        'function_call:\n'
        '{"id": "call_123", "call": "get_all_leads", "arguments": {}}\n\n'
        'Here are the leads:\n\n'
        '1. Lead #1\n'
        '   Name: Ali Khan\n'
        '   Email: ali@gmail.com\n'
        '   Phone: 03001234567\n'
        '   Status: New'
    )
    cleaned_debug = clean_agent_response(debug_input)
    assert "function_call" not in cleaned_debug
    assert "call_123" not in cleaned_debug
    assert "1. Lead #1" in cleaned_debug
    print("[PASS] Stripping function_call debug metadata")

    print("--- ALL RESPONSE FORMATTING UNIT TESTS PASSED ---")

if __name__ == "__main__":
    run_formatting_tests()
