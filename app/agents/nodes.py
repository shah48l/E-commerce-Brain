from datetime import date, datetime
from app.agents.state import AgentState
from app.db.session import AsyncSessionLocal
from app.tools.sales_tools import (
    get_daily_revenue,
    compare_revenue,
    get_revenue_by_product
)
from app.tools.inventory_tools import (
    get_low_stock_products,
    get_stockout_impact
)
from app.tools.marketing_tools import (
    get_paused_campaigns,
    get_campaign_performance_summary
)
from app.tools.support_tools import (
    get_ticket_volume,
    get_issue_breakdown,
    get_sentiment_summary
)
from app.memory.long_term import long_term_memory
from openai import AsyncAzureOpenAI
from app.core.config import get_settings
from loguru import logger

settings = get_settings()

client = AsyncAzureOpenAI(
    api_key=settings.DIAL_API_KEY,
    api_version=settings.DIAL_API_VERSION,
    azure_endpoint=settings.DIAL_BASE_URL
)
def parse_date(date_str: str) -> date:
    return datetime.strptime(date_str, "%Y-%m-%d").date()


async def sales_node(state: AgentState) -> AgentState:
    logger.info(f"📉 Sales Agent waking up — investigating {state['target_date']}")
    target_date = parse_date(state["target_date"])

    async with AsyncSessionLocal() as session:
        daily = await get_daily_revenue(session, target_date)
        comparison = await compare_revenue(session, target_date)
        by_product = await get_revenue_by_product(session, target_date)

    pct_change = comparison.get('pct_change', 0)
    is_drop = comparison.get('is_drop', False)

    findings = {
        "daily_revenue": daily,
        "comparison": comparison,
        "by_product": by_product[:5],
        "summary": (
            f"Revenue on {target_date}: ${daily['total_revenue']:,.2f}. "
            f"Change vs 7-day avg: {pct_change}%. "
            f"Drop detected: {is_drop}"
        )
    }

    logger.info(f"📉 Sales Agent found: {findings['summary']}")
    return {**state, "sales_findings": findings}


async def inventory_node(state: AgentState) -> AgentState:
    logger.info("📦 Inventory Agent checking stock levels across all products")
    target_date = parse_date(state["target_date"])

    async with AsyncSessionLocal() as session:
        low_stock = await get_low_stock_products(session, threshold=20)
        impact = await get_stockout_impact(session, target_date)

    findings = {
        "low_stock_products": low_stock,
        "stockout_impact": impact,
        "summary": (
            f"Found {len(low_stock)} low stock products. "
            f"Critical stockout impact: {impact['impact']}"
        )
    }

    logger.info(f"📦 Inventory Agent found: {findings['summary']}")
    return {**state, "inventory_findings": findings}


async def marketing_node(state: AgentState) -> AgentState:
    logger.info("📣 Marketing Agent scanning campaigns for issues")
    target_date = parse_date(state["target_date"])

    async with AsyncSessionLocal() as session:
        paused = await get_paused_campaigns(session, target_date)
        performance = await get_campaign_performance_summary(session)

    findings = {
        "paused_campaigns": paused,
        "performance_summary": performance,
        "summary": (
            f"Found {len(paused)} paused campaigns. "
            f"Channels affected: "
            f"{[c['channel'] for c in paused]}"
        )
    }

    logger.info(f"📣 Marketing Agent found: {findings['summary']}")
    return {**state, "marketing_findings": findings}


async def support_node(state: AgentState) -> AgentState:
    logger.info("💬 Support Agent reviewing customer complaints")
    target_date = parse_date(state["target_date"])

    async with AsyncSessionLocal() as session:
        volume = await get_ticket_volume(session, target_date)
        issues = await get_issue_breakdown(session, target_date)
        sentiment = await get_sentiment_summary(session, target_date)

    findings = {
        "ticket_volume": volume,
        "issue_breakdown": issues,
        "sentiment": sentiment,
        "summary": (
            f"Tickets on {target_date}: {volume['ticket_count']} "
            f"(vs avg {volume['prev_7d_avg']}). "
            f"Change: {volume['pct_change']}%. "
            f"Dominant sentiment: {sentiment['dominant_sentiment']}"
        )
    }

    logger.info(f"💬 Support Agent found: {findings['summary']}")
    return {**state, "support_findings": findings}


