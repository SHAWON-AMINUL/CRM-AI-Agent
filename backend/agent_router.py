"""
agent_router.py — Integrates CRM Python tools with Hugging Face OpenAI-compatible API.
Supports tool calling and fallback intent parsing to execute real Python functions.
"""

import json
import re
from openai import OpenAI
import crm_tools
import rag_service

# Define tools schema for OpenAI / Hugging Face API
CRM_TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "create_lead",
            "description": "Create a new lead in the CRM database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Full name of the lead"},
                    "email": {"type": "string", "description": "Email address of the lead"},
                    "phone": {"type": "string", "description": "Phone number of the lead"},
                    "status": {"type": "string", "description": "Status (e.g. new, contacted, qualified, lost)"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_all_leads",
            "description": "Retrieve all leads from the CRM database.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_lead",
            "description": "Retrieve a specific lead by ID from the CRM database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lead_id": {"type": "integer", "description": "The ID of the lead to retrieve"}
                },
                "required": ["lead_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_lead",
            "description": "Update an existing lead's status, name, email, or phone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lead_id": {"type": "integer", "description": "The ID of the lead to update"},
                    "name": {"type": "string", "description": "Updated name"},
                    "email": {"type": "string", "description": "Updated email"},
                    "phone": {"type": "string", "description": "Updated phone"},
                    "status": {"type": "string", "description": "Updated status"}
                },
                "required": ["lead_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_lead",
            "description": "Delete a lead from the CRM database by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lead_id": {"type": "integer", "description": "The ID of the lead to delete"}
                },
                "required": ["lead_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_leads_by_status",
            "description": "Retrieve leads with a specific status directly using optimized SQLite query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "description": "Status filter (e.g. new, contacted, qualified, lost)"}
                },
                "required": ["status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "count_leads_by_status",
            "description": "Count total number of leads with a specific status using optimized SQLite COUNT query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "description": "Status filter (e.g. new, contacted, qualified, lost)"}
                },
                "required": ["status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_leads_by_name",
            "description": "Search leads matching a name substring directly using optimized SQLite LIKE query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Name or substring to search for"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_company_knowledge",
            "description": "Search company knowledge base documents for information about services, pricing, refund policy, and industries served.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query or topic to look up in company documents"}
                },
                "required": ["query"]
            }
        }
    }
]

SYSTEM_PROMPT = """You are an intelligent CRM and Company AI assistant with access to real SQLite database tools and a RAG Knowledge Base.
You can create, retrieve, update, and delete leads, as well as answer company-knowledge questions using local documentation.

CRM Tools:
- create_lead(name, email="", phone="", status="new")
- get_all_leads()
- get_lead(lead_id)
- get_leads_by_status(status)
- count_leads_by_status(status)
- search_leads_by_name(name)
- update_lead(lead_id, name=None, email=None, phone=None, status=None)
- delete_lead(lead_id)

Company Knowledge Base Tool (RAG):
- search_company_knowledge(query)
Call search_company_knowledge whenever the user asks about company services, pricing tiers, refund policy, cancellation terms, industries served, or company FAQs.

CRITICAL QUERY OPTIMIZATION RULE:
Do NOT use get_all_leads() when filtering by status, counting by status, or searching by name.
Always call the specialized function: get_leads_by_status, count_leads_by_status, or search_leads_by_name.

CRITICAL RESPONSE FORMATTING RULES:
Never return raw JSON, Python dictionaries, lists of dicts (e.g. [{'id': 1...}]), markdown tables, or debugging code.
DO NOT output any tool/function call details (such as function_call: {...}, tool_call tags, or arguments JSON) in your text response.
Always present leads in clean, concise, human-readable plain text.

1. For a single lead or lead detail:
Lead #<id>
Name: <name>
Email: <email or N/A>
Phone: <phone or N/A>
Status: <Status in Title Case>

Example:
Lead #1
Name: Ali Khan
Email: ali@gmail.com
Phone: 03001234567
Status: New

2. For multiple leads:
Use a clean numbered list where each item shows the formatted lead block:
1. Lead #1
   Name: Ali Khan
   Email: ali@gmail.com
   Phone: 03001234567
   Status: New

2. Lead #2
   Name: Sara Ahmed
   Email: sara@gmail.com
   Phone: 03009876543
   Status: Contacted

3. For create / update / delete actions:
Give a short confirmation first, followed by the lead details (for create/update) or a brief confirmation message (for delete).
Examples:
- Create confirmation:
Lead created successfully!

Lead #1
Name: Ali Khan
Email: ali@gmail.com
Phone: 03001234567
Status: New

- Update confirmation:
Lead #1 updated successfully!

Lead #1
Name: Ali Khan
Email: ali@gmail.com
Phone: 03001234567
Status: Contacted

- Delete confirmation:
Lead #1 deleted successfully.
"""


