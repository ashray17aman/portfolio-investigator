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
      <button className="link" onClick={onBack}>Back to upload</button>
      <h1>Portfolio investigation</h1>
      {!run && <p>Upload files to start an investigation.</p>}
      {run && <p><strong>You</strong> {run.question}</p>}
      {run?.status === 'running' && <p role="status">Investigation in progress…</p>}
      {run?.status === 'failed' && <p role="alert" className="error">{run.error}</p>}
      {run?.status === 'complete' && <article><h2>Analysis</h2><Markdown>{run.result.report}</Markdown></article>}
    </div>
  );
}
