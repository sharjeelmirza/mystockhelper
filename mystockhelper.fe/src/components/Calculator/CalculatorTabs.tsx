import React, { useState } from 'react';
import { TabList, Tab, SelectTabEvent, SelectTabData } from '@fluentui/react-components';
import ProfitLossCalculator from './ProfitLossCalculator';
import PositionSizeCalculator from './PositionSizeCalculator';
import SLTPCalculator from './SLTPCalculator';
import AverageDownCalculator from './AverageDownCalculator';
import LossRecoveryCalculator from './LossRecoveryCalculator';

const CalculatorTabs: React.FC = () => {
  const [value, setValue] = useState('profitloss');

  const onTabSelect = (event: SelectTabEvent, data: SelectTabData) => {
    setValue(data.value as string);
  };

  return (
    <div>
      <TabList selectedValue={value} onTabSelect={onTabSelect}>
        <Tab value="profitloss">Profit/Loss Calculator</Tab>
        <Tab value="positionsize">Position Size Calculator</Tab>
        <Tab value="sltp">SL/TP Calculator</Tab>
        <Tab value="averagedown">Average Down Calculator</Tab>
        <Tab value="lossrecovery">Loss Recovery Calculator</Tab>
      </TabList>

      <div style={{ marginTop: '16px' }}>
        {value === 'profitloss' && <ProfitLossCalculator />}
        {value === 'positionsize' && <PositionSizeCalculator />}
        {value === 'sltp' && <SLTPCalculator />}
        {value === 'averagedown' && <AverageDownCalculator />}
        {value === 'lossrecovery' && <LossRecoveryCalculator />}
      </div>
    </div>
  );
};

export default CalculatorTabs;