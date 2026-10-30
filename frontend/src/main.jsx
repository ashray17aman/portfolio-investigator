import React from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

createRoot(document.getElementById('root')).render(
  <main>
    <header><span className="brand">PORTFOLIO INVESTIGATOR</span></header>
    <section className="intro">
      <h1>Investigate your portfolio</h1>
      <p>Compare holdings across uploaded snapshots.</p>
    </section>
  </main>,
);
