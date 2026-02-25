"""
Mini CRM - Analytics & Reporting
Provides summary statistics, pipeline analysis, and simple visualisations
using pandas and matplotlib.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from typing import Optional

import crm


# ---------------------------------------------------------------------------
# Summary helpers
# ---------------------------------------------------------------------------

def customer_summary() -> pd.DataFrame:
    """Return customer counts grouped by status."""
    df = crm.list_customers()
    if df.empty:
        return pd.DataFrame(columns=["status", "count"])
    return df.groupby("status").size().reset_index(name="count")


def deal_pipeline_summary() -> pd.DataFrame:
    """Return deal count and total value grouped by pipeline stage."""
    df = crm.list_deals()
    if df.empty:
        return pd.DataFrame(columns=["stage", "deal_count", "total_value"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    summary = (df.groupby("stage")
                 .agg(deal_count=("deal_id", "count"),
                      total_value=("value", "sum"))
                 .reset_index())
    return summary


def interaction_summary() -> pd.DataFrame:
    """Return interaction counts grouped by type."""
    df = crm._load(crm.INTERACTIONS_FILE, crm.INTERACTION_COLS)
    if df.empty:
        return pd.DataFrame(columns=["interaction_type", "count"])
    return df.groupby("interaction_type").size().reset_index(name="count")


def top_deals(n: int = 5) -> pd.DataFrame:
    """Return the top-N deals by value, with customer name joined in."""
    deals = crm.list_deals()
    customers = crm.list_customers()
    if deals.empty:
        return deals
    deals["value"] = pd.to_numeric(deals["value"], errors="coerce")
    merged = deals.merge(customers[["customer_id", "name", "company"]],
                         on="customer_id", how="left")
    return (merged.sort_values("value", ascending=False)
                  .head(n)
                  .reset_index(drop=True)
                  [["deal_id", "title", "value", "stage", "name", "company"]])


def win_rate() -> float:
    """Return the fraction of closed deals that are won (0–1)."""
    df = crm.list_deals()
    if df.empty:
        return 0.0
    closed = df[df["stage"].isin(["closed_won", "closed_lost"])]
    if closed.empty:
        return 0.0
    won = (closed["stage"] == "closed_won").sum()
    return round(won / len(closed), 4)


def revenue_by_industry() -> pd.DataFrame:
    """Sum closed-won deal values grouped by customer industry."""
    deals = crm.list_deals()
    customers = crm.list_customers()
    if deals.empty or customers.empty:
        return pd.DataFrame(columns=["industry", "revenue"])
    deals["value"] = pd.to_numeric(deals["value"], errors="coerce")
    won = deals[deals["stage"] == "closed_won"]
    merged = won.merge(customers[["customer_id", "industry"]], on="customer_id", how="left")
    return (merged.groupby("industry")["value"]
                  .sum()
                  .reset_index(name="revenue")
                  .sort_values("revenue", ascending=False))


# ---------------------------------------------------------------------------
# Visualisations
# ---------------------------------------------------------------------------

def plot_pipeline(save_path: Optional[str] = None):
    """Bar chart of deal count and value per pipeline stage."""
    summary = deal_pipeline_summary()
    if summary.empty:
        print("No deals to plot.")
        return

    STAGE_ORDER = ["prospecting", "proposal", "negotiation", "closed_won", "closed_lost"]
    summary["stage"] = pd.Categorical(summary["stage"], categories=STAGE_ORDER, ordered=True)
    summary = summary.sort_values("stage")

    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax2 = ax1.twinx()

    bars = ax1.bar(summary["stage"], summary["deal_count"],
                   color="steelblue", alpha=0.7, label="Deal count")
    ax2.plot(summary["stage"], summary["total_value"], color="darkorange",
             marker="o", linewidth=2, label="Total value ($)")

    ax1.set_xlabel("Pipeline Stage")
    ax1.set_ylabel("Number of Deals", color="steelblue")
    ax2.set_ylabel("Total Value ($)", color="darkorange")
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    plt.title("Deal Pipeline Overview")
    fig.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=120)
        print(f"Pipeline chart saved to {save_path}")
    else:
        plt.show()
    plt.close()


def plot_customer_status(save_path: Optional[str] = None):
    """Pie chart of customers by status."""
    summary = customer_summary()
    if summary.empty:
        print("No customers to plot.")
        return

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(summary["count"], labels=summary["status"], autopct="%1.1f%%",
           startangle=140, colors=plt.cm.Set2.colors)
    ax.set_title("Customer Distribution by Status")
    fig.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=120)
        print(f"Customer status chart saved to {save_path}")
    else:
        plt.show()
    plt.close()


def plot_revenue_by_industry(save_path: Optional[str] = None):
    """Horizontal bar chart of closed-won revenue by industry."""
    rev = revenue_by_industry()
    if rev.empty:
        print("No closed-won deals to plot.")
        return

    fig, ax = plt.subplots(figsize=(8, max(4, len(rev) * 0.6)))
    ax.barh(rev["industry"], rev["revenue"], color="mediumseagreen")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_xlabel("Revenue ($)")
    ax.set_title("Closed-Won Revenue by Industry")
    fig.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=120)
        print(f"Revenue chart saved to {save_path}")
    else:
        plt.show()
    plt.close()


# ---------------------------------------------------------------------------
# Full report
# ---------------------------------------------------------------------------

def print_report():
    """Print a concise text-based CRM health report."""
    customers = crm.list_customers()
    deals     = crm.list_deals()

    print("=" * 50)
    print("          MINI CRM — HEALTH REPORT")
    print("=" * 50)
    print(f"\nTotal Customers : {len(customers)}")
    if not customers.empty:
        print(customer_summary().to_string(index=False))

    print(f"\nTotal Deals     : {len(deals)}")
    if not deals.empty:
        deals["value"] = pd.to_numeric(deals["value"], errors="coerce")
        pipeline = deal_pipeline_summary()
        print(pipeline.to_string(index=False))
        print(f"\nWin Rate        : {win_rate() * 100:.1f}%")
        won_val = deals[deals["stage"] == "closed_won"]["value"].sum()
        print(f"Closed-Won Rev  : ${won_val:,.2f}")

    print(f"\nInteractions")
    inter = interaction_summary()
    if not inter.empty:
        print(inter.to_string(index=False))
    else:
        print("  (none yet)")

    print("\nTop 5 Deals by Value")
    top = top_deals(5)
    if not top.empty:
        print(top.to_string(index=False))
    else:
        print("  (none yet)")
    print("=" * 50)