def execute_tool_call(func_name: str, arguments: dict):
    """Execute real Python function from crm_tools or rag_service modules."""
    if func_name == "create_lead":
        return crm_tools.create_lead(
            name=arguments.get("name"),
            email=arguments.get("email", ""),
            phone=arguments.get("phone", ""),
            status=arguments.get("status", "new")
        )
    elif func_name == "get_all_leads":
        return crm_tools.get_all_leads()
    elif func_name == "get_lead":
        lead_id = int(arguments.get("lead_id"))
        return crm_tools.get_lead(lead_id)
    elif func_name == "get_leads_by_status":
        return crm_tools.get_leads_by_status(status=arguments.get("status", ""))
    elif func_name == "count_leads_by_status":
        return crm_tools.count_leads_by_status(status=arguments.get("status", ""))
    elif func_name == "search_leads_by_name":
        return crm_tools.search_leads_by_name(name=arguments.get("name", ""))
    elif func_name == "search_company_knowledge":
        return rag_service.search_company_knowledge(query=arguments.get("query", ""))
    elif func_name == "update_lead":
        lead_id = int(arguments.get("lead_id"))
        return crm_tools.update_lead(
            lead_id=lead_id,
            name=arguments.get("name"),
            email=arguments.get("email"),
            phone=arguments.get("phone"),
            status=arguments.get("status")
        )
    elif func_name == "delete_lead":
        lead_id = int(arguments.get("lead_id"))
        return crm_tools.delete_lead(lead_id)
    else:
        raise ValueError(f"Unknown tool: {func_name}")


def format_lead_block(lead: dict) -> str:
    """Helper to format a single lead dictionary into clean human-readable text."""
    if not lead or not isinstance(lead, dict):
        return ""
    lead_id = lead.get("id", "N/A")
    name = lead.get("name") or "N/A"
    email = lead.get("email") or "N/A"
    phone = lead.get("phone") or "N/A"
    raw_status = lead.get("status") or "new"
    status_str = str(raw_status).strip().capitalize()

    return (
        f"Lead #{lead_id}\n"
        f"Name: {name}\n"
        f"Email: {email}\n"
        f"Phone: {phone}\n"
        f"Status: {status_str}"
    )


def format_leads_list(leads: list) -> str:
    """Helper to format multiple leads into a clean numbered list."""
    if not leads:
        return "No leads found in the database."
    if len(leads) == 1:
        return format_lead_block(leads[0])

    blocks = []
    for idx, lead in enumerate(leads, 1):
        lead_id = lead.get("id", "N/A")
        name = lead.get("name") or "N/A"
        email = lead.get("email") or "N/A"
        phone = lead.get("phone") or "N/A"
        raw_status = lead.get("status") or "new"
        status_str = str(raw_status).strip().capitalize()

        block = (
            f"{idx}. Lead #{lead_id}\n"
            f"   Name: {name}\n"
            f"   Email: {email}\n"
            f"   Phone: {phone}\n"
            f"   Status: {status_str}"
        )
        blocks.append(block)
    return "\n\n".join(blocks)


