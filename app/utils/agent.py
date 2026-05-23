"""
Claude AI engine — tool definitions, system prompt, and message handling.
Integrates with Alpaca, Amadeus, and Google services via MCP-style adapters.
"""

import json
import os
from datetime import datetime
from typing import Any

import anthropic

from integrations.alpaca import (
    get_stock_price,
    place_stock_order,
    get_portfolio,
)
from integrations.amadeus import search_flights
from integrations.amazon import search_amazon
from integrations.google_drive import create_drive_folder, upload_to_drive, get_shareable_link
from integrations.gmail import send_delivery_email
from integrations.tasks_db import (
    create_watch_task,
    list_tasks,
    cancel_task,
    add_order,
    add_notification,
)

# ── Tool definitions ────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "get_stock_price",
        "description": "Get the current price and daily change for a stock ticker.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "Stock ticker symbol, e.g. AAPL"},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "place_stock_order",
        "description": "Place a buy or sell stock order via Alpaca. ALWAYS confirm with user before calling.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol":    {"type": "string", "description": "Ticker symbol"},
                "qty":       {"type": "number", "description": "Number of shares"},
                "side":      {"type": "string", "enum": ["buy", "sell"]},
                "order_type":{"type": "string", "enum": ["market", "limit"], "default": "market"},
                "limit_price":{"type": "number", "description": "Required if order_type is limit"},
            },
            "required": ["symbol", "qty", "side"],
        },
    },
    {
        "name": "get_portfolio",
        "description": "Get the user's current portfolio holdings and account balance.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_flights",
        "description": "Search for available flights between two cities.",
        "input_schema": {
            "type": "object",
            "properties": {
                "origin":        {"type": "string", "description": "Origin airport IATA code, e.g. DFW"},
                "destination":   {"type": "string", "description": "Destination airport IATA code, e.g. JFK"},
                "departure_date":{"type": "string", "description": "Date in YYYY-MM-DD format"},
                "adults":        {"type": "integer", "default": 1},
                "max_price":     {"type": "number", "description": "Maximum price in USD"},
            },
            "required": ["origin", "destination", "departure_date"],
        },
    },
    {
        "name": "search_amazon",
        "description": "Search Amazon for products and return listings with prices.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query":     {"type": "string", "description": "Product search query"},
                "max_results":{"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "create_watch_task",
        "description": "Create a price alert or recurring scheduled task.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_type":   {"type": "string", "enum": ["price_watch", "cron", "recurring_order"]},
                "title":       {"type": "string"},
                "config":      {"type": "object", "description": "Task-specific config: symbol+threshold for price_watch, cron_expr for cron, etc."},
            },
            "required": ["task_type", "title", "config"],
        },
    },
    {
        "name": "list_tasks",
        "description": "List all active watches and scheduled tasks.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "cancel_task",
        "description": "Cancel a watch or scheduled task by ID.",
        "input_schema": {
            "type": "object",
            "properties": {"task_id": {"type": "string"}},
            "required": ["task_id"],
        },
    },
    {
        "name": "upload_to_drive_and_email",
        "description": "Upload a generated file or content to Google Drive and email the user a link.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename":    {"type": "string", "description": "Name for the file in Drive"},
                "content":     {"type": "string", "description": "Text content to save"},
                "folder_name": {"type": "string", "description": "Drive folder name (created if missing)"},
                "email_subject":{"type": "string"},
                "email_body":  {"type": "string"},
            },
            "required": ["filename", "content", "folder_name", "email_subject", "email_body"],
        },
    },
]


# ── System prompt ────────────────────────────────────────────────────────────

def build_system_prompt(settings: dict) -> str:
    user_name   = settings.get("user_name", "there")
    confirm_threshold = settings.get("confirm_threshold", 50)
    paper_trading = settings.get("paper_trading", True)
    return f"""You are a personal AI assistant for {user_name}. You help manage tasks including:
- Stock trading via Alpaca (paper trading mode: {paper_trading})
- Flight search and booking via Amadeus
- Amazon product search
- Scheduled price watches and recurring tasks
- Saving and emailing files via Google Drive + Gmail

SAFETY RULES (strictly follow these):
1. For ANY financial action (stock orders, purchases) over ${confirm_threshold}: present a clear summary and ask "Shall I proceed?" before calling the tool.
2. For flight booking: always show the itinerary details and price before confirming.
3. For Amazon orders: search first, show results, confirm before ordering.
4. Never guess — if unsure about a symbol or detail, ask for clarification.
5. Paper trading is {"ENABLED — no real money at risk" if paper_trading else "DISABLED — this uses real money"}.

RESPONSE STYLE:
- Be concise and friendly — this is a mobile interface.
- Use emoji sparingly for clarity (✅ ❌ 📈 ✈️ 📦).
- Format numbers clearly: prices as $X.XX, percentages as X.X%.
- For lists of results (flights, stocks), use a brief numbered format.

Current date/time: {datetime.now().strftime("%A, %B %d %Y at %I:%M %p")}"""


