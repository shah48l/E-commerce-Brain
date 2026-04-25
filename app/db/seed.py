import asyncio
import random
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.db.models import (
    Product, DailySale, Campaign,
    SupportTicket, Incident
)

# Reproducible randomness — same data every run
random.seed(42)

# ─── Constants ────────────────────────────────────────
START_DATE = date(2024, 10, 1)
END_DATE = date(2025, 4, 6)
DROP_DATE = date(2025, 4, 5)  # The day sales dropped — demo target

REGIONS = ["North", "South", "East", "West"]

PRODUCTS = [
    {"name": "Wireless Headphones Pro", "category": "Electronics",
     "sku": "ELEC-001", "price": 129.99, "stock": 450, "reorder": 50},
    {"name": "Ergonomic Office Chair", "category": "Furniture",
     "sku": "FURN-001", "price": 299.99, "stock": 12, "reorder": 30},
    {"name": "Yoga Mat Premium", "category": "Sports",
     "sku": "SPRT-001", "price": 49.99, "stock": 8, "reorder": 40},
    {"name": "Stainless Steel Bottle", "category": "Kitchen",
     "sku": "KTCH-001", "price": 24.99, "stock": 320, "reorder": 60},
    {"name": "Mechanical Keyboard", "category": "Electronics",
     "sku": "ELEC-002", "price": 89.99, "stock": 15, "reorder": 45},
    {"name": "Running Shoes X1", "category": "Sports",
     "sku": "SPRT-002", "price": 119.99, "stock": 6, "reorder": 50},
    {"name": "Coffee Maker Deluxe", "category": "Kitchen",
     "sku": "KTCH-002", "price": 79.99, "stock": 280, "reorder": 40},
    {"name": "Standing Desk Pro", "category": "Furniture",
     "sku": "FURN-002", "price": 499.99, "stock": 45, "reorder": 20},
    {"name": "Bluetooth Speaker", "category": "Electronics",
     "sku": "ELEC-003", "price": 59.99, "stock": 9, "reorder": 55},
    {"name": "Resistance Bands Set", "category": "Sports",
     "sku": "SPRT-003", "price": 29.99, "stock": 180, "reorder": 70},
]

# Products that go out of stock on DROP_DATE (creates the story)
STOCKOUT_PRODUCTS = ["ELEC-001", "ELEC-002", "SPRT-002"]


# ─── Helpers ──────────────────────────────────────────
def is_drop_date(d: date) -> bool:
    return d == DROP_DATE


def is_near_drop(d: date) -> bool:
    return DROP_DATE - timedelta(days=3) <= d < DROP_DATE


def revenue_multiplier(d: date, sku: str) -> float:
    """
    Normal days: 0.85 - 1.15 variance
    Drop date: 0.15 - 0.25 for stockout products
    Near drop: slight decline building up
    """
    if is_drop_date(d) and sku in STOCKOUT_PRODUCTS:
        return random.uniform(0.15, 0.25)
    if is_near_drop(d) and sku in STOCKOUT_PRODUCTS:
        return random.uniform(0.65, 0.85)
    return random.uniform(0.85, 1.15)


# ─── Seeding Functions ────────────────────────────────
async def seed_products(session: AsyncSession) -> dict[str, int]:
    """Returns {sku: product_id} mapping"""
    print("  Seeding products...")
    sku_to_id = {}

    for p in PRODUCTS:
        # On drop date, stockout products have near-zero stock
        stock = 2 if p["sku"] in STOCKOUT_PRODUCTS else p["stock"]

        product = Product(
            name=p["name"],
            category=p["category"],
            sku=p["sku"],
            price=Decimal(str(p["price"])),
            stock_level=stock,
            reorder_point=p["reorder"],
            reorder_qty=200,
            is_active=True
        )
        session.add(product)
        await session.flush()  # Gets the ID without committing
        sku_to_id[p["sku"]] = product.id

    print(f"  ✅ {len(PRODUCTS)} products seeded")
    return sku_to_id


