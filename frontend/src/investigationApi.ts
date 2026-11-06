import type { InvestigationEvent, InvestigationRequest } from './investigationTypes';

type WireEvent = InvestigationEvent | { type: 'error'; message: string };

export async function streamInvestigation(
  request: InvestigationRequest,
  signal: AbortSignal,
  onEvent: (event: InvestigationEvent) => void,
): Promise<void> {
  const response = await fetch('/api/investigate/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
    body: JSON.stringify(request),
    signal,
  });
  if (!response.ok) {
    const payload: unknown = await response.json().catch(() => null);
    const error =
      payload && typeof payload === 'object' && 'error' in payload ? payload.error : null;
    throw new Error(typeof error === 'string' ? error : 'Could not start the investigation.');
  }
  if (!response.body || !response.headers.get('content-type')?.includes('text/event-stream')) {
    throw new Error('The backend did not return an investigation stream.');
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = '';
  let dataLines: string[] = [];
  let completed = false;
  function handleLine(line: string) {
    if (line.startsWith('data:')) {
      const data = line.slice(5);
      dataLines.push(data.startsWith(' ') ? data.slice(1) : data);
      return;
    }
    if (line !== '' || dataLines.length === 0) return;

    const event = JSON.parse(dataLines.join('\n')) as WireEvent;
    dataLines = [];
    if (event.type === 'error') throw new Error(event.message);
    if (event.type === 'complete') completed = true;
    onEvent(event);
  }
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const lines = (buffer + value).split('\n');
      buffer = lines.pop() ?? '';
      lines.forEach((line) => handleLine(line.replace(/\r$/, '')));
    }
    if (!completed) throw new Error('The investigation stream ended before a report was received.');
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
