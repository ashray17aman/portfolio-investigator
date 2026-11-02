import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

function App() {
  const [files, setFiles] = useState([]);
  const [question, setQuestion] = useState('');
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function start(demo = false) {
    setResult(null);
    setError('');
    setRunning(true);
    try {
      const contents = demo ? undefined : await Promise.all(files.map(file => file.text()));
      const response = await fetch('/api/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ files: contents, demo, question }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || 'The investigation failed.');
      setResult(payload);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setRunning(false);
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
          </div>
          <label htmlFor="investigation-question">Investigation question</label>
          <textarea id="investigation-question" rows={3} maxLength={4000} value={question}
            onChange={event => setQuestion(event.target.value)} />
          <div className="actions">
            <button className="primary" disabled={!files.length || running}>Analyze files</button>
            <button type="button" className="link" disabled={running} onClick={() => void start(true)}>Explore with sample data</button>
          </div>
        </form>
        {error && <p role="alert" className="error">{error}</p>}
        {running && <p role="status">Investigation in progress…</p>}
        {result && <article aria-label="Analysis"><h2>Analysis</h2><pre>{result.report}</pre></article>}
      </section>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