def clean_agent_response(response: str) -> str:
    """
    Sanitize and format the AI agent's response.
    Removes debug information, internal function_call details, tool tags, and raw JSON dicts,
    returning only the final clean human-readable response.
    """
    if not response or not isinstance(response, str):
        return ""

    text = response.strip()

    # 1. Remove XML/tag-based tool calls e.g., <tool_call>...</tool_call>, <function_call>...</function_call>
    text = re.sub(r"<(?:tool_call|function_call|tool_response)>[\s\S]*?</(?:tool_call|function_call|tool_response)>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<(?:tool_call|function_call|tool_response)>[\s\S]*$", "", text, flags=re.IGNORECASE)

    # 2. Remove 'function_call:' blocks e.g. function_call: {"id":..., "call":...} or function_call:\n{...}
    text = re.sub(r"function_call\s*:\s*\{[\s\S]*?\}(?=\n\n|\n[A-Z]|$)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"function_call\s*:\s*[\s\S]*?(?=\n[A-Z0-9#\d]|\n\n|$)", "", text, flags=re.IGNORECASE)

    # 3. Remove raw tool call JSON objects with function names (e.g. {"name": "get_all_leads", ...} or {"id": ..., "call": ...})
    text = re.sub(r"\{\s*\"(?:name|function|id|call)\"\s*:\s*\"(?:create_lead|get_all_leads|get_lead|update_lead|delete_lead|call_[\w]+)[\s\S]*?\}", "", text, flags=re.IGNORECASE)

    # 4. Remove lines matching debug prefixes (e.g. "function_call:", "tool_call:", "arguments:", "Action:")
    lines = []
    for line in text.splitlines():
        trimmed = line.strip()
        if re.match(r"^(?:function_call|tool_call|arguments|tool_result|action_input)\s*[:=]", trimmed, re.IGNORECASE):
            continue
        lines.append(line)
    text = "\n".join(lines).strip()

    # 5. Check if the remaining text is pure JSON or python list/dict representing leads data
    code_block_match = re.search(r"```(?:json|python)?\s*([\s\S]*?)\s*```", text)
    target_str = code_block_match.group(1).strip() if code_block_match else text

    parsed_data = None
    if (target_str.startswith("[") and target_str.endswith("]")) or (target_str.startswith("{") and target_str.endswith("}")):
        try:
            parsed_data = json.loads(target_str)
        except Exception:
            try:
                import ast
                parsed_data = ast.literal_eval(target_str)
            except Exception:
                parsed_data = None

    if parsed_data is not None:
        if isinstance(parsed_data, list):
            if all(isinstance(item, dict) and ("name" in item or "id" in item) for item in parsed_data):
                return format_leads_list(parsed_data)
        elif isinstance(parsed_data, dict):
            if "name" in parsed_data or "id" in parsed_data:
                return format_lead_block(parsed_data)

    return text.strip()


def process_chat_message(client: OpenAI, history: list, user_message: str) -> str:
    """
    Process message with Hugging Face model + real SQLite CRM tools.
    Updates `history` in-place and returns assistant reply string.
    """
    # 1. Append user message
    history.append({"role": "user", "content": user_message})

    try:
        # First attempt native tool calling with Hugging Face router model
        completion = client.chat.completions.create(
            model="Qwen/Qwen2.5-72B-Instruct",
            messages=history,
            tools=CRM_TOOLS_SCHEMA,
            tool_choice="auto"
        )
        
        message = completion.choices[0].message
        
        # Check if the AI wants to call a tool
        if hasattr(message, 'tool_calls') and message.tool_calls:
            # Convert tool calls message to dict format for history
            tool_call_msg = {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    } for tc in message.tool_calls
                ]
            }
            history.append(tool_call_msg)

            # Execute each tool call against SQLite database
            for tc in message.tool_calls:
                func_name = tc.function.name
                args = json.loads(tc.function.arguments) if isinstance(tc.function.arguments, str) else tc.function.arguments
                
                tool_result = execute_tool_call(func_name, args)
                
                # Append tool response to history
                history.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(tool_result, default=str)
                })

            # Get final AI answer after tool execution
            second_completion = client.chat.completions.create(
                model="Qwen/Qwen2.5-72B-Instruct",
                messages=history
            )
            final_reply = second_completion.choices[0].message.content or ""
            cleaned_reply = clean_agent_response(final_reply)
            history.append({"role": "assistant", "content": cleaned_reply})
            return cleaned_reply

        else:
            # Normal text response (no tool needed)
            ai_reply = message.content or ""
            cleaned_reply = clean_agent_response(ai_reply)
            history.append({"role": "assistant", "content": cleaned_reply})
            return cleaned_reply

    except Exception as e:
        # Fallback to direct intent matching if API doesn't support native tool schema
        try:
            return fallback_intent_execution(client, history, user_message, str(e))
        except Exception as inner_e:
            history.pop()
            raise inner_e


