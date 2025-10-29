# PRP 01: Data Collection System (Narratives + Self-Signification)

## Context

This is the CORE of the BDAS MVP. Brian needs to write one narrative per day
(ideally), immediately followed by self-signification using SenseMaker triads
and context stones. The entire flow should take under 7 minutes.

## User Story

As Brian, I want to:
1. Open the BDAS app (web interface)
2. Write today's narrative (150-500 words) about a Paramita experience
3. Immediately self-signify using two triads and two stone questions
4. Save everything to database
5. See confirmation that it's saved
6. Close the app and move on with my day

## Functional Requirements

### 1. Narrative Entry Interface

**Input Fields**:
- Date (auto-populated with today, but editable for backfilling)
- Primary Paramita focus (dropdown: Dana, Shila, Kshanti, Virya, Dhyana, Prajna)
- Narrative text (multiline text area, 150-500 words)
- Real-time word count display

**Validation**:
- Must be 150-500 words (show error if outside range)
- Must select a primary Paramita
- Must have a date
- Date cannot be in the future
- Date should not duplicate existing entry (warn if duplicate)

**UX**:
- Clean, minimal interface (focus on writing, not distractions)
- Auto-save draft every 60 seconds to session state
- Clear word count indicator (green = valid, yellow/red = out of range)
- "Continue to Signification" button (only enabled when valid)

### 2. Self-Signification Interface

After clicking "Continue to Signification", show:

**Triad 1: Practice Authenticity**
- Visual representation with three labeled corners:
  - Top: "Authentic (genuine insight)"
  - Bottom-left: "Performative (spiritual theater)"
  - Bottom-right: "Bypassing (avoiding reality)"
- Three sliders that auto-adjust to sum to 100
- Real-time display of percentages

**Triad 2: Impact Quality**
- Visual representation with three labeled corners:
  - Top: "Transformative (real change occurred)"
  - Bottom-left: "Neutral (just happened)"
  - Bottom-right: "Reactive (lost ground)"
- Three sliders that auto-adjust to sum to 100
- Real-time display of percentages

**Stone 1: Context (single choice)**
```
□ Clinical work (therapy session)
□ Personal relationship (Rosemary, family, friends)
□ Formal practice (meditation, study, ritual)
□ Professional environment (colleagues, supervision, meetings)
□ Daily life (errands, transit, mundane activities)
□ Challenging situation (conflict, stress, difficulty)
```

**Stone 2: Secondary Paramitas (optional checkboxes)**
- Can select additional Paramitas present in the narrative
- Not required

**Validation**:
- Must place marker on both triads (values cannot all be 0)
- Must select at least one context
- Triad values must sum to 100 (auto-enforced by sliders)

**UX**:
- "Back to Narrative" button (allows editing before finalizing)
- "Save Entry" button (commits to database)
- Clear instructions for each triad

### 3. Confirmation & Exit

After saving:
- Show success message: "Entry saved for [Date]"
- Display: "You have completed X narratives this week (goal: 7)"
- Display: "Total narratives: Y"
- Options:
  - "Add Another Entry" (for backfilling missed days)
  - "View Dashboard" (go to visualization)
  - "Exit" (close app)

## Technical Requirements

### Database Schema

