import { useState } from "react";
import {
  makeStyles,
  tokens,
  Text,
  Input,
  Button,
  Spinner,
  Badge,
  Card,
  CardHeader,
  CardPreview,
} from "@fluentui/react-components";
import { Search20Regular, DocumentSearch20Regular } from "@fluentui/react-icons";
import { api, type SearchResult } from "../api";

const useStyles = makeStyles({
  root: {
    display: "flex",
    flexDirection: "column",
    gap: tokens.spacingVerticalL,
    maxWidth: "860px",
  },
  heading: {
    display: "flex",
    alignItems: "center",
    gap: tokens.spacingHorizontalS,
  },
  searchRow: {
    display: "flex",
    gap: tokens.spacingHorizontalS,
    alignItems: "flex-end",
  },
  input: {
    flex: 1,
  },
  results: {
    display: "flex",
    flexDirection: "column",
    gap: tokens.spacingVerticalM,
  },
  resultCard: {
    borderLeft: `3px solid ${tokens.colorBrandBackground}`,
  },
  resultMeta: {
    display: "flex",
    alignItems: "center",
    gap: tokens.spacingHorizontalS,
    flexWrap: "wrap",
  },
  resultText: {
    whiteSpace: "pre-wrap",
    lineHeight: tokens.lineHeightBase400,
    color: tokens.colorNeutralForeground1,
  },
  emptyState: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: tokens.spacingVerticalM,
    paddingTop: tokens.spacingVerticalXXXL,
    color: tokens.colorNeutralForeground3,
  },
});

function scoreIntent(score: number): "success" | "brand" | "informative" {
  if (score >= 0.8) return "success";
  if (score >= 0.6) return "brand";
  return "informative";
}

export function SearchPanel() {
  const styles = useStyles();
  const [query, setQuery] = useState("");
  const [topK, setTopK] = useState(5);
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async () => {
    const q = query.trim();
    if (!q) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.search(q, topK);
      setResults(data);
    } catch (err) {
      setError(String(err));
      setResults(null);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") void handleSearch();
  };

  const hasResults = results && results.length > 0 && !results[0].info;

  return (
    <div className={styles.root}>
      <div className={styles.heading}>
        <DocumentSearch20Regular style={{ color: tokens.colorBrandForeground1 }} />
        <Text size={500} weight="semibold">
          Search documents
        </Text>
      </div>

      <div className={styles.searchRow}>
        <Input
          className={styles.input}
          size="large"
          placeholder="Ask anything about your documents…"
          value={query}
          onChange={(_, d) => setQuery(d.value)}
          onKeyDown={handleKeyDown}
          contentAfter={
            loading ? <Spinner size="tiny" /> : undefined
          }
        />
        <Input
          type="number"
          size="large"
          value={String(topK)}
          onChange={(_, d) => setTopK(Math.max(1, Math.min(20, Number(d.value))))}
          style={{ width: "70px" }}
          title="Number of results"
        />
        <Button
          appearance="primary"
          size="large"
          icon={<Search20Regular />}
          onClick={handleSearch}
          disabled={loading || !query.trim()}
        >
          Search
        </Button>
      </div>

      {error && (
        <Text style={{ color: tokens.colorStatusDangerForeground1 }} size={200}>
          {error}
        </Text>
      )}

      {results && results[0]?.info && (
        <Text style={{ color: tokens.colorNeutralForeground3 }} size={300}>
          {results[0].info}
        </Text>
      )}

      {hasResults && (
        <div className={styles.results}>
          <Text size={200} style={{ color: tokens.colorNeutralForeground3 }}>
            {results!.length} result{results!.length !== 1 ? "s" : ""}
          </Text>

          {results!.map((r, i) => (
            <Card key={i} className={styles.resultCard}>
              <CardHeader
                header={
                  <div className={styles.resultMeta}>
                    <Badge
                      appearance="filled"
                      color={scoreIntent(r.score)}
                      size="small"
                    >
                      {(r.score * 100).toFixed(0)}%
                    </Badge>
                    {r.metadata.file_name && (
                      <Text size={200} weight="semibold">
                        {String(r.metadata.file_name)}
                      </Text>
                    )}
                    {r.metadata.chunk_index !== undefined && (
                      <Text size={100} style={{ color: tokens.colorNeutralForeground3 }}>
                        chunk {Number(r.metadata.chunk_index) + 1}/{r.metadata.total_chunks}
                      </Text>
                    )}
                  </div>
                }
              />
              <CardPreview>
                <div style={{ padding: `0 ${tokens.spacingHorizontalL} ${tokens.spacingVerticalM}` }}>
                  <Text size={300} className={styles.resultText}>
                    {r.text.length > 600 ? r.text.slice(0, 600) + "…" : r.text}
                  </Text>
                </div>
              </CardPreview>
            </Card>
          ))}
        </div>
      )}

      {results === null && !loading && !error && (
        <div className={styles.emptyState}>
          <DocumentSearch20Regular style={{ fontSize: "48px", opacity: 0.3 }} />
          <Text size={400}>Enter a question to search your documents</Text>
          <Text size={200}>
            Index files first using the Documents panel on the left
          </Text>
        </div>
      )}
    </div>
  );
}
