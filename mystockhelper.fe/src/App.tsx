import React, { useState } from 'react';
import { FluentProvider, webLightTheme } from '@fluentui/react-components';
import { TabList, Tab, SelectTabEvent, SelectTabData } from '@fluentui/react-components';
import { makeStyles, tokens } from '@fluentui/react-components';
import CalculatorTabs from './components/Calculator/CalculatorTabs';

const useStyles = makeStyles({
  app: {
    minHeight: '100vh',
    backgroundColor: tokens.colorNeutralBackground1,
  },
  content: {
    padding: tokens.spacingVerticalXXL,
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
          {value === 'portfolio' && (
            <div style={{ textAlign: 'center', padding: '48px' }}>
              Portfolio Viewer - Coming Soon
            </div>
          )}
          {value === 'calculator' && <CalculatorTabs />}
          {value === 'reader' && (
            <div style={{ textAlign: 'center', padding: '48px' }}>
              Stock Reader - Coming Soon
            </div>
          )}
        </div>
      </div>
    </FluentProvider>
  );
}

export default App;