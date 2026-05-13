export interface DocumentInfo {
  file_name: string;
  file_type: string;
  file_size_kb: number;
  ingest_time: string;
}

export interface SearchResult {
  text: string;
  score: number;
  metadata: Record<string, unknown>;
  info?: string;
}

export interface IngestResult {
  indexed: number;
  skipped: number;
  failed: string[];
  error?: string;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

export const api = {
  listDocuments: () => get<DocumentInfo[]>("/api/documents"),
  search: (query: string, topK = 5) =>
    post<SearchResult[]>("/api/search", { query, top_k: topK }),
  ingest: (directory = "./docs") =>
    post<IngestResult>("/api/ingest", { directory }),
};
