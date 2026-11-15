import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { groupActivity } from './toolActivity';
import type { ToolActivity } from './toolActivity';
import type {
  ActivityEvent,
  InvestigationRun,
  ProgressEvent,
} from './investigationTypes';

const activityLabels: Record<ProgressEvent['type'], string> = {
  skill: 'Procedure loaded',
  status: 'Progress',
  message: 'Agent message',
};

function Markdown({ children }: { children: string }) {
  return (
    <div className="markdown">
      <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml disallowedElements={['img']}>
        {children}
      </ReactMarkdown>
    </div>
  );
}

function isTextBlock(value: unknown): value is { type: 'text'; text: string } {
  return (
    value != null &&
    typeof value === 'object' &&
    'type' in value &&
    value.type === 'text' &&
    'text' in value &&
    typeof value.text === 'string'
  );
}

function showDetails(detail: unknown) {
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail.every(isTextBlock)) {
    return detail.map((block) => block.text).join('\n\n');
  }
  return JSON.stringify(detail, null, 2);
}

function ToolAccordion({ entry, running }: { entry: ToolActivity; running: boolean }) {
  const { call, result } = entry;
  const status = result?.failed
    ? 'Failed'
    : result
      ? 'Completed'
      : running
        ? 'Awaiting response'
        : 'Response unavailable';
  return (
    <details className="tool-accordion">
      <summary>
        <strong>{call?.title ?? result?.title}</strong>
        <span className={result?.failed ? 'error' : 'tool-status'}>{status}</span>
      </summary>
      <dl>
        <dt>Arguments</dt>
        <dd>
          {call?.detail == null ? (
            <p>Arguments unavailable.</p>
          ) : (
            <pre>{showDetails(call.detail)}</pre>
          )}
        </dd>
        <dt>Response</dt>
        <dd>
          {result?.detail == null ? (
            <p>{result ? 'No response body.' : `${status}.`}</p>
          ) : (
            <pre>{showDetails(result.detail)}</pre>
          )}
        </dd>
      </dl>
    </details>
  );
}

function Activity({ events, running }: { events: ActivityEvent[]; running: boolean }) {
  return (
    <ol className="activity" aria-label="Agent activity">
      {groupActivity(events).map((entry) => {
        if (entry.type === 'tool') {
          return (
            <li key={entry.key}>
              <ToolAccordion entry={entry} running={running} />
            </li>
          );
        }
        const { event } = entry;
        return (
          <li key={entry.key}>
            <small>{activityLabels[event.type]}</small>
            <strong>{event.title}</strong>
            {event.type === 'message' && <Markdown>{event.detail}</Markdown>}
            {event.type === 'skill' && <p>{event.detail}</p>}
          </li>
        );
      })}
    </ol>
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
            <Activity events={run.events} running={run.status === 'running'} />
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