async def seed_sales(
    session: AsyncSession,
    sku_to_id: dict[str, int]
) -> None:
    print("  Seeding daily sales (6 months)...")
    count = 0
    current = START_DATE

    while current <= END_DATE:
        for p in PRODUCTS:
            for region in REGIONS:
                multiplier = revenue_multiplier(current, p["sku"])
                base_orders = random.randint(20, 80)
                orders = max(1, int(base_orders * multiplier))
                units = orders + random.randint(0, 10)
                price = p["price"]
                revenue = round(orders * price * multiplier, 2)
                avg_order = round(revenue / orders, 2) if orders > 0 else 0
                returns = random.randint(0, max(1, int(orders * 0.05)))

                sale = DailySale(
                    product_id=sku_to_id[p["sku"]],
                    sale_date=current,
                    region=region,
                    orders=orders,
                    units_sold=units,
                    revenue=Decimal(str(revenue)),
                    avg_order_value=Decimal(str(avg_order)),
                    returns=returns
                )
                session.add(sale)
                count += 1

        current += timedelta(days=1)

    print(f"  ✅ {count} daily sales records seeded")


async def seed_campaigns(session: AsyncSession) -> None:
    print("  Seeding campaigns...")

    campaigns = [
        {
            "name": "Spring Electronics Sale",
            "channel": "email",
            "status": "paused",        # Paused on drop date — part of story
            "budget": 5000.00,
            "spend": 4100.00,
            "impressions": 85000,
            "clicks": 3200,
            "conversions": 180,
            "start_date": date(2025, 3, 1),
            "end_date": date(2025, 4, 30),
            "target_region": "North"
        },
        {
            "name": "Furniture Clearance",
            "channel": "social",
            "status": "paused",        # Also paused — compounds the drop
            "budget": 3000.00,
            "spend": 2950.00,
            "impressions": 62000,
            "clicks": 2100,
            "conversions": 95,
            "start_date": date(2025, 3, 15),
            "end_date": date(2025, 4, 30),
            "target_region": "South"
        },
        {
            "name": "Sports & Fitness Push",
            "channel": "search",
            "status": "active",
            "budget": 4000.00,
            "spend": 1800.00,
            "impressions": 45000,
            "clicks": 1900,
            "conversions": 120,
            "start_date": date(2025, 4, 1),
            "end_date": date(2025, 4, 30),
            "target_region": "East"
        },
        {
            "name": "Kitchen Essentials",
            "channel": "display",
            "status": "active",
            "budget": 2000.00,
            "spend": 900.00,
            "impressions": 38000,
            "clicks": 980,
            "conversions": 67,
            "start_date": date(2025, 4, 1),
            "end_date": date(2025, 4, 30),
            "target_region": "West"
        },
        {
            "name": "Q1 Brand Awareness",
            "channel": "social",
            "status": "completed",
            "budget": 8000.00,
            "spend": 8000.00,
            "impressions": 210000,
            "clicks": 8900,
            "conversions": 430,
            "start_date": date(2024, 10, 1),
            "end_date": date(2024, 12, 31),
            "target_region": None
        },
    ]

    for c in campaigns:
        campaign = Campaign(**{
            k: Decimal(str(v))
            if isinstance(v, float) else v
            for k, v in c.items()
        })
        session.add(campaign)

    print(f"  ✅ {len(campaigns)} campaigns seeded")


async def seed_support_tickets(
    session: AsyncSession,
    sku_to_id: dict[str, int]
) -> None:
    print("  Seeding support tickets...")
    count = 0
    current = START_DATE

    issue_types = [
        "out_of_stock", "delayed_delivery",
        "wrong_item", "refund_request", "product_quality"
    ]
    sentiments = ["positive", "neutral", "negative", "very_negative"]

    while current <= END_DATE:
        # Normal days: 2-5 tickets
        # Drop date: 15-20 tickets (spike — part of story)
        num_tickets = (
            random.randint(15, 20)
            if is_drop_date(current)
            else random.randint(2, 5)
        )

        for _ in range(num_tickets):
            # On drop date bias toward out_of_stock issues
            if is_drop_date(current):
                issue = random.choice(
                    ["out_of_stock", "out_of_stock", "out_of_stock",
                     "delayed_delivery", "refund_request"]
                )
                sentiment = random.choice(
                    ["negative", "negative", "very_negative"]
                )
            else:
                issue = random.choice(issue_types)
                sentiment = random.choice(sentiments)

            # Link to a stockout product on drop date
            product_id = None
            if issue == "out_of_stock" and is_drop_date(current):
                sku = random.choice(STOCKOUT_PRODUCTS)
                product_id = sku_to_id.get(sku)

            ticket = SupportTicket(
                ticket_date=current,
                issue_type=issue,
                sentiment=sentiment,
                product_id=product_id,
                region=random.choice(REGIONS),
                description=f"{issue.replace('_', ' ').title()} "
                           f"reported by customer",
                is_resolved=random.choice([True, False]),
                resolution_time=random.randint(1, 48)
            )
            session.add(ticket)
            count += 1

        current += timedelta(days=1)

    print(f"  ✅ {count} support tickets seeded")


