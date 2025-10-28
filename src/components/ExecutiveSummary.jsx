import React from 'react';

function ExecutiveSummary() {
  return (
    <div id="executive-summary" className="executive-summary-section">
      <div className="main-point-box">
        <h2>Core Thesis</h2>
        <p>
          Upaya Counseling organizes Motivational Interviewing, Transtheoretical Model (Stages of Change),
          and common factors theory within a Buddhist framework of <strong>skillful means (upaya)</strong>—adapting
          intervention to the person's readiness for liberation from suffering.
        </p>
        <p>
          This framework reframes symptoms not as diseases to be cured, but as expressions of
          <strong>ignorance (avidya)</strong>—mistaken beliefs about what brings happiness. Recovery becomes
          a process of <strong>learning</strong>, not merely symptom management.
        </p>

        <div className="key-insight-box">
          <strong>Key Reframe:</strong> Stages of Change = Degrees of Self-Addiction
          <p style={{marginTop: '10px'}}>
            Pre-contemplation through maintenance represent progressive degrees of insight into the suffering
            caused by attachment to self-narrative. The therapist's role is to skillfully meet clients where
            they are, neither forcing change nor enabling stagnation.
          </p>
        </div>
      </div>

      <div className="sub-section-box">
        <h3>Why This Framework Matters</h3>
        <p>
          Existing evidence-based therapies work, but often lack a coherent philosophical foundation that
          integrates motivation, readiness, and the therapeutic relationship. Upaya Counseling provides this
          integration through Buddhist psychology's 2,500+ years of understanding the mind, suffering, and liberation.
        </p>
      </div>
    </div>
  );
}

export default ExecutiveSummary;
