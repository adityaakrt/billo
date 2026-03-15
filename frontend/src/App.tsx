import { useState, useEffect } from 'react';
import axios from 'axios';
import UploadZone from './components/UploadZone';
import ProgressPanel from './components/ProgressPanel';
import DataGrid from './components/DataGrid';
import Visualizations from './components/Visualizations';
import ComparisonView from './components/ComparisonView';

function App() {
  const [batchId, setBatchId] = useState<string | null>(null);
  const [documents, setDocuments] = useState<any[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);

  const handleUploadSuccess = (id: string) => {
    setBatchId(id);
    setIsProcessing(true);
    setDocuments([]);
  };

  const fetchResults = async () => {
    if (!batchId) return;
    try {
      const response = await axios.get(`http://localhost:8000/api/results/${batchId}`);
      setDocuments(response.data);
      setIsProcessing(false);
    } catch (error) {
      console.error('Failed to fetch results', error);
    }
  };

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '20px', fontFamily: 'sans-serif' }}>
      <header>
        <h1>Universal Document Intelligence System</h1>
      </header>

      <main>
        {!batchId && <UploadZone onUploadSuccess={handleUploadSuccess} />}

        {batchId && isProcessing && (
          <ProgressPanel batchId={batchId} onComplete={fetchResults} />
        )}

        {documents.length > 0 && (
          <>
            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '20px' }}>
              <DataGrid documents={documents} />
              <Visualizations documents={documents} />
            </div>

            <section style={{ marginTop: '40px' }}>
              <h3>Comparison View (Top 4)</h3>
              <ComparisonView selectedDocs={documents.slice(0, 4)} />
            </section>

            <button
              onClick={() => setBatchId(null)}
              style={{ marginTop: '20px', padding: '10px 20px', cursor: 'pointer' }}
            >
              Start New Batch
            </button>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
