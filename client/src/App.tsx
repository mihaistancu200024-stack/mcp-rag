import {
  makeStyles,
  tokens,
  Text,
  Divider,
} from "@fluentui/react-components";
import { DocumentsPanel } from "./components/DocumentsPanel";
import { SearchPanel } from "./components/SearchPanel";

const useStyles = makeStyles({
  root: {
    display: "flex",
    flexDirection: "column",
    height: "100vh",
    backgroundColor: tokens.colorNeutralBackground2,
    fontFamily: tokens.fontFamilyBase,
  },
  header: {
    display: "flex",
    alignItems: "center",
    gap: tokens.spacingHorizontalM,
    padding: `${tokens.spacingVerticalM} ${tokens.spacingHorizontalXL}`,
    backgroundColor: tokens.colorNeutralBackground1,
    boxShadow: tokens.shadow4,
    zIndex: 1,
  },
  logo: {
    width: "28px",
    height: "28px",
    borderRadius: tokens.borderRadiusSmall,
    background: `linear-gradient(135deg, ${tokens.colorBrandBackground}, ${tokens.colorBrandBackgroundHover})`,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    color: tokens.colorNeutralForegroundOnBrand,
    fontSize: "14px",
    fontWeight: tokens.fontWeightBold,
  },
  body: {
    display: "flex",
    flex: 1,
    overflow: "hidden",
  },
  sidebar: {
    width: "280px",
    minWidth: "240px",
    borderRight: `1px solid ${tokens.colorNeutralStroke2}`,
    backgroundColor: tokens.colorNeutralBackground1,
    overflowY: "auto",
  },
  main: {
    flex: 1,
    overflowY: "auto",
    padding: tokens.spacingVerticalXL,
  },
});

export function App() {
  const styles = useStyles();

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.logo}>R</div>
        <Text size={500} weight="semibold">
          llamaindex-qdrant-mcp
        </Text>
        <Text size={200} style={{ color: tokens.colorNeutralForeground3 }}>
          RAG over local documents
        </Text>
      </header>

      <div className={styles.body}>
        <aside className={styles.sidebar}>
          <DocumentsPanel />
        </aside>
        <main className={styles.main}>
          <SearchPanel />
        </main>
      </div>
    </div>
  );
}
