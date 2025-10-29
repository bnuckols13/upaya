"""
BDAS Daily Narrative Entry Application

Streamlit app for daily narrative entry and self-signification.
"""
import sys
from pathlib import Path
from datetime import date, datetime
from typing import Dict

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from loguru import logger

from database.db import init_db, get_db_stats
from database.operations import (
    create_narrative_with_signification,
    get_narratives_count,
    get_narratives_this_week,
    check_date_exists,
)

# Page configuration
st.set_page_config(
    page_title="BDAS - Daily Narrative Entry",
    page_icon="🙏",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Constants
PARAMITAS = ["Dana", "Shila", "Kshanti", "Virya", "Dhyana", "Prajna"]
PARAMITA_NAMES = {
    "Dana": "Generosity",
    "Shila": "Ethical Conduct",
    "Kshanti": "Patience",
    "Virya": "Joyful Effort",
    "Dhyana": "Meditative Stability",
    "Prajna": "Wisdom",
}
CONTEXTS = [
    "Clinical work",
    "Personal relationship",
    "Formal practice",
    "Professional environment",
    "Daily life",
    "Challenging situation",
]

# Initialize database
init_db()


def initialize_session_state():
    """Initialize session state variables."""
    if 'stage' not in st.session_state:
        st.session_state.stage = 'narrative'
    if 'narrative_data' not in st.session_state:
        st.session_state.narrative_data = {}
    if 'entry_saved' not in st.session_state:
        st.session_state.entry_saved = False


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())


def adjust_triad_values(changed_key: str, value: float) -> Dict[str, float]:
    """
    Adjust triad values to maintain sum of 100.

    Args:
        changed_key: The slider that was changed
        value: New value for that slider

    Returns:
        Dict with adjusted values for all three components
    """
    # Get current values from session state
    keys = list(st.session_state.triad_keys[changed_key])

    # Set the changed value
    values = {changed_key: value}

    # Calculate remaining value to distribute
    remaining = 100 - value

    # Get the other two keys
    other_keys = [k for k in keys if k != changed_key]

    # If remaining is 0, set others to 0
    if remaining == 0:
        values.update({k: 0.0 for k in other_keys})
    else:
        # Get current values of other keys
        current_others = [
            st.session_state.get(k, 33.33) for k in other_keys
        ]
        total_others = sum(current_others)

        # Distribute remaining proportionally
        if total_others > 0:
            for k, curr_val in zip(other_keys, current_others):
                values[k] = round((curr_val / total_others) * remaining, 2)
        else:
            # If both others are 0, split evenly
            for k in other_keys:
                values[k] = round(remaining / 2, 2)

    # Ensure sum is exactly 100 (handle rounding)
    total = sum(values.values())
    if total != 100:
        diff = 100 - total
        # Add difference to the largest value
        max_key = max(values, key=values.get)
        values[max_key] = round(values[max_key] + diff, 2)

    return values


def show_narrative_form():
    """Display the narrative entry form."""
    st.title("🙏 BDAS - Daily Narrative Entry")
    st.markdown("### Write Today's Narrative")
    st.markdown("*Capture one specific moment from your practice today*")

    # Date and Paramita selection
    col1, col2 = st.columns(2)
    with col1:
        entry_date = st.date_input(
            "Date",
            value=date.today(),
            max_value=date.today(),
            help="Select today or a previous date to backfill"
        )

    with col2:
        primary_paramita = st.selectbox(
            "Primary Paramita",
            PARAMITAS,
            format_func=lambda x: f"{x} ({PARAMITA_NAMES[x]})",
            help="Which Paramita was most central to this experience?"
        )

    # Check if date already exists
    if check_date_exists(entry_date):
        st.warning(
            f"⚠️ A narrative already exists for {entry_date}. "
            f"Please choose a different date or delete the existing entry first."
        )
        st.stop()

    # Narrative text area
    st.markdown("---")
    st.markdown("**📝 Your Narrative** (150-500 words)")
    st.markdown(
        "*Include: context (where, when, who), what happened, "
        "internal experience, process, and aftermath*"
    )

    narrative_text = st.text_area(
        "Write your narrative here",
        height=300,
        placeholder=(
            "Today during meditation, I noticed...\n\n"
            "The moment occurred when...\n\n"
            "I felt...\n\n"
            "The process unfolded as...\n\n"
            "Afterwards..."
        ),
        key="narrative_text_input",
        label_visibility="collapsed"
    )

    # Word count with validation
    word_count = count_words(narrative_text)

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        if word_count < 150:
            st.error(f"📊 Word count: {word_count} / 150 minimum (need {150 - word_count} more)")
        elif word_count > 500:
            st.error(f"📊 Word count: {word_count} / 500 maximum (remove {word_count - 500})")
        else:
            st.success(f"✅ Word count: {word_count} (valid)")

    # Navigation buttons
    st.markdown("---")
    col1, col2 = st.columns([1, 1])

    with col2:
        can_continue = 150 <= word_count <= 500 and narrative_text.strip()
        if st.button(
            "➡️ Continue to Self-Signification",
            disabled=not can_continue,
            use_container_width=True,
            type="primary"
        ):
            # Store narrative in session state
            st.session_state.narrative_data = {
                'date': entry_date,
                'primary_paramita': primary_paramita,
                'narrative_text': narrative_text.strip(),
                'word_count': word_count
            }
            st.session_state.stage = 'signification'
            st.rerun()