async def seed_incidents(session: AsyncSession) -> None:
    """Past incidents — feeds long-term memory (ChromaDB)"""
    print("  Seeding past incidents...")

    incidents = [
        {
            "incident_date": date(2024, 11, 12),
            "title": "Sales drop due to stockout — Electronics",
            "description": (
                "Revenue dropped 38% on Nov 12. "
                "Wireless Headphones and Mechanical Keyboard "
                "went out of stock during peak demand period."
            ),
            "root_cause": (
                "Inventory replenishment delayed by 4 days due to "
                "supplier issue. Coincided with email campaign driving "
                "higher than expected traffic."
            ),
            "affected_areas": ["sales", "inventory", "marketing"],
            "actions_taken": [
                {"type": "restock", "product": "Wireless Headphones Pro",
                 "qty": 300, "result": "Restocked within 24hrs"},
                {"type": "campaign_pause",
                 "campaign": "Electronics Flash Sale",
                 "result": "Paused to reduce demand until restock"},
                {"type": "discount",
                 "value": "10%", "duration": "48hrs",
                 "result": "Recovery within 2 days"}
            ],
            "outcome": (
                "Sales recovered to normal levels within 2 days. "
                "10% discount campaign drove 22% above normal revenue "
                "on recovery day."
            ),
            "revenue_impact": Decimal("-18400.00"),
            "was_resolved": True,
        },
        {
            "incident_date": date(2024, 12, 28),
            "title": "Campaign budget exhausted — Holiday period",
            "description": (
                "3 major campaigns hit budget cap on Dec 28, "
                "causing 28% traffic drop and subsequent sales decline."
            ),
            "root_cause": (
                "Holiday campaigns underbudgeted for peak season. "
                "CPM increased 40% due to competition. "
                "No automatic budget reallocation in place."
            ),
            "affected_areas": ["sales", "marketing"],
            "actions_taken": [
                {"type": "budget_increase",
                 "campaign": "Holiday Special",
                 "amount": 5000,
                 "result": "Campaigns resumed within 2hrs"},
                {"type": "discount", "value": "15%",
                 "result": "Recovered lost traffic"}
            ],
            "outcome": (
                "Revenue recovered within 4 hours after budget increase. "
                "Net impact minimal due to quick response."
            ),
            "revenue_impact": Decimal("-9200.00"),
            "was_resolved": True,
        },
        {
            "incident_date": date(2025, 2, 3),
            "title": "Support ticket spike — Delivery delays",
            "description": (
                "Support tickets increased 340% over 3 days. "
                "Primary complaint: delayed deliveries in North region."
            ),
            "root_cause": (
                "3rd party logistics partner experienced warehouse "
                "system outage causing 5-7 day delivery delays."
            ),
            "affected_areas": ["support", "sales"],
            "actions_taken": [
                {"type": "customer_communication",
                 "result": "Proactive email sent to affected customers"},
                {"type": "refund_offer",
                 "result": "Offered 20% discount on next order"},
                {"type": "logistics_escalation",
                 "result": "Escalated to logistics partner management"}
            ],
            "outcome": (
                "Delivery delays resolved in 4 days. "
                "Customer satisfaction scores recovered within 1 week."
            ),
            "revenue_impact": Decimal("-4100.00"),
            "was_resolved": True,
        },
    ]

    for i in incidents:
        incident = Incident(**i)
        session.add(incident)

    print(f"  ✅ {len(incidents)} incidents seeded")


# ─── Main Entry Point ─────────────────────────────────
async def seed_database() -> None:
    print("\n🌱 Starting database seed...")

    async with AsyncSessionLocal() as session:
        try:
            # Check if already seeded
            from sqlalchemy import select, func
            result = await session.execute(
                select(func.count()).select_from(Product)
            )
            count = result.scalar()

            if count > 0:
                print("⚠️  Database already seeded. Skipping.")
                print("   To reseed: truncate all tables first.")
                return

            # Seed in order (respect foreign keys)
            sku_to_id = await seed_products(session)
            await seed_sales(session, sku_to_id)
            await seed_campaigns(session)
            await seed_support_tickets(session, sku_to_id)
            await seed_incidents(session)

            await session.commit()
            print("\n✅ Database seeded successfully!")
            print(f"   Drop date for demo: {DROP_DATE}")
            print("   Ask: 'Why did sales drop on April 5th?'")

        except Exception as e:
            await session.rollback()
            print(f"\n❌ Seeding failed: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(seed_database())