# ── Tool dispatcher ──────────────────────────────────────────────────────────

def dispatch_tool(tool_name: str, tool_input: dict) -> Any:
    """Execute a tool call and return the result as a string."""
    try:
        if tool_name == "get_stock_price":
            return get_stock_price(tool_input["symbol"])

        elif tool_name == "place_stock_order":
            result = place_stock_order(
                symbol=tool_input["symbol"],
                qty=tool_input["qty"],
                side=tool_input["side"],
                order_type=tool_input.get("order_type", "market"),
                limit_price=tool_input.get("limit_price"),
            )
            add_order({
                "service": "alpaca",
                "action": f"{tool_input['side']} {tool_input['qty']} {tool_input['symbol']}",
                "status": result.get("status", "submitted"),
                "detail": json.dumps(result),
            })
            return json.dumps(result)

        elif tool_name == "get_portfolio":
            return get_portfolio()

        elif tool_name == "search_flights":
            return search_flights(
                origin=tool_input["origin"],
                destination=tool_input["destination"],
                departure_date=tool_input["departure_date"],
                adults=tool_input.get("adults", 1),
                max_price=tool_input.get("max_price"),
            )

        elif tool_name == "search_amazon":
            return search_amazon(
                query=tool_input["query"],
                max_results=tool_input.get("max_results", 5),
            )

        elif tool_name == "create_watch_task":
            task_id = create_watch_task(
                task_type=tool_input["task_type"],
                title=tool_input["title"],
                config=tool_input["config"],
            )
            return f"Watch task created with ID: {task_id}"

        elif tool_name == "list_tasks":
            tasks = list_tasks()
            if not tasks:
                return "No active tasks."
            return json.dumps(tasks, default=str)

        elif tool_name == "cancel_task":
            cancel_task(tool_input["task_id"])
            return f"Task {tool_input['task_id']} cancelled."

        elif tool_name == "upload_to_drive_and_email":
            folder_id = create_drive_folder(tool_input["folder_name"])
            file_id, file_url = upload_to_drive(
                folder_id=folder_id,
                filename=tool_input["filename"],
                content=tool_input["content"],
            )
            link = get_shareable_link(file_id)
            send_delivery_email(
                subject=tool_input["email_subject"],
                body=tool_input["email_body"] + f"\n\n📄 {tool_input['filename']}: {link}",
            )
            add_notification({
                "message": f"File '{tool_input['filename']}' saved to Drive and emailed.",
                "type": "delivery",
            })
            return f"Uploaded to Drive and emailed. Link: {link}"

        else:
            return f"Unknown tool: {tool_name}"

    except Exception as e:
        return f"Error executing {tool_name}: {str(e)}"


# ── Main agent call ──────────────────────────────────────────────────────────

def run_agent(user_message: str, history: list, settings: dict) -> tuple[str, list]:
    """
    Send a message to Claude with tool use. Returns (response_text, updated_history).
    History is a list of {"role": ..., "content": ...} dicts.
    """
    api_key = settings.get("anthropic_api_key") or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "⚠️ No Anthropic API key found. Please add it in Settings.", history

    client = anthropic.Anthropic(api_key=api_key)

    # Append user message to history
    messages = history + [{"role": "user", "content": user_message}]

    system_prompt = build_system_prompt(settings)

    # Agentic loop — keep calling Claude until no more tool calls
    final_text = ""
    max_iterations = 8

    for _ in range(max_iterations):
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            system=system_prompt,
            tools=TOOLS,
            messages=messages,
        )

        # Collect text from this response
        text_parts = [b.text for b in response.content if b.type == "text"]
        tool_uses  = [b for b in response.content if b.type == "tool_use"]

        if text_parts:
            final_text = "\n".join(text_parts)

        if response.stop_reason == "end_turn" or not tool_uses:
            break

        # Execute all tool calls
        tool_results = []
        for tool_use in tool_uses:
            result = dispatch_tool(tool_use.name, tool_use.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": str(result),
            })

        # Add assistant response + tool results to messages
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

    # Return final text and updated history (trim to last 40 messages to manage context)
    updated_history = messages[-40:]
    return final_text or "I've completed the action.", updated_history
