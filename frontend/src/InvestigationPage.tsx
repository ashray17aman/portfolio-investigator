import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { InvestigationRun } from './investigationTypes';

function Markdown({ children }: { children: string }) {
  return (
    <div className="markdown">
      <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml disallowedElements={['img']}>
        {children}
      </ReactMarkdown>
    </div>
  );
}

type InvestigationPageProps = { run: InvestigationRun | null; onBack: () => void };

export function InvestigationPage({ run, onBack }: InvestigationPageProps) {
  return (
    <div className="investigation">
      <button className="link" onClick={onBack}>
        Back to upload
      </button>
      <h1>Portfolio investigation</h1>
      {!run ? (
        <p>
          Upload files to start an investigation. Reports are kept in this page while it is open.
        </p>
      ) : (
        <>
          <section className="run-section">
            <h2>Agent activity</h2>
            <article className="question">
              <strong>You</strong>
              <p>{run.question}</p>
            </article>
            <ol className="activity" aria-label="Agent activity">
              {run.events.map((event, index) => (
                <li key={index}>
                  <strong>{event.title}</strong>
                  {event.type === 'message' && <Markdown>{event.detail}</Markdown>}
                  {event.type === 'skill' && <p>{event.detail}</p>}
                </li>
              ))}
            </ol>
            {run.status === 'running' && (
              <p role="status" className="run-status">
                Investigation in progress…
              </p>
            )}
            {run.status === 'failed' && (
              <p role="alert" className="error">
                {run.error}
              </p>
            )}
          </section>
          {run.status === 'complete' && (
            <section className="run-section report">
              <h2>Analysis</h2>
              <Markdown>{run.result.report}</Markdown>
            </section>
          )}
        </>
      )}
    </div>
  );
}
