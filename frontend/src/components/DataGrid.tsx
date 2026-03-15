import React from 'react';

interface DataGridProps {
  documents: any[];
}

const DataGrid: React.FC<DataGridProps> = ({ documents }) => {
  if (documents.length === 0) return <div>No data available.</div>;

  return (
    <div style={{ overflowX: 'auto', marginTop: '20px' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse' }}>
        <thead>
          <tr style={{ backgroundColor: '#f5f5f5', textAlign: 'left' }}>
            <th style={{ padding: '12px', border: '1px solid #ddd' }}>Filename</th>
            <th style={{ padding: '12px', border: '1px solid #ddd' }}>Domain</th>
            <th style={{ padding: '12px', border: '1px solid #ddd' }}>Confidence</th>
            <th style={{ padding: '12px', border: '1px solid #ddd' }}>Status</th>
            <th style={{ padding: '12px', border: '1px solid #ddd' }}>Time (ms)</th>
          </tr>
        </thead>
        <tbody>
          {documents.map((doc) => (
            <tr key={doc.id}>
              <td style={{ padding: '12px', border: '1px solid #ddd' }}>{doc.filename}</td>
              <td style={{ padding: '12px', border: '1px solid #ddd' }}>{doc.domain || 'N/A'}</td>
              <td style={{ padding: '12px', border: '1px solid #ddd' }}>
                {doc.confidence_score ? (doc.confidence_score * 100).toFixed(1) + '%' : 'N/A'}
              </td>
              <td style={{ padding: '12px', border: '1px solid #ddd' }}>{doc.status}</td>
              <td style={{ padding: '12px', border: '1px solid #ddd' }}>{doc.processing_time_ms || 'N/A'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default DataGrid;
