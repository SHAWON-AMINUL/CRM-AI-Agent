"""
test_crm_tools.py — Independent test suite for CRM functions.
"""

import os
import sys

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.dirname(__file__))

import crm_tools

def run_tests():
    print("--- Starting CRM Tools Unit Tests ---")
    
    # 1. create_lead
    lead = crm_tools.create_lead(name="Ali", email="ali@example.com", phone="1234567890", status="new")
    assert lead is not None, "Failed to create lead"
    assert lead["name"] == "Ali", f"Expected name 'Ali', got {lead['name']}"
    lead_id = lead["id"]
    print(f"[PASS] create_lead: Created lead ID {lead_id} ({lead['name']})")

    # 2. get_lead
    fetched = crm_tools.get_lead(lead_id)
    assert fetched is not None and fetched["id"] == lead_id, "Failed to get lead"
    print(f"[PASS] get_lead: Retrieved lead ID {lead_id}")

    # 3. get_all_leads
    all_leads = crm_tools.get_all_leads()
    assert len(all_leads) >= 1, "get_all_leads returned empty"
    print(f"[PASS] get_all_leads: Found {len(all_leads)} lead(s)")

    # 4. update_lead
    updated = crm_tools.update_lead(lead_id, status="contacted")
    assert updated is not None and updated["status"] == "contacted", "Failed to update lead status"
    print(f"[PASS] update_lead: Updated status to '{updated['status']}'")

    # 5. Specialized query: get_leads_by_status
    contacted_leads = crm_tools.get_leads_by_status("contacted")
    assert any(l["id"] == lead_id for l in contacted_leads), "get_leads_by_status failed to find lead"
    print(f"[PASS] get_leads_by_status: Found {len(contacted_leads)} lead(s) with status 'contacted'")

    # 6. Specialized query: count_leads_by_status
    count_res = crm_tools.count_leads_by_status("contacted")
    assert count_res["count"] >= 1, "count_leads_by_status returned 0"
    print(f"[PASS] count_leads_by_status: Counted {count_res['count']} lead(s)")

    # 7. Specialized query: search_leads_by_name
    search_res = crm_tools.search_leads_by_name("Ali")
    assert any(l["id"] == lead_id for l in search_res), "search_leads_by_name failed to find lead"
    print(f"[PASS] search_leads_by_name: Found {len(search_res)} lead(s) matching 'Ali'")

    # 8. delete_lead
    deleted = crm_tools.delete_lead(lead_id)
    assert deleted is True, "Failed to delete lead"
    assert crm_tools.get_lead(lead_id) is None, "Lead still exists after delete"
    print(f"[PASS] delete_lead: Successfully deleted lead ID {lead_id}")

    print("--- ALL CRM TOOL TESTS PASSED SUCCESSFULLY ---")

if __name__ == "__main__":
    run_tests()
