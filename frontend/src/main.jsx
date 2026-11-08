import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { InvestigationPage } from './InvestigationPage';
import { streamInvestigation } from './investigationApi';
import './style.css';

const defaultQuestion = 'Compare all years, explain the largest changes and latest decline if present, and research relevant sector context.';
const isAnalysisPage = () => window.location.pathname === '/analysis';

function App() {
  const [files, setFiles] = useState([]);
  const [question, setQuestion] = useState(defaultQuestion);
  const [analysisPage, setAnalysisPage] = useState(isAnalysisPage);
  const [run, setRun] = useState(null);
  const activeRequest = useRef(null);

  useEffect(() => {
    function navigate() {
      const onAnalysisPage = isAnalysisPage();
      if (!onAnalysisPage) {
        activeRequest.current?.abort();
        setFiles([]);
      }
      setAnalysisPage(onAnalysisPage);
    }
    window.addEventListener('popstate', navigate);
    return () => window.removeEventListener('popstate', navigate);
  }, []);

  async function start(demo) {
    const controller = new AbortController();
    activeRequest.current?.abort();
    activeRequest.current = controller;
    window.history.pushState({ investigation: true }, '', '/analysis');
    window.scrollTo(0, 0);
    setAnalysisPage(true);
    const submittedQuestion = question.trim() || defaultQuestion;
    setRun({ question: submittedQuestion, events: [], status: 'running' });
    try {
      let contents;
      if (!demo) {
        if (files.length > 10 || files.some(file => file.size > 1000000)) {
          throw new Error('Choose up to 10 CSV files, each no larger than 1 MB.');
        }
        contents = await Promise.all(files.map(file => file.text()));
      }
      await streamInvestigation({ demo, files: contents, question: submittedQuestion }, controller.signal, event => {
        setRun(previous => {
          if (controller.signal.aborted) return previous;
          if (event.type === 'usage') return { ...previous, metrics: event };
          if (event.type === 'complete') return { ...previous, status: 'complete', result: event.result };
          return { ...previous, events: [...previous.events, event] };
        });
      });
    } catch (error) {
      if (!controller.signal.aborted) {
        setRun(previous => ({ ...previous, status: 'failed', error: error.message }));
      }
    }
  }

  function back() {
    if (window.history.state?.investigation) window.history.back();
    else window.location.assign('/');
  }

  return (
    <main>
      <header><span className="brand">PORTFOLIO INVESTIGATOR</span></header>
      {analysisPage ? <InvestigationPage run={run} onBack={back} /> : (
        <section className="intro">
          <h1>Investigate your portfolio</h1>
          <p>Compare holdings over time and see the evidence behind each finding.</p>
          <form onSubmit={event => { event.preventDefault(); start(false); }}>
            <label htmlFor="portfolio-files">Portfolio CSV files</label>
            <div className="input">
              <input id="portfolio-files" type="file" multiple accept=".csv,text/csv"
                onChange={event => setFiles(Array.from(event.target.files || []))} />
            </div>
            <label htmlFor="investigation-question">Investigation question</label>
            <textarea id="investigation-question" rows={3} maxLength={4000} value={question}
              onChange={event => setQuestion(event.target.value)} />
            <div className="actions">
              <button className="primary" disabled={!files.length}>Analyze files</button>
              <button type="button" className="link" onClick={() => start(true)}>Explore with sample data</button>
            </div>
          </form>
        </section>
      )}
      <footer>For informational analysis only · Not investment advice</footer>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
