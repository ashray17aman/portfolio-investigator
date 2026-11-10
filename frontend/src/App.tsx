import { useEffect, useRef, useState } from 'react';
import { InvestigationPage } from './InvestigationPage';
import { streamInvestigation } from './investigationApi';
import type { InvestigationRun } from './investigationTypes';

const defaultQuestion =
  'Compare all years, explain the largest changes and latest decline if present, and research relevant sector context.';
const isAnalysisPage = () => window.location.pathname === '/analysis';

export function App() {
  const [files, setFiles] = useState<File[]>([]);
  const [question, setQuestion] = useState(defaultQuestion);
  const [analysisPage, setAnalysisPage] = useState(isAnalysisPage);
  const [run, setRun] = useState<InvestigationRun | null>(null);
  const activeRequest = useRef<AbortController | null>(null);

  useEffect(() => {
    function navigate() {
      const onAnalysisPage = isAnalysisPage();
      if (!onAnalysisPage) {
        activeRequest.current?.abort();
        setFiles([]);
        setRun((previous) => (previous?.status === 'running' ? null : previous));
      }
      setAnalysisPage(onAnalysisPage);
    }
    window.addEventListener('popstate', navigate);
    return () => {
      activeRequest.current?.abort();
      window.removeEventListener('popstate', navigate);
    };
  }, []);

  async function start(demo: boolean) {
    const controller = new AbortController();
    activeRequest.current?.abort();
    activeRequest.current = controller;
    window.history.pushState({ investigation: true }, '', '/analysis');
    window.scrollTo(0, 0);
    setAnalysisPage(true);
    const submittedQuestion = question.trim() || defaultQuestion;
    setRun({ question: submittedQuestion, events: [], status: 'running' });
    try {
      let contents: string[] | undefined;
      if (!demo) {
        if (files.length > 10 || files.some((file) => file.size > 1000000)) {
          throw new Error('Choose up to 10 CSV files, each no larger than 1 MB.');
        }
        contents = await Promise.all(files.map((file) => file.text()));
      }
      await streamInvestigation(
        { demo, files: contents, question: submittedQuestion },
        controller.signal,
        (event) => {
          setRun((previous) => {
            if (controller.signal.aborted || previous?.status !== 'running') return previous;
            if (event.type === 'usage') return { ...previous, metrics: event };
            if (event.type === 'complete')
              return { ...previous, status: 'complete', result: event.result };
            return { ...previous, events: [...previous.events, event] };
          });
        },
      );
    } catch (error) {
      if (!controller.signal.aborted) {
        const message = error instanceof Error ? error.message : 'The investigation failed.';
        setRun((previous) =>
          previous?.status === 'running'
            ? { ...previous, status: 'failed', error: message }
            : previous,
        );
      }
    } finally {
      if (activeRequest.current === controller) activeRequest.current = null;
    }
  }

  function back() {
    const state: unknown = window.history.state;
    if (state && typeof state === 'object' && 'investigation' in state && state.investigation)
      window.history.back();
    else window.location.assign('/');
  }

  return (
    <main>
      <header>
        <span className="brand">PORTFOLIO INVESTIGATOR</span>
      </header>
      {analysisPage ? (
        <InvestigationPage run={run} onBack={back} />
      ) : (
        <section className="intro">
          <h1>Investigate your portfolio</h1>
          <p>Compare holdings over time and see the evidence behind each finding.</p>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              void start(false);
            }}
          >
            <label htmlFor="portfolio-files">Portfolio CSV files</label>
            <div className="input">
              <input
                id="portfolio-files"
                type="file"
                multiple
                accept=".csv,text/csv"
                onChange={(event) => setFiles(Array.from(event.target.files || []))}
              />
            </div>
            <label htmlFor="investigation-question">Investigation question</label>
            <textarea
              id="investigation-question"
              rows={3}
              maxLength={4000}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
            />
            <div className="actions">
              <button className="primary" disabled={!files.length}>
                Analyze files
              </button>
              <button type="button" className="link" onClick={() => void start(true)}>
                Explore with sample data
              </button>
            </div>
          </form>
        </section>
      )}
      <footer>For informational analysis only · Not investment advice</footer>
    </main>
  );
}
