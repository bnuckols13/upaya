import React, { useState } from 'react';
import './UpayaCounseling.css';
import HeroSection from './components/HeroSection';
import ExecutiveSummary from './components/ExecutiveSummary';
import FourElements from './components/FourElements';
import StagesTable from './components/StagesTable';
import AssessmentFramework from './components/AssessmentFramework';
import Glossary from './components/Glossary';
import SessionStructure from './components/SessionStructure';
import Advantages from './components/Advantages';
import NextSteps from './components/NextSteps';

function App() {
  const [activeSection, setActiveSection] = useState('home');

  return (
    <div className="upaya-app">
      <HeroSection onEntrySelect={setActiveSection} />

      <ExecutiveSummary />

      <FourElements />

      <StagesTable />

      <AssessmentFramework />

      <Glossary />

      <SessionStructure />

      <Advantages />

      <NextSteps />

      <footer style={{
        marginTop: '60px',
        paddingTop: '40px',
        borderTop: '2px solid #c8e6c9',
        textAlign: 'center',
        color: '#5a6c7d'
      }}>
        <div className="key-insight-box" style={{maxWidth: '800px', margin: '0 auto 40px'}}>
          <p style={{fontStyle: 'normal', fontSize: '1.1em'}}>
            "Just as a lotus flower is born in water, grows in water, and rises out of water
            to stand above it unsoiled, so I, born in the world, raised in the world,
            having overcome the world, live unsoiled by the world."
          </p>
          <p style={{marginTop: '15px', fontStyle: 'italic'}}>
            — The Buddha, Anguttara Nikaya 4.36
          </p>
        </div>

        <p>Upaya Counseling Framework</p>
        <p style={{fontSize: '0.9em', marginTop: '10px'}}>
          Buddhist-Informed Case Conceptualization & Clinical Practice
        </p>
        <p style={{fontSize: '0.85em', marginTop: '20px', color: '#7db89c'}}>
          May all beings be free from suffering 🙏
        </p>
      </footer>
    </div>
  );
}

export default App;
