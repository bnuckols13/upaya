# BDAS MVP - Bodhisattva Development Assessment System

**Version**: 0.1.0 (MVP)
**Author**: Brian Nuckols, MA, LPC
**Purpose**: 8-week N=1 feasibility study for dissertation research

## Overview

BDAS (Bodhisattva Development Assessment System) is a research tool for tracking contemplative development through daily narrative writing and self-signification using the SenseMaker methodology.

**Core Features**:
- Daily narrative capture (150-500 words)
- Self-signification using SenseMaker triads
- SQLite database storage
- Basic visualization dashboard
- Data export (CSV, JSON, Markdown)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python3 scripts/init_db.py

# Run narrative entry app
streamlit run src/data_collection/app.py

# View dashboard (in separate terminal)
streamlit run src/visualization/dashboard.py
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup Steps

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize the database**:
   ```bash
   python3 scripts/init_db.py
   ```

   Expected output:
   ```
   Database initialized successfully!
   Location: /home/user/upaya/data/bdas.db
   ```

3. **Run tests** (optional but recommended):
   ```bash
   pytest tests/ -v
   ```

## Daily Usage

### 1. Write Narrative (Evening, 7-9pm)

```bash
streamlit run src/data_collection/app.py
```

**Steps**:
1. Select date and primary Paramita
2. Write 150-500 word narrative about one specific moment
3. Self-signify using two triads:
   - **Practice Authenticity**: Authentic / Performative / Bypassing
   - **Impact Quality**: Transformative / Neutral / Reactive
4. Select context (Clinical work, Personal relationship, etc.)
5. Save entry

**Time**: 7-10 minutes

### 2. View Dashboard

```bash
streamlit run src/visualization/dashboard.py
```

**Features**:
- Overview stats (total narratives, weekly progress)
- Paramita distribution charts
- Triad scatter plots
- Context analysis
- Timeline visualization
- Narrative browser with filters
- Data export options

### 3. Export Data

**From dashboard**: Click export buttons (CSV, JSON, Markdown)

**From Python**:
```python
from src.utils.export import export_all_formats
export_all_formats()
```

Exports saved to `data/exports/` with timestamps.

## Project Structure

```
upaya/
├── CLAUDE.md                 # System context
├── README.md                 # This file
├── requirements.txt          # Dependencies
├── docs/                     # Theory & methods
├── examples/                 # Sample data
├── prps/                     # Requirements
├── src/
│   ├── data_collection/      # Entry app
│   ├── database/             # Models & operations
│   ├── visualization/        # Dashboard
│   └── utils/                # Export tools
├── tests/                    # Unit tests
├── scripts/                  # Utilities
└── data/                     # Database & exports
```

## Theoretical Foundation

### Six Paramitas (Transcendent Perfections)

1. **Dana** - Generosity
2. **Shila** - Ethical Conduct
3. **Kshanti** - Patience
4. **Virya** - Joyful Effort
5. **Dhyana** - Meditative Stability
6. **Prajna** - Wisdom

See `docs/theoretical_foundation.md` for details.

### SenseMaker Self-Signification

Participants self-interpret their narratives using visual frameworks (triads), removing researcher bias while enabling pattern detection.

**Triads used in BDAS**:
- **Practice Authenticity**: Authentic / Performative / Bypassing
- **Impact Quality**: Transformative / Neutral / Reactive

See `docs/sensemaker_method.md` for full protocol.

## 8-Week Study Protocol

### Daily (10 min)
- Write one narrative (150-500 words)
- Self-signify immediately
- **Goal**: 7/week (80% = 45+/56 days)

### Weekly (Sunday, 30 min)
- Review week's narratives
- Rate six Paramitas (0-10)
- Write brief reflection (50-100 words)
- Export data backup

### Success Criteria (Week 8)

Need 3+ of:
- ✅ 80%+ completion (45+ narratives)
- ✅ Narratives show depth and variance
- ✅ Triads reveal patterns
- ✅ System feels helpful (≥7/10)
- ✅ No major technical issues

**Decision**: If met → Proceed to 3-month pilot

## Troubleshooting

### Common Issues

**Database not found**:
```bash
python3 scripts/init_db.py
```

**Port in use**:
```bash
streamlit run src/data_collection/app.py --server.port 8502
```

**Clear Streamlit cache**:
```bash
streamlit cache clear
```

### Data Backup

**Backup database**:
```python
from src.database.db import backup_db
backup_db()
```

**Restore from backup**:
```bash
cp data/backups/bdas_backup_YYYYMMDD_HHMMSS.db data/bdas.db
```

## Development

### Run Tests
```bash
pytest tests/ -v
pytest tests/ --cov=src --cov-report=html
```

### Code Quality
```bash
black src/ tests/           # Format
flake8 src/ tests/          # Lint
```

### Database Operations
```python
from src.database.db import get_db_stats, reset_db

# Get stats
stats = get_db_stats()

# Reset (WARNING: deletes all data)
reset_db()
```

## Privacy & Ethics

- **Local only**: All data stored locally (SQLite)
- **No external services**: No cloud sync or transmission
- **Gitignored**: Database and exports not committed
- **Confidential**: Narratives treated as sensitive research data

## Roadmap

### MVP (Current - Week 0-2)
- ✅ Daily narrative capture
- ✅ SenseMaker triads (2)
- ✅ Basic visualization
- ✅ Data export

### Pilot (Months 2-4)
- [ ] Weekly Paramita ratings
- [ ] EMA check-ins (2x daily)
- [ ] Network analysis
- [ ] C.A.R.E. validation
- [ ] Multi-user (2-3 practitioners)

### Full System (Dissertation)
- [ ] Advanced network analysis
- [ ] Temporal evolution tracking
- [ ] Predictive modeling
- [ ] Publication pipeline

## Testing

**All tests should pass**:
```bash
$ pytest tests/ -v

tests/test_database.py::TestNarrativeModel::test_create_narrative PASSED
tests/test_database.py::TestNarrativeModel::test_narrative_word_count_validation PASSED
tests/test_database.py::TestNarrativeModel::test_narrative_unique_date PASSED
tests/test_database.py::TestNarrativeModel::test_narrative_future_date_validation PASSED
tests/test_database.py::TestNarrativeModel::test_narrative_valid_paramita PASSED
tests/test_database.py::TestNarrativeModel::test_narrative_empty_text_validation PASSED
tests/test_database.py::TestSignificationModel::test_create_signification PASSED
tests/test_database.py::TestSignificationModel::test_signification_triad_sum_validation PASSED
tests/test_database.py::TestSignificationModel::test_signification_value_range PASSED
tests/test_database.py::TestSignificationModel::test_signification_valid_context PASSED
tests/test_database.py::TestSignificationModel::test_signification_cascade_delete PASSED
tests/test_database.py::TestSignificationModel::test_signification_relationship PASSED
tests/test_database.py::TestOperations::test_word_count_calculation PASSED
tests/test_database.py::TestOperations::test_valid_paramitas PASSED
tests/test_database.py::TestOperations::test_valid_contexts PASSED

============================== 15 passed ==============================
```

## References

- Meehl, P. E. (1990). Appraising and amending theories. *Psychological Inquiry, 1*(2), 108-141.
- Snowden, D. (2010). The SenseMaker suite. *Cognitive Edge*.
- Wallace, B. A., & Shapiro, S. L. (2006). Mental balance and well-being. *American Psychologist, 61*(7), 690-701.

## License

See LICENSE file.

---

**May this research serve the Dharma and benefit all beings.** 🙏

*Version 0.1.0 - October 29, 2025*
