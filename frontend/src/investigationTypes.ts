export type InvestigationRequest = {
  demo: boolean;
  files?: string[];
  question: string;
};

export type RunMetrics = {
  usage?: {
    input_tokens?: number;
    output_tokens?: number;
    cache_read_input_tokens?: number;
    cache_creation_input_tokens?: number;
  } | null;
  cost_usd?: number | null;
  duration_ms?: number | null;
  api_ms?: number | null;
  turns?: number | null;
  model?: string | null;
};

export type InvestigationResult = {
  report: string;
  totals: Array<{ date: string; value: number }>;
  period: [string, string];
  changes: Array<{ symbol: string; change: number }>;
  quality: string;
  metrics?: RunMetrics;
};

export type ToolCallEvent = {
  type: 'tool_call';
  title: string;
  detail?: unknown;
  call_id?: string | null;
};

export type ToolResultEvent = {
  type: 'tool_result';
  title: string;
  detail?: unknown;
  failed?: boolean;
  call_id?: string | null;
};

export type ProgressEvent =
  { type: 'status'; title: string } | { type: 'skill' | 'message'; title: string; detail: string };

export type ActivityEvent = ProgressEvent | ToolCallEvent | ToolResultEvent;

export type InvestigationEvent =
  | ActivityEvent
  | ({ type: 'usage' } & RunMetrics)
  | { type: 'complete'; result: InvestigationResult };

type RunBase = {
  question: string;
  events: ActivityEvent[];
  metrics?: RunMetrics;
};

export type InvestigationRun = RunBase &
  (
    | { status: 'running' }
    | { status: 'failed'; error: string }
    | { status: 'complete'; result: InvestigationResult }
  );
