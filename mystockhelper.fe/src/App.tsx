import React, { useState, Suspense, lazy } from 'react';
import {
  FluentProvider,
  webLightTheme,
  TabList,
  Tab,
  SelectTabEvent,
  SelectTabData,
  makeStyles,
  tokens,
  Spinner,
} from '@fluentui/react-components';

// Lazy-load heavy components
const CalculatorTabs = lazy(() => import('./components/Calculator/CalculatorTabs'));
const PortfolioTab = lazy(() => import('./components/Portfolio/PortfolioTab'));
const ReaderTab = lazy(() => import('./components/Reader/ReaderTab'));


const useStyles = makeStyles({
  app: {
    minHeight: '100vh',
    backgroundColor: tokens.colorNeutralBackground1,
  },
  content: {
    padding: tokens.spacingVerticalXXL,
  },
  loading: {
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    padding: '48px',
  },
});

function App() {
  const styles = useStyles();
  const [value, setValue] = useState('portfolio');

  const onTabSelect = (event: SelectTabEvent, data: SelectTabData) => {
    setValue(data.value as string);
  };

  return (
    <FluentProvider theme={webLightTheme}>
      <div className={styles.app}>
        <TabList selectedValue={value} onTabSelect={onTabSelect} size="large">
          <Tab value="portfolio">Portfolio Viewer</Tab>
          <Tab value="calculator">Position Calculator</Tab>
          <Tab value="reader">Stock Reader</Tab>
        </TabList>

        <div className={styles.content}>
          <Suspense
            fallback={
              <div className={styles.loading}>
                <Spinner size="large" label="Loading..." />
              </div>
            }
          >
            {value === 'portfolio' && <PortfolioTab />}
            {value === 'calculator' && <CalculatorTabs />}
            {value === 'reader' && <ReaderTab />}
          </Suspense>
        </div>
      </div>
    </FluentProvider>
  );
}

export default App;