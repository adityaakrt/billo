import React from 'react';

interface ComparisonViewProps {
  selectedDocs: any[];
}

const ComparisonView: React.FC<ComparisonViewProps> = ({ selectedDocs }) => {
  if (selectedDocs.length < 2) return <div>Select at least 2 documents to compare.</div>;

  return (
    <div style={{ display: 'flex', gap: '20px', overflowX: 'auto', padding: '20px 0' }}>
      {selectedDocs.map(doc => (
        <div key={doc.id} style={{ minWidth: '250px', border: '1px solid #ddd', padding: '15px', borderRadius: '8px' }}>
          <h4>{doc.filename}</h4>
          <p><strong>Domain:</strong> {doc.domain}</p>
          <p><strong>Confidence:</strong> {(doc.confidence_score * 100).toFixed(1)}%</p>
          <hr />
          <pre style={{ whiteSpace: 'pre-wrap', fontSize: '12px' }}>
            {JSON.stringify(JSON.parse(doc.structured_data || '{}'), null, 2)}
          </pre>
        </div>
      ))}
    </div>
  );
};

export default ComparisonView;