def fallback_intent_execution(client: OpenAI, history: list, user_message: str, original_err: str) -> str:
    """
    Fallback deterministic tool dispatch if native tools parameter is rejected by HF router API.
    Executes real SQLite CRM function and generates AI response.
    """
    msg_lower = user_message.lower().strip()

    # Rule 1: Create lead
    match_create = re.search(r"create\s+(?:a\s+)?lead\s+(?:for\s+)?([A-Za-z0-9\s]+)", msg_lower)
    if match_create:
        name = match_create.group(1).strip().title()
        result = crm_tools.create_lead(name=name)
        reply = f"Lead created successfully!\n\n{format_lead_block(result)}"
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 2: Show all leads
    if "show all leads" in msg_lower or "list all leads" in msg_lower or "get all leads" in msg_lower or "view leads" in msg_lower:
        leads = crm_tools.get_all_leads()
        reply = format_leads_list(leads)
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 3: Show lead X
    match_show = re.search(r"(?:show|get|view)\s+lead\s+(\d+)", msg_lower)
    if match_show:
        lead_id = int(match_show.group(1))
        lead = crm_tools.get_lead(lead_id)
        if lead:
            reply = format_lead_block(lead)
        else:
            reply = f"Lead #{lead_id} was not found in the database."
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 4: Update lead X status to Y
    match_update = re.search(r"update\s+lead\s+(\d+)\s+status\s+to\s+([A-Za-z0-9_-]+)", msg_lower)
    if match_update:
        lead_id = int(match_update.group(1))
        new_status = match_update.group(2).strip().lower()
        updated = crm_tools.update_lead(lead_id, status=new_status)
        if updated:
            reply = f"Lead #{lead_id} status updated to {new_status}.\n\n{format_lead_block(updated)}"
        else:
            reply = f"Lead #{lead_id} was not found in the database."
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 5: Delete lead X
    match_delete = re.search(r"delete\s+lead\s+(\d+)", msg_lower)
    if match_delete:
        lead_id = int(match_delete.group(1))
        success = crm_tools.delete_lead(lead_id)
        if success:
            reply = f"Lead #{lead_id} deleted successfully."
        else:
            reply = f"Lead #{lead_id} was not found in the database."
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 6: Count leads by status
    match_count = re.search(r"count\s+(?:all\s+)?leads\s+(?:with\s+status\s+|by\s+status\s+|status\s+)?([A-Za-z0-9_-]+)", msg_lower)
    if match_count:
        status_val = match_count.group(1).strip()
        res = crm_tools.count_leads_by_status(status=status_val)
        reply = f"Total leads with status '{res['status']}': {res['count']}"
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 7: Get leads by status
    match_status = re.search(r"(?:show|get|view|list)\s+([A-Za-z0-9_-]+)\s+leads", msg_lower)
    if match_status and match_status.group(1).lower() not in ["all", "the", "my"]:
        status_val = match_status.group(1).strip()
        leads = crm_tools.get_leads_by_status(status=status_val)
        reply = format_leads_list(leads)
        history.append({"role": "assistant", "content": reply})
        return reply

    # Rule 8: Search leads by name
    match_search = re.search(r"(?:search|find)\s+leads?\s+(?:named\s+|by\s+name\s+|name\s+)?([A-Za-z0-9\s]+)", msg_lower)
    if match_search:
        name_val = match_search.group(1).strip()
        leads = crm_tools.search_leads_by_name(name=name_val)
        reply = format_leads_list(leads)
        history.append({"role": "assistant", "content": reply})
        return reply

    # Standard LLM fallback if message is generic chat
    completion = client.chat.completions.create(
        model="Qwen/Qwen2.5-72B-Instruct",
        messages=history
    )
    reply = clean_agent_response(completion.choices[0].message.content or "")
    history.append({"role": "assistant", "content": reply})
    return reply

