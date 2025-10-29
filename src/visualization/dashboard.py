"""
BDAS Visualization Dashboard

Basic analytics and visualizations for narrative data.
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import List

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from loguru import logger

from database.db import init_db, get_db_stats
from database.operations import get_all_narratives
from utils.export import export_all_formats

# Page configuration
st.set_page_config(
    page_title="BDAS - Dashboard",
    page_icon="📊",
    layout="wide",
)

# Initialize database
init_db()


def load_data():
    """Load all narratives into a DataFrame."""
    narratives = get_all_narratives(order_by_date=True)

    if not narratives:
        return None

    data = []
    for n in narratives:
        row = {
            "date": n.date,
            "primary_paramita": n.primary_paramita,
            "word_count": n.word_count,
            "narrative_text": n.narrative_text,
        }

        if n.signification:
            s = n.signification
            row.update({
                "authentic": s.authentic,
                "performative": s.performative,
                "bypassing": s.bypassing,
                "transformative": s.transformative,
                "neutral": s.neutral,
                "reactive": s.reactive,
                "context": s.context,
                "secondary_paramitas": s.secondary_paramitas,
            })

        data.append(row)

    return pd.DataFrame(data)


def show_overview(df: pd.DataFrame):
    """Display overview statistics."""
    st.header("📊 Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Narratives", len(df))

    with col2:
        # This week
        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())
        this_week = df[df['date'] >= week_start]
        st.metric("This Week", f"{len(this_week)}/7")

    with col3:
        avg_words = df['word_count'].mean()
        st.metric("Avg Word Count", f"{avg_words:.0f}")

    with col4:
        # Date range
        date_range = f"{df['date'].min()} to {df['date'].max()}"
        st.metric("Date Range", "")
        st.caption(date_range)


def show_paramita_distribution(df: pd.DataFrame):
    """Show distribution of narratives by Paramita."""
    st.subheader("🎯 Paramita Distribution")

    paramita_counts = df['primary_paramita'].value_counts()

    fig = px.bar(
        x=paramita_counts.index,
        y=paramita_counts.values,
        labels={"x": "Paramita", "y": "Count"},
        title="Narratives by Primary Paramita"
    )

    st.plotly_chart(fig, use_container_width=True)


def show_triad_distributions(df: pd.DataFrame):
    """Show triad value distributions."""
    st.subheader("🔺 Signification Patterns")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Practice Authenticity Triad**")

        # Scatter plot
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['authentic'],
            y=df['performative'],
            mode='markers',
            marker=dict(
                size=10,
                color=df['bypassing'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Bypassing %")
            ),
            text=df['date'].astype(str),
            hovertemplate=(
                "<b>Date: %{text}</b><br>"
                "Authentic: %{x:.1f}%<br>"
                "Performative: %{y:.1f}%<br>"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            xaxis_title="Authentic %",
            yaxis_title="Performative %",
            title="Practice Authenticity Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Stats
        st.caption(
            f"Avg: Authentic={df['authentic'].mean():.1f}%, "
            f"Performative={df['performative'].mean():.1f}%, "
            f"Bypassing={df['bypassing'].mean():.1f}%"
        )

    with col2:
        st.markdown("**Impact Quality Triad**")

        # Scatter plot
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['transformative'],
            y=df['neutral'],
            mode='markers',
            marker=dict(
                size=10,
                color=df['reactive'],
                colorscale='RdYlGn_r',
                showscale=True,
                colorbar=dict(title="Reactive %")
            ),
            text=df['date'].astype(str),
            hovertemplate=(
                "<b>Date: %{text}</b><br>"
                "Transformative: %{x:.1f}%<br>"
                "Neutral: %{y:.1f}%<br>"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            xaxis_title="Transformative %",
            yaxis_title="Neutral %",
            title="Impact Quality Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        # Stats
        st.caption(
            f"Avg: Transformative={df['transformative'].mean():.1f}%, "
            f"Neutral={df['neutral'].mean():.1f}%, "
            f"Reactive={df['reactive'].mean():.1f}%"
        )


def show_context_analysis(df: pd.DataFrame):
    """Show analysis by context."""
    st.subheader("📍 Context Analysis")

    context_counts = df['context'].value_counts()

    fig = px.pie(
        values=context_counts.values,
        names=context_counts.index,
        title="Narratives by Context"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Context-specific averages
    st.markdown("**Average Triad Values by Context**")

    context_stats = df.groupby('context')[
        ['authentic', 'performative', 'bypassing',
         'transformative', 'neutral', 'reactive']
    ].mean().round(1)

    st.dataframe(context_stats, use_container_width=True)


def show_timeline(df: pd.DataFrame):
    """Show timeline of practice."""
    st.subheader("📅 Timeline")

    # Sort by date
    df_sorted = df.sort_values('date')

    # Plot triad values over time
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_sorted['date'],
        y=df_sorted['authentic'],
        mode='lines+markers',
        name='Authentic',
        line=dict(color='green')
    ))

    fig.add_trace(go.Scatter(
        x=df_sorted['date'],
        y=df_sorted['transformative'],
        mode='lines+markers',
        name='Transformative',
        line=dict(color='blue')
    ))

    fig.update_layout(
        title="Practice Quality Over Time",
        xaxis_title="Date",
        yaxis_title="Percentage",
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)


def show_narrative_browser(df: pd.DataFrame):
    """Show browsable list of narratives."""
    st.subheader("📖 Narrative Browser")

    # Filters
    col1, col2 = st.columns(2)

    with col1:
        paramita_filter = st.multiselect(
            "Filter by Paramita",
            options=df['primary_paramita'].unique(),
            default=None
        )

    with col2:
        context_filter = st.multiselect(
            "Filter by Context",
            options=df['context'].unique(),
            default=None
        )

    # Apply filters
    filtered_df = df.copy()
    if paramita_filter:
        filtered_df = filtered_df[filtered_df['primary_paramita'].isin(paramita_filter)]
    if context_filter:
        filtered_df = filtered_df[filtered_df['context'].isin(context_filter)]

    st.caption(f"Showing {len(filtered_df)} narratives")

    # Display narratives
    for _, row in filtered_df.iterrows():
        with st.expander(
            f"📅 {row['date']} - {row['primary_paramita']} ({row['context']})"
        ):
            st.markdown(f"**Word count**: {row['word_count']}")
            st.markdown("---")
            st.markdown(row['narrative_text'])
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.caption(
                    f"**Authenticity**: "
                    f"A={row['authentic']:.0f}%, "
                    f"P={row['performative']:.0f}%, "
                    f"B={row['bypassing']:.0f}%"
                )
            with col2:
                st.caption(
                    f"**Impact**: "
                    f"T={row['transformative']:.0f}%, "
                    f"N={row['neutral']:.0f}%, "
                    f"R={row['reactive']:.0f}%"
                )


def show_export_section():
    """Show data export options."""
    st.subheader("💾 Export Data")

    st.markdown(
        "Export your narratives and significations for external analysis "
        "(e.g., R, Excel, or qualitative coding software)."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Export CSV", use_container_width=True):
            try:
                from utils.export import export_to_csv
                csv_path = export_to_csv()
                st.success(f"✅ Exported to: {csv_path}")
            except Exception as e:
                st.error(f"❌ Export failed: {e}")

    with col2:
        if st.button("📄 Export JSON", use_container_width=True):
            try:
                from utils.export import export_to_json
                json_path = export_to_json()
                st.success(f"✅ Exported to: {json_path}")
            except Exception as e:
                st.error(f"❌ Export failed: {e}")

    with col3:
        if st.button("📝 Export Markdown", use_container_width=True):
            try:
                from utils.export import export_narratives_to_markdown
                md_path = export_narratives_to_markdown()
                st.success(f"✅ Exported to: {md_path}")
            except Exception as e:
                st.error(f"❌ Export failed: {e}")


def main():
    """Main dashboard entry point."""
    st.title("📊 BDAS Dashboard")

    # Load data
    df = load_data()

    if df is None or len(df) == 0:
        st.info("ℹ️ No narratives yet. Start by adding your first narrative!")
        if st.button("➕ Add Narrative"):
            st.info("Run: streamlit run src/data_collection/app.py")
        return

    # Show sections
    show_overview(df)
    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Distributions",
        "🔺 Triad Patterns",
        "📍 Context",
        "📅 Timeline",
        "📖 Browse Narratives"
    ])

    with tab1:
        show_paramita_distribution(df)

    with tab2:
        show_triad_distributions(df)

    with tab3:
        show_context_analysis(df)

    with tab4:
        show_timeline(df)

    with tab5:
        show_narrative_browser(df)

    # Export section
    st.markdown("---")
    show_export_section()


if __name__ == "__main__":
    main()
