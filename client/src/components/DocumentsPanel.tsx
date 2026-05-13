import { useCallback, useEffect, useState } from "react";
import {
  makeStyles,
  tokens,
  Text,
  Button,
  Input,
  Spinner,
  MessageBar,
  MessageBarBody,
  Divider,
} from "@fluentui/react-components";
import { FolderArrowRight20Regular, Document20Regular } from "@fluentui/react-icons";
import { api, type DocumentInfo, type IngestResult } from "../api";

const useStyles = makeStyles({
  root: {
    display: "flex",
    flexDirection: "column",
    height: "100%",
  },
  sectionHeader: {
    display: "flex",
    alignItems: "center",
    gap: tokens.spacingHorizontalS,
    padding: `${tokens.spacingVerticalM} ${tokens.spacingHorizontalM}`,
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: tokens.spacingVerticalS,
    padding: `0 ${tokens.spacingHorizontalM} ${tokens.spacingVerticalM}`,
  },
  docList: {
    flex: 1,
    overflowY: "auto",
    padding: `0 ${tokens.spacingHorizontalM}`,
  },
  docItem: {
    display: "flex",
    alignItems: "flex-start",
    gap: tokens.spacingHorizontalS,
    padding: `${tokens.spacingVerticalS} 0`,
    borderBottom: `1px solid ${tokens.colorNeutralStroke3}`,
  },
  docMeta: {
    display: "flex",
    flexDirection: "column",
    gap: "2px",
    flex: 1,
    minWidth: 0,
  },
  emptyState: {
    padding: tokens.spacingVerticalM,
    color: tokens.colorNeutralForeground3,
    textAlign: "center",
  },
});

export function DocumentsPanel() {
  const styles = useStyles();
  const [docs, setDocs] = useState<DocumentInfo[]>([]);
  const [directory, setDirectory] = useState("./docs");
  const [loading, setLoading] = useState(false);
  const [ingesting, setIngesting] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const loadDocs = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.listDocuments();
      setDocs(data);
    } catch {
      // server may not be ready yet
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDocs();
  }, [loadDocs]);

  const handleIngest = async () => {
    setIngesting(true);
    setMessage(null);
    try {
      const result: IngestResult = await api.ingest(directory);
      if (result.error) {
        setMessage({ type: "error", text: result.error });
      } else {
        setMessage({
          type: "success",
          text: `Indexed ${result.indexed} file(s), skipped ${result.skipped}.${
            result.failed.length ? ` Failed: ${result.failed.join(", ")}` : ""
          }`,
        });
        await loadDocs();
      }
    } catch (err) {
      setMessage({ type: "error", text: String(err) });
    } finally {
      setIngesting(false);
    }
  };

  return (
    <div className={styles.root}>
      <div className={styles.sectionHeader}>
        <FolderArrowRight20Regular />
        <Text weight="semibold" size={300}>
          Documents
        </Text>
      </div>

      <Divider />

      <div className={styles.form}>
        <Text size={200} style={{ color: tokens.colorNeutralForeground3 }}>
          Directory to index
        </Text>
        <Input
          size="small"
          value={directory}
          onChange={(_, d) => setDirectory(d.value)}
          placeholder="./docs"
        />
        <Button
          appearance="primary"
          size="small"
          icon={ingesting ? <Spinner size="tiny" /> : <FolderArrowRight20Regular />}
          onClick={handleIngest}
          disabled={ingesting}
        >
          {ingesting ? "Indexing…" : "Ingest"}
        </Button>

        {message && (
          <MessageBar intent={message.type === "success" ? "success" : "error"}>
            <MessageBarBody>
              <Text size={200}>{message.text}</Text>
            </MessageBarBody>
          </MessageBar>
        )}
      </div>

      <Divider />

      <div className={styles.docList}>
        {loading && <Spinner size="tiny" label="Loading…" style={{ padding: tokens.spacingVerticalM }} />}

        {!loading && docs.length === 0 && (
          <div className={styles.emptyState}>
            <Text size={200}>No documents indexed yet.</Text>
          </div>
        )}

        {docs.map((doc) => (
          <div key={doc.file_name} className={styles.docItem}>
            <Document20Regular style={{ color: tokens.colorNeutralForeground3, marginTop: "2px", flexShrink: 0 }} />
            <div className={styles.docMeta}>
              <Text
                size={200}
                weight="semibold"
                truncate
                wrap={false}
                title={doc.file_name}
                style={{ display: "block" }}
              >
                {doc.file_name}
              </Text>
              <Text size={100} style={{ color: tokens.colorNeutralForeground3 }}>
                {doc.file_size_kb} KB · {doc.file_type.replace(".", "").toUpperCase()}
              </Text>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
