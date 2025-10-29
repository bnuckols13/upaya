import React from 'react';

function HeroSection({ onEntrySelect }) {
  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    if (onEntrySelect) {
      onEntrySelect(sectionId);
    }
  };

  return (
    <div className="hero-section">
      <h1>Upaya Counseling</h1>
      <h2 className="subtitle">
        Buddhist-Informed Case Conceptualization & Clinical Practice
      </h2>

      <div className="key-question-box">
        What if symptoms aren't diseases to be cured,<br />
        but expressions of ignorance—<br />
        mistaken beliefs about what brings happiness?
      </div>

      <div className="entry-paths">
        <button onClick={() => scrollToSection('assessment')}>
          <span className="icon">🏥</span>
          I'm a clinician<br />
          <small>Show me clinical applications</small>
        </button>
        <button onClick={() => scrollToSection('executive-summary')}>
          <span className="icon">🧘</span>
          I'm curious about Buddhist psychology<br />
          <small>Give me the overview</small>
        </button>
        <button onClick={() => scrollToSection('four-elements')}>
          <span className="icon">📚</span>
          I want the theory<br />
          <small>Let me deep dive</small>
        </button>
      </div>
    </div>
  );
}

export default HeroSection;