async def synthesis_node(state: AgentState) -> AgentState:
    logger.info("🧠 Synthesis Agent connecting the dots across all findings")

    prompt = f"""You are an e-commerce operations analyst.

Analyze these findings and provide a concise root cause analysis:

SALES: {state['sales_findings']['summary']}
INVENTORY: {state['inventory_findings']['summary']}
MARKETING: {state['marketing_findings']['summary']}
SUPPORT: {state['support_findings']['summary']}

Provide:
1. Root cause (2-3 sentences)
2. Contributing factors (bullet points)
3. Severity: LOW/MEDIUM/HIGH

Be concise and specific."""

    response = await client.chat.completions.create(
        model=settings.DIAL_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )

    root_cause = response.choices[0].message.content
    logger.success("🧠 Root cause identified — synthesis complete")
    return {**state, "root_cause": root_cause}

async def memory_node(state: AgentState) -> AgentState:
    logger.info("💾 Memory Agent searching for similar past incidents")

    pct_change = state['sales_findings']['comparison'].get('pct_change', 'unknown')
    query = (
        f"sales drop {pct_change}% "
        f"inventory stockout campaigns paused"
    )

    similar = await long_term_memory.find_similar_incidents(
        query=query,
        n_results=2
    )

    logger.info(f"💾 Memory Agent found {len(similar)} similar incidents")
    return {**state, "similar_incidents": similar}


async def action_proposal_node(state: AgentState) -> AgentState:
    logger.info("🛠️ Action Agent proposing corrective measures")

    actions = []

    # Inventory-based actions
    inv = state.get("inventory_findings", {})
    stockout = inv.get("stockout_impact", {})
    for product in stockout.get("critical_products", []):
        actions.append({
            "action_id": f"restock_{product['sku']}",
            "type": "restock",
            "description": (
                f"Restock {product['name']} — "
                f"current stock: {product['stock_level']} units"
            ),
            "impact": "high",
            "requires_approval": True
        })

    # Marketing-based actions
    mkt = state.get("marketing_findings", {})
    for campaign in mkt.get("paused_campaigns", []):
        actions.append({
            "action_id": f"resume_campaign_{campaign['id']}",
            "type": "resume_campaign",
            "description": f"Resume paused campaign: {campaign['name']}",
            "impact": "medium",
            "requires_approval": True
        })

    # Always suggest discount if drop detected
    if state["sales_findings"]["comparison"].get("is_drop", False):
        actions.append({
            "action_id": "apply_discount",
            "type": "discount",
            "description": "Apply 10% discount on affected products for 48hrs",
            "impact": "medium",
            "requires_approval": True
        })

    logger.success(f"🛠️ {len(actions)} actions ready for human approval")
    return {
        **state,
        "proposed_actions": actions,
        "requires_approval": True
    }


async def response_node(state: AgentState) -> AgentState:
    logger.info("📝 Formatting final investigation report")

    similar_text = ""
    if state.get("similar_incidents"):
        top = state["similar_incidents"][0]
        similar_text = (
            f"\n\nSimilar past incident: "
            f"{top['metadata']['title']} "
            f"(similarity: {top['similarity_score']})"
        )

    final = f"""
INVESTIGATION COMPLETE
═══════════════════════════════════

Query: {state['user_query']}
Date: {state['target_date']}

ROOT CAUSE:
{state['root_cause']}

PROPOSED ACTIONS ({len(state.get('proposed_actions', []))} actions):
{chr(10).join([f"• {a['description']}" for a in state.get('proposed_actions', [])])}
{similar_text}

⚠️  Human approval required before executing actions.
"""

    logger.success("✅ Investigation complete — awaiting human decision")
    return {
        **state,
        "final_response": final,
        "investigation_complete": True
    }