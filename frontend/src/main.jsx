import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

function App() {
  const [files, setFiles] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function start() {
    setResult(null);
    setError('');
    try {
      const contents = await Promise.all(files.map(file => file.text()));
      const response = await fetch('/api/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ files: contents }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || 'The investigation failed.');
      setResult(payload);
    } catch (reason) {
      setError(reason.message);
    }
  }

  return (
    <main>
      <header><span className="brand">PORTFOLIO INVESTIGATOR</span></header>
      <section className="intro">
        <h1>Investigate your portfolio</h1>
        <form onSubmit={event => { event.preventDefault(); void start(); }}>
          <label htmlFor="portfolio-files">Portfolio CSV files</label>
          <div className="input">
            <input id="portfolio-files" type="file" multiple accept=".csv,text/csv"
              onChange={event => setFiles(Array.from(event.target.files || []))} />
            <button disabled={!files.length}>Analyze files</button>
          </div>
        </form>
        {error && <p role="alert" className="error">{error}</p>}
        {result && <pre>{JSON.stringify(result, null, 2)}</pre>}
      </section>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
