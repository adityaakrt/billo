import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

interface VisualizationsProps {
  documents: any[];
}

const Visualizations: React.FC<VisualizationsProps> = ({ documents }) => {
  const domainCounts = documents.reduce((acc: any, doc) => {
    const domain = doc.domain || 'unknown';
    acc[domain] = (acc[domain] || 0) + 1;
    return acc;
  }, {});

  const data = Object.keys(domainCounts).map(domain => ({
    name: domain,
    value: domainCounts[domain]
  }));

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

  return (
    <div style={{ height: 300, marginTop: '20px' }}>
      <h3>Domain Distribution</h3>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            outerRadius={80}
            fill="#8884d8"
            dataKey="value"
            label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

export default Visualizations;
