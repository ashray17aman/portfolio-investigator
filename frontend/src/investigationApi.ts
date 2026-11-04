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
  if (!response.body) throw new Error('The backend did not return a response body.');
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = '';
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += value;
    const records = buffer.split('\n\n');
    buffer = records.pop() ?? '';
    for (const record of records) {
      if (!record.startsWith('data: ')) continue;
      const event = JSON.parse(record.slice(6)) as WireEvent;
      if (event.type === 'error') throw new Error(event.message);
      onEvent(event);
    }
  }
}
