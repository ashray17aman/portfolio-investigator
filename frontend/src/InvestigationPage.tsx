import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { groupActivity } from './toolActivity';
import type { ToolActivity } from './toolActivity';
import type {
  ActivityEvent,
  InvestigationResult,
  InvestigationRun,
  ProgressEvent,
  RunMetrics,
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

function Usage({ metrics }: { metrics?: RunMetrics }) {
  const usage = metrics?.usage;
  const count = (value?: number) => (value == null ? 'Unavailable' : value.toLocaleString());
  return (
    <section className="run-section">
      <h2>Usage and cost</h2>
      <dl className="metrics">
        <div>
          <dt>Input tokens</dt>
          <dd>{count(usage?.input_tokens)}</dd>
        </div>
        <div>
          <dt>Output tokens</dt>
          <dd>{count(usage?.output_tokens)}</dd>
        </div>
        <div>
          <dt>Cache read tokens</dt>
          <dd>{count(usage?.cache_read_input_tokens)}</dd>
        </div>
        <div>
          <dt>Cache write tokens</dt>
          <dd>{count(usage?.cache_creation_input_tokens)}</dd>
        </div>
        <div>
          <dt>Duration</dt>
          <dd>
            {metrics?.duration_ms == null
              ? 'Unavailable'
              : `${(metrics.duration_ms / 1000).toFixed(1)} s`}
          </dd>
        </div>
        <div>
          <dt>SDK-reported cost</dt>
          <dd>
            {metrics?.cost_usd == null ? 'Unavailable' : `USD ${metrics.cost_usd.toFixed(6)}`}
          </dd>
        </div>
      </dl>
    </section>
  );
}

const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });

function SourceCalculations({ result }: { result: InvestigationResult }) {
  return (
    <details className="markdown">
      <summary>View backend calculations</summary>
      <table>
        <thead>
          <tr>
            <th>Snapshot date</th>
            <th>Holdings value</th>
          </tr>
        </thead>
        <tbody>
          {result.totals.map((row) => (
            <tr key={row.date}>
              <td>{row.date}</td>
              <td>{inr.format(row.value)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p>
        Holding value changes from {result.period[0]} to {result.period[1]}
      </p>
      <table>
        <thead>
          <tr>
            <th>Holding</th>
            <th>Value change</th>
          </tr>
        </thead>
        <tbody>
          {result.changes.map((row) => (
            <tr key={row.symbol}>
              <td>{row.symbol}</td>
              <td>{inr.format(row.change)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p>{result.quality}</p>
    </details>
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
          {run.status !== 'running' && (
            <Usage
              metrics={run.metrics ?? (run.status === 'complete' ? run.result.metrics : undefined)}
            />
          )}
          {run.status === 'complete' && (
            <section className="run-section report">
              <h2>Analysis</h2>
              <SourceCalculations result={run.result} />
              <Markdown>{run.result.report}</Markdown>
            </section>
          )}
        </>
      )}
    </div>
  );
}