**Table: narratives**
```sql
CREATE TABLE narratives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL UNIQUE,
    primary_paramita VARCHAR(20) NOT NULL,
    narrative_text TEXT NOT NULL,
    word_count INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Table: significations**
```sql
CREATE TABLE significations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    narrative_id INTEGER NOT NULL,

    -- Triad 1: Practice Authenticity
    authentic FLOAT NOT NULL,
    performative FLOAT NOT NULL,
    bypassing FLOAT NOT NULL,

    -- Triad 2: Impact Quality
    transformative FLOAT NOT NULL,
    neutral FLOAT NOT NULL,
    reactive FLOAT NOT NULL,

    -- Context stone
    context VARCHAR(100) NOT NULL,

    -- Secondary Paramitas (comma-separated)
    secondary_paramitas TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (narrative_id) REFERENCES narratives(id) ON DELETE CASCADE
);
```

**Constraints**:
- `authentic + performative + bypassing = 100`
- `transformative + neutral + reactive = 100`
- All triad values: `0 ≤ value ≤ 100`
- `date` must be unique in narratives table

### Technology Stack

**Recommended**: Streamlit for MVP

**Justification**:
- Fast to build (critical for MVP timeline)
- Web-based (works on any device)
- Good widget library (sliders, text areas)
- Built-in session state (auto-save drafts)
- Easy to add visualization dashboard later

### Implementation Notes

**Triad Widget**:
- Use three `st.slider()` widgets
- Link them so adjusting one auto-adjusts the others to maintain sum of 100
- Display as percentage in real-time
- Store raw values (not percentages) in database

**Auto-save**:
- Use `st.session_state` to store draft
- Don't write to database until "Save Entry" clicked
- Persist draft across page refreshes

**Word Count**:
- Split on whitespace: `len(text.split())`
- Update in real-time as user types
- Show green check when in valid range (150-500)

**Error Handling**:
- If database write fails, save to JSON file as backup in `data/backups/`
- Log error with timestamp to `logs/error.log`
- Display user-friendly error message
- Provide option to retry or save backup

**Data Validation**:
- Client-side: Streamlit widget constraints
- Server-side: SQLAlchemy model validation
- Test: Unit tests for all validation logic

## Acceptance Criteria

- [ ] Brian can write and save a complete narrative + signification in under 7 minutes
- [ ] All data persists to SQLite correctly
- [ ] Triad values always sum to 100 (validated and enforced)
- [ ] Word count is accurate and enforced (150-500 range)
- [ ] Can edit narrative before finalizing signification
- [ ] Can backfill previous days' entries (date is editable)
- [ ] Cannot create duplicate entries for same date (warning shown)
- [ ] System works offline (no internet required)
- [ ] Interface is clean and distraction-free
- [ ] Success confirmation shows progress stats

## Out of Scope (Future PRPs)

- Editing existing entries (add in next version)
- Deleting entries (add in next version)
- Voice-to-text narrative entry (add later if needed)
- Image attachments (not in MVP)
- Sharing/collaboration features (N=1 study only)
- Mobile app (web version works on mobile for now)
- Advanced triad visualization (use sliders for MVP)
- Email reminders (add if needed after Week 2)

## Testing Requirements

**Unit Tests**:
- Database CRUD operations (create, read)
- Triad validation (sum to 100)
- Word count function
- Date validation (no future dates, no duplicates)
- Model constraints

**Integration Tests**:
- Full narrative entry flow (write → signify → save)
- Database persistence (write and read back)
- Session state management (draft saving)

**Manual Testing**:
- Brian tries to enter 3 narratives
- Verify all data saves correctly
- Test backfilling (enter narrative for previous date)
- Test validation errors (too short, too long, duplicate date)
- Test on different browsers (Chrome, Firefox)

## Implementation Plan

**Phase 1: Database** (Day 1)
- Set up SQLAlchemy models
- Create database initialization script
- Write unit tests for models

**Phase 2: Narrative Interface** (Day 1-2)
- Build Streamlit page for narrative entry
- Implement word count and validation
- Add session state for draft saving

**Phase 3: Signification Interface** (Day 2)
- Build triad sliders with auto-adjustment
- Add context selection
- Implement navigation (back to narrative)

**Phase 4: Integration** (Day 2-3)
- Connect interface to database
- Add error handling and backup
- Implement confirmation page

**Phase 5: Testing** (Day 3)
- Run all unit tests
- Perform integration testing
- Manual testing with Brian

## Questions for Brian

Before building, confirm:

1. ✅ Web interface (Streamlit) is acceptable (vs. terminal interface)
2. ✅ Using sliders for triads (vs. clickable triangle visualization)
3. ⚠️ Should narratives support markdown formatting? (nice-to-have)
4. ⚠️ Need mobile access priority, or desktop-first is fine?
5. ⚠️ Preferred time of day for entries (affects reminder system in future)?

---

**Build Estimate**: 2-3 days (including tests)
**Priority**: CRITICAL (entire MVP depends on this)
**Dependencies**: None (this is first component)
**Next PRP**: 05 - Basic Visualization Dashboard
