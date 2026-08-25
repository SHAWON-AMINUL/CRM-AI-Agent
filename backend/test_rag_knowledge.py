"""
test_rag_knowledge.py — Unit and Integration tests for Phase 10 RAG Knowledge Base
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

import rag_service
from rag_service import search_company_knowledge
from main import get_ai_client
from agent_router import process_chat_message, SYSTEM_PROMPT


def run_rag_tests():
    print("--- 1. Running RAG Retriever Direct Unit Tests ---")

    # Test 1: Services query
    services_res = search_company_knowledge("What services do we offer?")
    print("\n[RAG SERVICES QUERY OUTPUT]:\n", services_res)
    assert "Custom AI" in services_res or "CRM Automation" in services_res, "Services query failed to retrieve service info"
    print("[PASS] Services retrieval test")

    # Test 2: Pricing query
    pricing_res = search_company_knowledge("What is our pricing policy?")
    print("\n[RAG PRICING QUERY OUTPUT]:\n", pricing_res)
    assert "Starter Plan" in pricing_res or "$499" in pricing_res, "Pricing query failed to retrieve pricing info"
    print("[PASS] Pricing retrieval test")

    # Test 3: Refund query
    refund_res = search_company_knowledge("What is the refund policy?")
    print("\n[RAG REFUND QUERY OUTPUT]:\n", refund_res)
    assert "30-Day" in refund_res or "Refund" in refund_res, "Refund query failed to retrieve refund info"
    print("[PASS] Refund retrieval test")

    # Test 4: Industries query
    industries_res = search_company_knowledge("What industries do we serve?")
    print("\n[RAG INDUSTRIES QUERY OUTPUT]:\n", industries_res)
    assert "E-Commerce" in industries_res or "Healthcare" in industries_res, "Industries query failed to retrieve industry info"
    print("[PASS] Industries retrieval test")

    print("\n--- 2. Running End-to-End Agent Queries (CRM vs RAG) ---")
    client = get_ai_client()
    if not client:
        print("Skipping E2E LLM test — API key not configured")
        return

    # E2E Test 1: RAG Query (Services)
    history1 = [{"role": "system", "content": SYSTEM_PROMPT}]
    reply1 = process_chat_message(client, history1, "What services do we provide?")
    print("\n[AGENT RAG RESPONSE - SERVICES]:\n", reply1)
    assert "AI" in reply1 or "CRM" in reply1, "Agent failed to answer services question using knowledge base"

    # E2E Test 2: RAG Query (Pricing)
    history2 = [{"role": "system", "content": SYSTEM_PROMPT}]
    reply2 = process_chat_message(client, history2, "What is our pricing policy?")
    print("\n[AGENT RAG RESPONSE - PRICING]:\n", reply2)
    assert "Starter" in reply2 or "499" in reply2 or "Plan" in reply2, "Agent failed to answer pricing question using knowledge base"

    # E2E Test 3: CRM Query (Leads)
    history3 = [{"role": "system", "content": SYSTEM_PROMPT}]
    reply3 = process_chat_message(client, history3, "Show all qualified leads")
    print("\n[AGENT CRM RESPONSE - QUALIFIED LEADS]:\n", reply3)
    assert "Lead #" in reply3 or "No leads" in reply3, "Agent failed to handle CRM query"

    print("\n--- ALL PHASE 10 RAG KNOWLEDGE BASE TESTS PASSED SUCCESSFULLY ---")


if __name__ == "__main__":
    run_rag_tests()
