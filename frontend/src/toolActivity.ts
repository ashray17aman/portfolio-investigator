import type {
  ActivityEvent,
  ProgressEvent,
  ToolCallEvent,
  ToolResultEvent,
} from './investigationTypes';

export type ToolActivity = {
  type: 'tool';
  key: string;
  call?: ToolCallEvent;
  result?: ToolResultEvent;
};

export function groupActivity(events: ActivityEvent[]) {
  const entries: Array<ToolActivity | { type: 'progress'; key: string; event: ProgressEvent }> = [];
  const calls = new Map<string, ToolActivity>();

  for (const [index, event] of events.entries()) {
    if (event.type !== 'tool_call' && event.type !== 'tool_result') {
      entries.push({ type: 'progress', key: `progress:${index}`, event });
      continue;
    }

    // Some SDK events have no ID. Display them independently rather than guessing a match.
    const key = event.call_id ? `call:${event.call_id}` : `unmatched:${index}`;
    let entry = calls.get(key);
    if (!entry) {
      entry = { type: 'tool', key };
      calls.set(key, entry);
      entries.push(entry);
    }
    if (event.type === 'tool_call') entry.call = event;
    else if (event.detail != null || !entry.result || event.failed) entry.result = event;
  }

  return entries;
}