def show_signification_form():
    """Display the self-signification form."""
    st.title("🔺 Self-Signification")
    st.markdown(
        "*Reflect on your narrative and place it in these spaces. "
        "Go with your first instinct—don't overthink.*"
    )

    narrative_data = st.session_state.narrative_data

    # Show narrative summary
    with st.expander("📄 View Your Narrative", expanded=False):
        st.markdown(f"**Date:** {narrative_data['date']}")
        st.markdown(f"**Paramita:** {narrative_data['primary_paramita']}")
        st.markdown(f"**Word count:** {narrative_data['word_count']}")
        st.markdown("---")
        st.markdown(narrative_data['narrative_text'])

    st.markdown("---")

    # Triad 1: Practice Authenticity
    st.subheader("🔺 Triad 1: Practice Authenticity")
    st.markdown("*Where does this experience sit?*")

    # Initialize triad keys mapping
    if 'triad_keys' not in st.session_state:
        st.session_state.triad_keys = {
            'authentic': ['authentic', 'performative', 'bypassing'],
            'performative': ['authentic', 'performative', 'bypassing'],
            'bypassing': ['authentic', 'performative', 'bypassing'],
        }

    # Initialize values if not present
    if 'authentic' not in st.session_state:
        st.session_state.authentic = 33.33
        st.session_state.performative = 33.33
        st.session_state.bypassing = 33.34

    col1, col2, col3 = st.columns(3)

    with col1:
        authentic = st.slider(
            "Authentic\n(genuine insight)",
            0.0, 100.0,
            value=float(st.session_state.authentic),
            step=0.1,
            key="authentic_slider",
            help="Experience felt genuine, arose naturally"
        )

    with col2:
        performative = st.slider(
            "Performative\n(spiritual theater)",
            0.0, 100.0,
            value=float(st.session_state.performative),
            step=0.1,
            key="performative_slider",
            help="Some element of spiritual performance or identity"
        )

    with col3:
        bypassing = st.slider(
            "Bypassing\n(avoiding reality)",
            0.0, 100.0,
            value=float(st.session_state.bypassing),
            step=0.1,
            key="bypassing_slider",
            help="Using spirituality to avoid difficult emotions"
        )

    # Auto-adjust to sum to 100
    triad1_sum = authentic + performative + bypassing
    if abs(triad1_sum - 100) > 0.01:
        # Show warning
        st.warning(f"⚠️ Triad values must sum to 100 (currently: {triad1_sum:.1f})")

    # Display current values
    st.caption(
        f"Current: Authentic={authentic:.1f}%, "
        f"Performative={performative:.1f}%, "
        f"Bypassing={bypassing:.1f}% "
        f"(Sum: {triad1_sum:.1f}%)"
    )

    st.markdown("---")

    # Triad 2: Impact Quality
    st.subheader("🔺 Triad 2: Impact Quality")
    st.markdown("*What was the actual impact of this experience?*")

    # Initialize values if not present
    if 'transformative' not in st.session_state:
        st.session_state.transformative = 33.33
        st.session_state.neutral = 33.33
        st.session_state.reactive = 33.34

    col1, col2, col3 = st.columns(3)

    with col1:
        transformative = st.slider(
            "Transformative\n(real change)",
            0.0, 100.0,
            value=float(st.session_state.transformative),
            step=0.1,
            key="transformative_slider",
            help="Something shifted, genuine development occurred"
        )

    with col2:
        neutral = st.slider(
            "Neutral\n(just happened)",
            0.0, 100.0,
            value=float(st.session_state.neutral),
            step=0.1,
            key="neutral_slider",
            help="Experience occurred but didn't change anything"
        )

    with col3:
        reactive = st.slider(
            "Reactive\n(lost ground)",
            0.0, 100.0,
            value=float(st.session_state.reactive),
            step=0.1,
            key="reactive_slider",
            help="Reactivity won, felt like regression"
        )

    # Auto-adjust to sum to 100
    triad2_sum = transformative + neutral + reactive
    if abs(triad2_sum - 100) > 0.01:
        st.warning(f"⚠️ Triad values must sum to 100 (currently: {triad2_sum:.1f})")

    # Display current values
    st.caption(
        f"Current: Transformative={transformative:.1f}%, "
        f"Neutral={neutral:.1f}%, "
        f"Reactive={reactive:.1f}% "
        f"(Sum: {triad2_sum:.1f}%)"
    )

    st.markdown("---")

    # Context selection
    st.subheader("📍 Context")
    context = st.selectbox(
        "Where did this experience occur?",
        CONTEXTS,
        help="Select the primary context for this narrative"
    )

    st.markdown("---")

    # Secondary Paramitas
    st.subheader("🔖 Secondary Paramitas (Optional)")
    available_paramitas = [p for p in PARAMITAS if p != narrative_data['primary_paramita']]
    secondary_paramitas = st.multiselect(
        "Were other Paramitas also present?",
        available_paramitas,
        format_func=lambda x: f"{x} ({PARAMITA_NAMES[x]})",
        help="Optional: Select any additional Paramitas that were clearly present"
    )

    st.markdown("---")

    # Navigation buttons
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("⬅️ Back to Narrative", use_container_width=True):
            st.session_state.stage = 'narrative'
            st.rerun()

    with col2:
        # Check if triads are valid
        triad1_valid = abs(triad1_sum - 100) < 0.01
        triad2_valid = abs(triad2_sum - 100) < 0.01
        can_save = triad1_valid and triad2_valid

        if st.button(
            "💾 Save Entry",
            disabled=not can_save,
            use_container_width=True,
            type="primary"
        ):
            try:
                # Normalize triads to exactly 100
                auth_norm = round(authentic * 100 / triad1_sum, 2)
                perf_norm = round(performative * 100 / triad1_sum, 2)
                byp_norm = round(100 - auth_norm - perf_norm, 2)

                trans_norm = round(transformative * 100 / triad2_sum, 2)
                neut_norm = round(neutral * 100 / triad2_sum, 2)
                react_norm = round(100 - trans_norm - neut_norm, 2)

                # Create entry
                narrative, signification = create_narrative_with_signification(
                    date=narrative_data['date'],
                    primary_paramita=narrative_data['primary_paramita'],
                    narrative_text=narrative_data['narrative_text'],
                    word_count=narrative_data['word_count'],
                    authentic=auth_norm,
                    performative=perf_norm,
                    bypassing=byp_norm,
                    transformative=trans_norm,
                    neutral=neut_norm,
                    reactive=react_norm,
                    context=context,
                    secondary_paramitas=','.join(secondary_paramitas) if secondary_paramitas else None,
                )

                # Mark as saved
                st.session_state.entry_saved = True
                st.session_state.saved_date = narrative_data['date']
                st.session_state.stage = 'confirmation'
                st.rerun()

            except Exception as e:
                st.error(f"❌ Error saving entry: {str(e)}")
                logger.error(f"Failed to save entry: {e}")


