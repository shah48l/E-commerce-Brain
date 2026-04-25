import sys

print("1-config", flush=True)
from app.core.config import get_settings
s = get_settings()

print("2-session", flush=True)
from app.db.session import AsyncSessionLocal

print("3-openai", flush=True)
from openai import AsyncAzureOpenAI

print("4-ltm", flush=True)
from app.memory.long_term import long_term_memory

print("5-tools", flush=True)
from app.tools.sales_tools import compare_revenue

print("6-orchestrator", flush=True)
from app.agents.orchestrator import investigation_graph

print("7-ALL DONE", flush=True)