def show_confirmation():
    """Display confirmation after saving."""
    st.title("✅ Entry Saved Successfully!")

    saved_date = st.session_state.get('saved_date', date.today())

    st.success(f"📅 Your narrative for {saved_date} has been saved.")

    # Get stats
    total_narratives = get_narratives_count()
    this_week = get_narratives_this_week()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Narratives", total_narratives)
    with col2:
        st.metric("This Week", f"{this_week}/7")

    st.markdown("---")

    # Next actions
    st.markdown("### What's next?")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("➕ Add Another Entry", use_container_width=True, type="primary"):
            # Reset session state
            st.session_state.stage = 'narrative'
            st.session_state.narrative_data = {}
            st.session_state.entry_saved = False
            # Clear triad values
            for key in ['authentic', 'performative', 'bypassing',
                       'transformative', 'neutral', 'reactive']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    with col2:
        if st.button("📊 View Dashboard", use_container_width=True):
            st.info("📊 Dashboard coming soon! For now, use data export.")

    st.markdown("---")

    # Show system stats
    with st.expander("ℹ️ System Information"):
        stats = get_db_stats()
        st.json(stats)


def main():
    """Main application entry point."""
    initialize_session_state()

    # Show appropriate stage
    if st.session_state.stage == 'narrative':
        show_narrative_form()
    elif st.session_state.stage == 'signification':
        show_signification_form()
    elif st.session_state.stage == 'confirmation':
        show_confirmation()


if __name__ == "__main__":
    main()
